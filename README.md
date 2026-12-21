# Perbandingan Sistem Basis Data NoSQL: Redis 8.2.5 vs. Couchbase Server Enterprise 8.0.0

Repositori eksperimen dan dokumentasi **Kelompok 9** untuk mata kuliah **12S3102 Basis Data Lanjut** — S1 Sistem Informasi, Fakultas Informatika dan Teknik Elektro (FITE), Institut Teknologi Del (2026).

## Identitas Kelompok & Pengampu

| Peran | Nama | NIM / Akun GitHub |
|---|---|---|
| Anggota 1 | Nikah Suchia Panjaitan | 12S24041 (`@NikahPanjaitan`) |
| Anggota 2 | Ventyola Rohati Napitupulu | 12S24042 (`@VentyolaNapitupulu`) |
| Dosen Pengampu | Humasak Tommy Argo Simanjuntak, ST, M.ISD | — |

## Struktur Repositori

```text
bdl-redis-vs-couchbase/
├── docker/
│   └── docker-compose.yml            # Definisi kontainer Redis 8.2.5 & Couchbase 8.0.0 (2 CPU, 3 GB RAM)
├── scripts/
│   ├── bench_common.py               # Fungsi bersama: loader data, ground truth brute-force, metrik latensi
│   ├── 00_inspect_dataset.py         # Inspeksi skema awal wiki_minilm.ndjson.gz
│   ├── 01_prepare_dataset.py         # Sampling 100k korpus + 1k query disjoin (seed 42)
│   ├── 02_redis_benchmark.py         # Benchmark Redis 8.2.5 (KV, filter, agregasi, update, KNN HNSW)
│   ├── 03_couchbase_benchmark.py     # Benchmark Couchbase 8.0.0 (KV, SQL++, Sub-Doc, KNN Hyperscale IVF,SQ8)
│   └── 04_summarize.py               # Agregasi mean ± std (ddof=1) ke summary.csv, summary.md, & grafik
├── results/
│   ├── redis_full_run{1,2,3}.json    # Hasil mentah 3 pengulangan penuh Redis
│   ├── couchbase_full_run{1,2,3}.json# Hasil mentah 3 pengulangan penuh Couchbase
│   ├── raw/                          # Array latensi per operasi (.npz)
│   ├── logs/                         # Log eksekusi benchmark
│   ├── figures/                      # Grafik PNG: latensi_p95, throughput_ops, recall_vs_latensi, bulk_dan_storage
│   ├── summary.csv                   # Ringkasan statistik presisi penuh
│   └── summary.md                    # Tabel ringkasan terformat & memori/disk (MB)
├── docs/
│   ├── catatan.md                    # Catatan keputusan desain eksperimen & parameter
│   ├── dataset_meta.json             # Metadata hasil sampling dataset
│   ├── contoh_hasil_redis.json       # Contoh struktur JSON hasil Redis
│   ├── penggunaan-ai-nikah.md        # Log transparansi AI (Nikah)
│   ├── penggunaan-ai-ventyola.md     # Log transparansi AI (Ventyola)
│   ├── referensi.md                  # Daftar referensi laporan & paper
│   ├── profil-couchbase.md           # Profil Couchbase 8.0.0 (Dimensi 1–7)
│   ├── kebutuhan-ai.md               # Pemetaan 5 kebutuhan beban kerja AI
│   ├── studi-kasus-rag.md            # Rancangan hibrida RAG Chatbot Layanan Akademik IT Del
│   └── referensi-nikah.bib           # Daftar pustaka BibTeX terverifikasi
├── requirements.txt                  # Daftar versi paket Python proyek
└── README.md
```

## Spesifikasi Lingkungan Pengujian

| Komponen | Spesifikasi |
|---|---|
| Perangkat Keras | ASUS Vivobook Go E1404FA, AMD Ryzen 5 7520U (4 core / 8 thread), 16 GB RAM, 512 GB NVMe SSD (Samsung) |
| Sistem Operasi & Kontainer | Windows, Docker Desktop 4.103.0 (Engine 29.10.2, WSL2 6 GB RAM, 4 CPU, swap 2 GB) |
| Batas Sumber Daya Kontainer | `cpus: 2`, `mem_limit: 3g`, `memswap_limit: 3g` per kontainer (dijalankan bergantian satu per satu) |
| Redis | `redis:8.2.5` (`--appendonly yes --appendfsync everysec`, HASH + indeks `idx:wiki`, HNSW `FLOAT32`, `DIM=384`, `COSINE`, `M=16`, `EF_CONSTRUCTION=200`) |
| Couchbase | `couchbase/server:enterprise-8.0.0` (build 3777; layanan Data, Query, Index, Search; kuota Data 1024 MB, Index 512 MB, Search 512 MB; bucket `wiki` Magma 128 vBucket, 1 GiB RAM, replika 0; Hyperscale Vector Index `IVF,SQ8`, 384 dim, `COSINE`) |
| Lingkungan Python | Python 3.13.5, `redis-py` 8.2.1 (`redis==8.2.1`), `couchbase` SDK 4.7.1 (`couchbase==4.7.1`), `numpy` 2.5.5, `pandas` 3.1.2, `matplotlib` 3.11.2 |

## Dataset

- **Sumber:** `Supabase/wikipedia-en-embeddings` (`wiki_minilm.ndjson.gz`, 654.784.495 byte, total 224.482 baris artikel Simple English Wikipedia dengan embedding `all-MiniLM-L6-v2` 384 dimensi ternormalisasi).
- **Sampling (`scripts/01_prepare_dataset.py`):** Permutasi acak (`numpy.random.default_rng`, `seed=42`) menghasilkan **100.000 dokumen korpus** dan **1.000 vektor kueri** yang disjoin. Kolom turunan `title`, `text_length`, dan `length_bucket` (`short < 295`, `295 <= medium < 686`, `long >= 686`) diturunkan dari teks dokumen (lihat [docs/dataset_meta.json](docs/dataset_meta.json)).

