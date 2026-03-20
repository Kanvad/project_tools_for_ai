from pyspark.sql import SparkSession
from pyspark.ml.feature import VectorAssembler
from pyspark.ml.classification import RandomForestClassifier
from pyspark.ml import Pipeline
from pyspark.ml.evaluation import BinaryClassificationEvaluator

spark = SparkSession.builder \
    .appName("Step2_Training") \
    .master("local[*]") \
    .config("spark.driver.memory", "8g") \
    .getOrCreate()

print("1. Đọc dữ liệu Train (Hàng triệu dòng)...")
train_data = spark.read.parquet("data/train_data.parquet")
test_data = spark.read.parquet("data/test_data.parquet")

feature_cols = [c for c in train_data.columns if c not in ['Class', 'Time']]
assembler = VectorAssembler(inputCols=feature_cols, outputCol="features")

rf = RandomForestClassifier(labelCol="Class", featuresCol="features", numTrees=20, maxDepth=10)
pipeline = Pipeline(stages=[assembler, rf])

print("2. Đang huấn luyện mô hình (Vui lòng đợi)...")
model = pipeline.fit(train_data)

print("3. Đang đánh giá mô hình trên tập Test...")
predictions = model.transform(test_data)
evaluator = BinaryClassificationEvaluator(labelCol="Class", metricName="areaUnderROC")
auc = evaluator.evaluate(predictions)
print(f">>> ĐỘ CHÍNH XÁC (AUC): {auc:.4f} <<<")

print("4. Đang lưu mô hình...")
model.save("models/rf_fraud_model")
print(">>> XONG BƯỚC 2! Đã lưu mô hình thành công.")
spark.stop()