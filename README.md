# UAS Analisis Big Data: Pipeline Docker, Hadoop, dan Spark

Analisis ulasan produk **Amazon Fashion** (Amazon Reviews 2023) dengan pipeline
batch end-to-end: **Docker Compose, HDFS, YARN/MapReduce, dan Apache Spark**.

- Mata kuliah: Analisis Big Data, S1 Sains Data, Universitas Negeri Surabaya
- Kelompok: 5
- Anggota:
  1. Sheely Tira Maharani, 23031554210
  2. Nadira Zahra Ramadhani, 23031554099
  3. Destia Rika, 23031554052

## Pertanyaan bisnis

1. Bagaimana tren jumlah ulasan dari waktu ke waktu (per bulan dan per tahun)?
2. Bagaimana perbedaan rating, termasuk antara pembelian terverifikasi dan tidak?
3. Apakah rating tertentu (dan ulasan bergambar) cenderung memperoleh lebih banyak helpful vote?
4. Produk apa yang memiliki jumlah ulasan terbanyak?

## Data

| Item | Keterangan |
|---|---|
| Sumber | Amazon Reviews 2023, McAuley Lab, UCSD, kategori `Amazon_Fashion` (berkas review) |
| Tautan | https://mcauleylab.ucsd.edu/public_datasets/data/amazon_2023/raw/review_categories/Amazon_Fashion.jsonl.gz |
| Lisensi | Halaman dataset tidak mencantumkan lisensi secara eksplisit. Data disediakan oleh pengelola untuk keperluan riset. Lihat https://amazon-reviews-2023.github.io |
| Diunduh | 2 Desember 2026 |
| Ukuran | 2.500.939 baris, 10 kolom, 1.002,6 MB (JSON Lines, belum dikompres) |

Data **tidak disertakan** di repositori ini karena terlalu besar. Unduh sendiri
dengan langkah di bawah.

## Arsitektur

```
Amazon_Fashion.jsonl --> HDFS (NameNode + DataNode) --> Spark (master + worker)
                                  |                          |
                       YARN (MapReduce wordcount)    Parquet bersih + hasil analisis (HDFS)
```

Semua komponen berjalan dalam satu jaringan Docker Compose: 4 container Hadoop
(`namenode`, `datanode`, `resourcemanager`, `nodemanager`) dan 2 container Spark
(`spark-master`, `spark-worker`).

## Prasyarat

- Docker Engine dengan plugin Compose (atau Docker Desktop). Di Windows dipakai WSL 2 (Ubuntu).
- RAM minimal 8 GB (batasi WSL/Docker sekitar 5-6 GB) dan disk kosong sekitar 20 GB.
- Koneksi internet untuk mengunduh image dan dataset.

## Cara menjalankan

```bash
# 1. Ambil kode
git clone https://github.com/human-dot/uas-abd-kel-5.git
cd uas-abd-kel-5

# 2. Unduh dan ekstrak dataset ke folder data/
cd data
curl -L -C - -O https://mcauleylab.ucsd.edu/public_datasets/data/amazon_2023/raw/review_categories/Amazon_Fashion.jsonl.gz

gzip -t Amazon_Fashion.jsonl.gz
wc -l < <(gunzip -c Amazon_Fashion.jsonl.gz)

gunzip -k Amazon_Fashion.jsonl.gz
cd ..

# 3. Jalankan klaster (Hadoop + Spark)
docker compose up -d
docker compose ps        # 6 container harus berstatus Up
# HDFS UI: http://localhost:9870 (Live Nodes = 1) | YARN UI: http://localhost:8088 | Spark UI: http://localhost:8080

# 4. Masukkan data ke HDFS
docker compose exec namenode hdfs dfs -mkdir -p /user/hadoop/raw
docker compose exec namenode hdfs dfs -put /data/Amazon_Fashion.jsonl /user/hadoop/raw/
docker compose exec namenode hdfs dfs -ls -h /user/hadoop/raw
```

### Job MapReduce

