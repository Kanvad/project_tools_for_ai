from pyspark.sql import SparkSession
from pyspark.sql.functions import col, rand
from functools import reduce
from pyspark.sql import DataFrame
import os
import shutil

# Dọn dẹp thư mục cũ nếu chạy lại
for folder in ["data/train_data.parquet", "data/test_data.parquet"]:
    if os.path.exists(folder): shutil.rmtree(folder)

spark = SparkSession.builder \
    .appName("Step1_DataPrep") \
    .master("local[*]") \
    .config("spark.driver.memory", "8g") \
    .config("spark.sql.shuffle.partitions", "100") \
    .getOrCreate()

print("1. Đang đọc dữ liệu gốc...")
df = spark.read.csv("creditcard.csv", header=True, inferSchema=True)

train_orig, test_data = df.randomSplit([0.8, 0.2], seed=42)

test_data.write.mode("overwrite").parquet("data/test_data.parquet")

def add_noise(dataframe, noise_level=0.02):
    cols = dataframe.columns
    exprs = [col(c) if c in ['Class', 'Time'] else (col(c) * (1 + (rand() - 0.5) * 2 * noise_level)).alias(c) for c in cols]
    return dataframe.select(*exprs)

df_fraud = train_orig.filter(col("Class") == 1)
df_normal = train_orig.filter(col("Class") == 0)

dfs = []
print("2. Đang tạo dữ liệu gian lận...")
for _ in range(50): dfs.append(add_noise(df_fraud, 0.05))

print("3. Đang tạo dữ liệu bình thường...")
for _ in range(5): dfs.append(add_noise(df_normal, 0.02))

base_df = reduce(DataFrame.union, dfs)

print("4. Đang nhân bản tổng thể lên mức Big Data...")
final_df = base_df
for _ in range(4):
    final_df = final_df.union(base_df)

final_df = final_df.orderBy(rand())

print("5. Đang ghi dữ liệu (Sẽ mất vài phút, máy có thể quạt to)...")
final_df.write.mode("overwrite").parquet("data/train_data.parquet")
print(">>> XONG BƯỚC 1! Đã chuẩn bị xong dữ liệu Train và Test.")
spark.stop()