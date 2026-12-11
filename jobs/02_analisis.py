from pyspark.sql import SparkSession, functions as F

HDFS = "hdfs://namenode:8020/user/hadoop"

spark = (SparkSession.builder.appName("UAS-02-Analisis")
         .config("spark.sql.shuffle.partitions", "8")
         .getOrCreate())

df = spark.read.parquet(f"{HDFS}/clean/reviews_bersih")
df.createOrReplaceTempView("reviews")


def simpan(hasil, nama):
    """Simpan ke HDFS sebagai Parquet (wajib) + CSV kecil untuk visualisasi."""
    hasil.write.mode("overwrite").parquet(f"{HDFS}/output/{nama}")
    (hasil.coalesce(1).write.mode("overwrite")
     .option("header", True).csv(f"{HDFS}/output/{nama}_csv"))


# PB1 (DataFrame API): tren jumlah ulasan per tahun dan per bulan
tren_tahun = (df.groupBy("tahun")
              .agg(F.count("*").alias("jumlah_review"),
                   F.round(F.avg("rating"), 3).alias("rating_rata2"))
              .orderBy("tahun"))
print("PB1 - tren per tahun")
tren_tahun.show(40)
simpan(tren_tahun, "tren_tahunan")

tren_bulan = (df.groupBy("tahun", "bulan")
              .agg(F.count("*").alias("jumlah_review"))
              .orderBy("tahun", "bulan"))
simpan(tren_bulan, "tren_bulanan")
print("PB1 - contoh tren per bulan (2018 ke atas)")
tren_bulan.filter(F.col("tahun") >= 2018).show(60)

# PB2a (Spark SQL): distribusi rating
dist = spark.sql("""
    SELECT rating,
           COUNT(*) AS jumlah_review,
           ROUND(100.0 * COUNT(*) / SUM(COUNT(*)) OVER (), 2) AS persen
    FROM reviews
    GROUP BY rating
    ORDER BY rating
""")
print("PB2 - distribusi rating")
dist.show()
simpan(dist, "distribusi_rating")

# PB2b (Spark SQL): pembelian terverifikasi vs tidak
verif = spark.sql("""
    SELECT verified_purchase,
           COUNT(*)              AS jumlah_review,
           ROUND(AVG(rating), 3) AS rating_rata2,
           ROUND(100.0 * COUNT(*) / SUM(COUNT(*)) OVER (), 2) AS persen_review
    FROM reviews
    GROUP BY verified_purchase
    ORDER BY verified_purchase
""")
print("PB2 - verified vs tidak")
verif.show()
simpan(verif, "verified_vs_tidak")

dist_verif = spark.sql("""
    SELECT verified_purchase, rating,
           COUNT(*) AS jumlah_review,
           ROUND(100.0 * COUNT(*) /
                 SUM(COUNT(*)) OVER (PARTITION BY verified_purchase), 2) AS persen
    FROM reviews
    GROUP BY verified_purchase, rating
    ORDER BY verified_purchase, rating
""")
dist_verif.show(12)
simpan(dist_verif, "distribusi_rating_verified")

# PB3 (DataFrame API): helpful vote menurut rating
helpful = (df.groupBy("rating")
           .agg(F.count("*").alias("jumlah_review"),
                F.round(F.avg("helpful_vote"), 4).alias("helpful_rata2"),
                F.expr("percentile_approx(helpful_vote, 0.5)").alias("helpful_median"),
                F.round(100 * F.avg((F.col("helpful_vote") > 0).cast("int")), 2)
                 .alias("persen_ada_vote"),
                F.max("helpful_vote").alias("helpful_maks"))
           .orderBy("rating"))
print("PB3 - helpful vote per rating")
helpful.show()
simpan(helpful, "helpful_per_rating")

# PB3 (lanjutan): helpful vote menurut rating dan ada/tidaknya gambar
helpful_gambar = (df.groupBy("rating", "punya_gambar")
                  .agg(F.count("*").alias("jumlah_review"),
                       F.round(F.avg("helpful_vote"), 4).alias("helpful_rata2"),
                       F.expr("percentile_approx(helpful_vote, 0.5)").alias("helpful_median"),
                       F.round(100 * F.avg((F.col("helpful_vote") > 0).cast("int")), 2)
                        .alias("persen_ada_vote"))
                  .orderBy("rating", "punya_gambar"))
print("PB3 - helpful vote per rating dan gambar")
helpful_gambar.show(12)
simpan(helpful_gambar, "helpful_per_rating_gambar")

helpful_total_gambar = (df.groupBy("punya_gambar")
                        .agg(F.count("*").alias("jumlah_review"),
                             F.round(F.avg("helpful_vote"), 4).alias("helpful_rata2"),
                             F.round(100 * F.avg((F.col("helpful_vote") > 0).cast("int")), 2)
                              .alias("persen_ada_vote")))
helpful_total_gambar.show()
simpan(helpful_total_gambar, "helpful_gambar_total")

# PB4 (Spark SQL): 20 produk dengan ulasan terbanyak
produk = spark.sql("""
    SELECT parent_asin,
           COUNT(*)              AS jumlah_review,
           ROUND(AVG(rating), 3) AS rating_rata2
    FROM reviews
    GROUP BY parent_asin
    ORDER BY jumlah_review DESC
    LIMIT 20
""")
print("PB4 - produk dengan ulasan terbanyak")
produk.show(20, truncate=False)
simpan(produk, "produk_terbanyak")

spark.stop()