```bash
# Uji YARN (contoh pi bawaan Hadoop)
docker compose exec resourcemanager yarn jar /opt/hadoop/share/hadoop/mapreduce/hadoop-mapreduce-examples-3.4.2.jar pi 10 15

# Wordcount pada teks 500.000 ulasan pertama
(cd data && python3 ../scripts/ekstrak_teks.py)
docker compose exec namenode hdfs dfs -mkdir -p /user/hadoop/raw_text
docker compose exec namenode hdfs dfs -put /data/review_text.txt /user/hadoop/raw_text/
docker compose exec resourcemanager yarn jar /opt/hadoop/share/hadoop/mapreduce/hadoop-mapreduce-examples-3.4.2.jar wordcount /user/hadoop/raw_text/review_text.txt /user/hadoop/output/wordcount
docker compose exec namenode hdfs dfs -cat '/user/hadoop/output/wordcount/part-r-*' | sort -k2 -nr | head -20
```

### Job Spark

Untuk menghemat RAM, hentikan YARN sebelum menjalankan Spark standalone:

```bash
docker compose stop resourcemanager nodemanager

# Pembersihan data -> /user/hadoop/clean/reviews_bersih (Parquet)
docker compose exec spark-master /opt/spark/bin/spark-submit \
  --master spark://spark-master:7077 --executor-memory 1g --driver-memory 1g \
  /opt/jobs/01_cleaning.py

# Analisis PB1-PB4 -> /user/hadoop/output/* (Parquet dan CSV)
docker compose exec spark-master /opt/spark/bin/spark-submit \
  --master spark://spark-master:7077 --executor-memory 1g --driver-memory 1g \
  /opt/jobs/02_analisis.py
```

Mengambil hasil CSV ke komputer lokal untuk visualisasi:

```bash
docker compose exec namenode hdfs dfs -get /user/hadoop/output/distribusi_rating_csv /data/
```

> Catatan: data di HDFS ikut terhapus saat `docker compose down`. Ulangi langkah 4
> dan job Spark setiap kali klaster dibuat ulang.


Mengambil seluruh hasil CSV dari HDFS ke komputer lokal untuk visualisasi:

```bash
docker compose exec namenode hdfs dfs -get /user/hadoop/output/*_csv /data/
```

### Visualisasi Grafik Plotly

Instal library yang dibutuhkan:

```bash
pip install plotly pandas
```

Pastikan seluruh folder CSV hasil analisis sudah tersedia di folder `data/`.

Jalankan script visualisasi dari direktori utama repository:

```bash
python scripts/grafik_plotly.py
```

Hasil visualisasi akan disimpan di folder `grafik/`.

> Catatan Windows: Ekspor grafik ke PNG menggunakan Chrome dalam mode headless. Kaleido tidak digunakan pada Windows dalam proyek ini. Pastikan Chrome tersedia.


## Struktur repositori

```
.
├── docker-compose.yml     # Hadoop + Spark
├── config                 # konfigurasi Hadoop (variabel lingkungan)
├── data/                  # tempat dataset mentah (tidak di-commit)
├── jobs/
│   ├── 01_cleaning.py     # pembersihan data -> Parquet
│   └── 02_analisis.py     # analisis PB1-PB4 (DataFrame API + Spark SQL)
├── scripts/
│   └── ekstrak_teks.py    # ekstrak kolom text untuk wordcount MapReduce
└── grafik/                # visualisasi hasil
```

## Ringkasan pemrosesan

- Baris awal 2.500.939, baris bersih **2.473.301**, dibuang 27.638 (nilai kosong,
  rating di luar 1-5, helpful vote negatif, teks kosong, duplikat, tahun di luar rentang).
- Kolom yang dipakai: `rating`, `parent_asin`, `verified_purchase`, `helpful_vote`,
  turunan dari `timestamp` (`waktu`, `tahun`, `bulan`), dan turunan dari `images`
  (`jumlah_gambar`, `punya_gambar`). Kolom `text` hanya dipakai pada wordcount MapReduce.
- Hasil antara dan hasil akhir disimpan di HDFS dalam format Parquet.

## Sumber kode lain

Struktur klaster Hadoop dan Spark mengikuti panduan teknis pada instruksi proyek UAS
Analisis Big Data (image `apache/hadoop:3.4.2` dan `spark:3.5.9-python3`).
