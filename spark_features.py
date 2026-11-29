"""EXP 10 - PySpark: SparkSession, DataFrame cleaning (fillna) and feature processing (withColumn / when) per source IP."""
from pyspark.sql import SparkSession, functions as F
spark = SparkSession.builder.master("local[*]").appName("log_features").getOrCreate()
df = spark.read.csv("output/events_clean.csv", header=True, inferSchema=True).fillna({"user": "unknown"})
feat = (df.groupBy("src_ip").agg(F.sum((F.col("event") == "LOGIN_FAIL").cast("int")).alias("fail_count"),
                                 F.sum((F.col("event") == "FW_BLOCK").cast("int")).alias("fw_blocks"),
                                 F.countDistinct("user").alias("distinct_users"), F.count("*").alias("events"))
        .withColumn("fail_ratio", F.round(F.col("fail_count") / F.col("events"), 3))
        .withColumn("risk_flag", F.when((F.col("fail_count") >= 20) | (F.col("distinct_users") >= 5) & (F.col("fail_count") >= 10), "Immediate Action Required")
                    .when(F.col("fail_count") >= 5, "Review").otherwise("Normal")))
feat.orderBy(F.desc("fail_count")).show(10, truncate=False)
print("mean fail_count:", feat.agg(F.mean("fail_count")).first()[0])
feat.toPandas().to_csv("output/spark_ip_features.csv", index=False); spark.stop()
