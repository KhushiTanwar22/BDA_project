"""OPTIONAL Step: Same analytics using Apache Spark (shows 'Big Data' framework usage).
Needs: pip install pyspark   (and Java 8/11/17 installed)
Run:   python spark_job.py
"""
from pyspark.sql import SparkSession, functions as F

spark = SparkSession.builder.appName("MarinePollution").master("local[*]").getOrCreate()
spark.sparkContext.setLogLevel("ERROR")

df = spark.read.csv("data/marine_data.csv", header=True, inferSchema=True)
print("Total records:", df.count())

# cleaning: drop rows with nulls in key columns
df = df.dropna(subset=["ph", "oil_ppm", "turbidity_ntu", "lead_ppb"])

df = df.withColumn("year", F.year("timestamp")).withColumn("month", F.date_format("timestamp", "yyyy-MM"))

print("\n--- Station-wise averages (Spark GroupBy) ---")
df.groupBy("station").agg(
    F.round(F.avg("oil_ppm"), 2).alias("avg_oil"),
    F.round(F.avg("microplastic_per_m3"), 2).alias("avg_plastic"),
    F.round(F.avg("ph"), 2).alias("avg_ph")).orderBy(F.desc("avg_oil")).show()

print("--- Yearly trend ---")
df.groupBy("year").agg(F.round(F.avg("oil_ppm"), 2).alias("avg_oil"),
                       F.round(F.avg("dissolved_oxygen_mgl"), 2).alias("avg_DO")).orderBy("year").show()

print("--- Monthly oil trend (first 12) ---")
df.groupBy("month").agg(F.round(F.avg("oil_ppm"), 3).alias("avg_oil")).orderBy("month").show(12)

# Spark SQL
df.createOrReplaceTempView("marine")
print("--- Spark SQL: stations with oil above 3 ppm event count ---")
spark.sql("SELECT station, COUNT(*) AS events FROM marine WHERE oil_ppm > 3 "
          "GROUP BY station ORDER BY events DESC").show()
spark.stop()