## Langkah Reproduksi Lengkap

Seluruh skrip dijalankan dari direktori utama repositori dengan virtual environment `.venv` (`Python 3.13.5`, `redis-py 8.2.1`, `couchbase SDK 4.7.1`, `numpy`, `pandas`, `matplotlib`).

### 1. Siapkan Dataset
Unduh berkas `wiki_minilm.ndjson.gz` ke folder `data/` (misalnya dengan `curl -L -C - -o data/wiki_minilm.ndjson.gz https://huggingface.co/datasets/Supabase/wikipedia-en-embeddings/resolve/main/wiki_minilm.ndjson.gz`), lalu ekstrak korpus dan kueri uji:

```powershell
python scripts\01_prepare_dataset.py
```

### 2. Jalankan Benchmark Redis 8.2.5 (3 Pengulangan Penuh)
Pastikan hanya kontainer Redis yang aktif agar sumber daya terisolasi:

```powershell
docker compose -f docker/docker-compose.yml up -d redis
python scripts\02_redis_benchmark.py
docker compose -f docker/docker-compose.yml stop redis
```

### 3. Jalankan Benchmark Couchbase Server Enterprise 8.0.0 (3 Pengulangan Penuh)
Nyalakan kontainer Couchbase, siapkan cluster `bdl-cluster` dan bucket `wiki` (Magma 1 GiB, Flush aktif, layanan Data/Query/Index/Search) melalui Web UI (`http://localhost:8091`), lalu atur kredensial melalui *environment variable* sebelum menjalankan skrip (jangan pernah menyimpan kata sandi di berkas repositori):

```powershell
docker compose -f docker/docker-compose.yml up -d couchbase
$env:COUCHBASE_USER = "<username_cluster>"
$env:COUCHBASE_PASSWORD = "<password_cluster>"
python scripts\03_couchbase_benchmark.py --nprobes 1,5,20,50
docker compose -f docker/docker-compose.yml stop couchbase
```

### 4. Ringkas Hasil dan Hasilkan Grafik
Agregasikan seluruh file `results/*_full_run*.json` menjadi tabel ringkasan dan grafik:

```powershell
python scripts\04_summarize.py
```

Keluaran tersimpan di `results/summary.csv`, `results/summary.md`, dan `results/figures/*.png`.

## Ringkasan Hasil Utama (Mean ± Std, 3 Pengulangan)

Angka di bawah ini diambil langsung dari [results/summary.md](results/summary.md) (`n = 100.000` dokumen, klien tunggal berurutan):

| Operasi / Metrik | Redis 8.2.5 | Couchbase 8.0.0 |
|---|---|---|
| `bulk_insert_s` | `151.7 ± 4.84` s | `92.74 ± 5.42` s |
| `index_build_s` | *(sinkron saat insert)* | `92.45 ± 6.6` s |
| `bulk_insert_plus_index_s` | `151.7 ± 4.85` s | `185.2 ± 11.8` s |
| `insert_docs_per_s` | `659.5 ± 21.4` dok/s | `541.5 ± 35.3` dok/s |
| `read_by_key` (`p95_ms` / `throughput_ops`) | `1.869 ± 0.133` ms (`788 ± 60.8` ops/s) | `2.419 ± 0.1` ms (`542.8 ± 24.7` ops/s) |
| `filter` (`p95_ms` / `throughput_ops`) | `20.94 ± 7.42` ms (`80.56 ± 18.1` ops/s) | `16.84 ± 0.737` ms (`74.84 ± 1.88` ops/s) |
| `aggregate` (`p95_ms` / `throughput_ops`) | `26.49 ± 11.1` ms (`57.09 ± 11.5` ops/s) | `85.56 ± 12.4` ms (`15.55 ± 1.33` ops/s) |
| `update` (`p95_ms` / `throughput_ops`) | `5.791 ± 1.25` ms (`250.9 ± 20.9` ops/s) | `3.803 ± 0.329` ms (`388.3 ± 22.7` ops/s) |
| KNN Top-10 (`ef_50` vs `nprobes_20`, recall ~0.96) | `3.695 ± 0.633` ms (`recall 0.9582 ± 0`) | `22.88 ± 0.447` ms (`recall 0.9606 ± 0.00119`) |
| KNN Top-10 (parameter tertinggi: `ef_200` vs `nprobes_50`) | `5.16 ± 0.882` ms (`recall 0.9936 ± 0`) | `53.12 ± 5.06` ms (`recall 0.977 ± 0.000462`) |
| Memori aktif utama (MB) | `544.5 ± 0.016` MB (`used_memory`) | `767.9 ± 0.112` MB (`bucket_mem_used`) + `340.9 ± 43.4` MB (`indexer_memory_used`) |
| Ukuran disk (`AOF` / `bucket_disk_used` + `idx_vec_disk_size`) | `230.6 ± 1.38` MB (AOF), `414.5 ± 1.92` MB (`data_dir`) | `766 ± 0.994` MB (bucket) + `255 ± 16.1` MB (indeks vektor) |

> **Catatan Metodologis:** Pengujian dilakukan dengan klien tunggal berurutan (throughput terikat latensi per permintaan). Redis menggunakan indeks graf HNSW (`FLOAT32`), sedangkan Couchbase menggunakan Hyperscale Vector Index (`IVF,SQ8`) sehingga perbandingan *recall*–latensi perlu dibaca dalam konteks perbedaan algoritma indeks. Detail keterbatasan tercatat pada [docs/catatan.md](docs/catatan.md).
