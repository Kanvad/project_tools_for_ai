from pyspark.sql import SparkSession
from pyspark.ml import PipelineModel
from pyspark.sql.types import StructType, StructField, DoubleType
import os

import sys

# Fix hiển thị chữ Việt khi chạy trên Windows
sys.stdout.reconfigure(encoding='utf-8')
sys.stderr.reconfigure(encoding='utf-8')

for folder in ["stream_input", "stream_output", "stream_checkpoint"]:
    if not os.path.exists(folder): os.makedirs(folder)

spark = SparkSession.builder \
    .appName("Step3_Streaming") \
    .master("local[*]") \
    .config("spark.driver.memory", "2g") \
    .getOrCreate()

print("1. Đang tải mô hình...")
model = PipelineModel.load("models/rf_fraud_model")

schema = StructType([
    StructField("Time", DoubleType(), True),
    *[StructField(f"V{i}", DoubleType(), True) for i in range(1, 29)],
    StructField("Amount", DoubleType(), True)
])

input_stream = spark.readStream \
    .schema(schema) \
    .option("maxFilesPerTrigger", 1) \
    .csv("stream_input/") 

predictions = model.transform(input_stream)
final_output = predictions.select("Time", "Amount", "V4", "V10", "V12", "V14", "prediction")

print("2. Động cơ Streaming đang chạy ngầm... (Nhấn Ctrl+C để thoát)")
query = final_output.writeStream \
    .outputMode("append") \
    .format("csv") \
    .option("path", "stream_output/") \
    .option("checkpointLocation", "stream_checkpoint/") \
    .start()

query.awaitTermination()