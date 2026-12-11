from pyspark.sql import SparkSession, functions as F
from pyspark.sql.types import (StructType, StringType, DoubleType,
                               LongType, BooleanType, ArrayType)

HDFS = "hdfs://namenode:8020/user/hadoop"

spark = (SparkSession.builder.appName("UAS-01-Cleaning")
         .config("spark.sql.shuffle.partitions", "8")
         .getOrCreate())

# Skema ditulis manual; images hanya dibaca satu field URL untuk dihitung
# jumlahnya (isi gambar tidak disimpan)
skema = (StructType()
         .add("rating", DoubleType())
         .add("title", StringType())
         .add("text", StringType())
         .add("asin", StringType())
         .add("parent_asin", StringType())
         .add("user_id", StringType())
         .add("timestamp", LongType())
         .add("helpful_vote", LongType())
         .add("verified_purchase", BooleanType())
         .add("images", ArrayType(StructType().add("large_image_url", StringType()))))

# 1. Baca data mentah dari HDFS
df = spark.read.schema(skema).json(f"{HDFS}/raw/Amazon_Fashion.jsonl")
n_awal = df.count()
print("Jumlah baris awal:", n_awal)

# 2. Pembersihan (text hanya dipakai untuk menyaring ulasan kosong)
bersih = (df
          .dropna(subset=["rating", "text", "parent_asin", "user_id",
                          "timestamp", "verified_purchase"])
          .filter((F.col("rating") >= 1) & (F.col("rating") <= 5))
          .filter(F.col("helpful_vote") >= 0)
          .filter(F.length(F.trim("text")) > 0)
          .dropDuplicates(["user_id", "parent_asin", "timestamp"])
          .withColumn("waktu", F.to_timestamp(F.from_unixtime(F.col("timestamp") / 1000)))
          .withColumn("tahun", F.year("waktu"))
          .withColumn("bulan", F.month("waktu"))
          .withColumn("jumlah_gambar",
                      F.when(F.col("images").isNull(), 0).otherwise(F.size("images")))
          .withColumn("punya_gambar", F.col("jumlah_gambar") > 0)
          .filter((F.col("tahun") >= 1996) & (F.col("tahun") <= 2023))
          # Hanya kolom yang dipakai analisis; text, title, asin, user_id dibuang
          .select("rating", "parent_asin", "verified_purchase",
                  "helpful_vote", "waktu", "tahun", "bulan",
                  "jumlah_gambar", "punya_gambar"))

bersih.write.mode("overwrite").parquet(f"{HDFS}/clean/reviews_bersih")

# 3. Ringkasan untuk laporan
hasil = spark.read.parquet(f"{HDFS}/clean/reviews_bersih")
n_akhir = hasil.count()
print("Jumlah baris awal  :", n_awal)
print("Jumlah baris bersih:", n_akhir)
print("Baris dibuang      :", n_awal - n_akhir)
hasil.printSchema()
hasil.describe("rating", "helpful_vote", "jumlah_gambar").show()
hasil.groupBy("punya_gambar").count().show()
spark.stop()
