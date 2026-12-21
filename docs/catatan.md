# Catatan Keputusan

## Dataset (diputuskan 21 Des 2026)
- Dataset: Supabase/wikipedia-en-embeddings, file wiki_minilm.ndjson.gz (654.784.495 byte)
- Isi: artikel Wikipedia Simple English + embedding all-MiniLM-L6-v2
- Jumlah tersedia: 224.482 vektor
- Lisensi: embedding dirilis MIT oleh pengunggah; teks tunduk lisensi Wikipedia; embedding OpenAI di repo yang sama tidak kami pakai. Isi berkas Original_License belum kami baca (TODO)
- Catatan integritas: embedding dibuat pihak ketiga, bukan oleh kelompok
- Status: diputuskan kelompok; dataset publik disitir transparan di laporan
- Kolom asli: id, body, all-MiniLM-L6-v2
- Dimensi embedding: 384; semua vektor ternormalisasi (norma 1,0000)
- Metrik jarak: COSINE (di Redis dan Couchbase)

## Pengambilan sampel
- Metode: permutasi acak (numpy default_rng, seed 42) atas 224.482 baris
- Korpus: 100.000 dokumen; Query uji: 1.000 vektor terpisah (tidak ada di korpus)
- Kolom turunan (dibuat sendiri dari teks): title, text_length, length_bucket
- Bucket panjang teks: short < 295, medium < 686, long >= 686 (jumlah di sampel 100k: short 31.878, medium 32.117, long 36.005; sekitar 32/32/36%, bukan tepat sepertiga)
- Statistik panjang teks: median 446, rata-rata 954, p95 3.294 karakter
- Skrip: scripts/00_inspect_dataset.py, scripts/01_prepare_dataset.py; metadata: docs/dataset_meta.json
- Unduhan: curl dengan fitur lanjut (-C -) karena koneksi sering putus (error 10054)

## Lingkungan
- Redis 8.2.5, Couchbase Server Enterprise 8.0.0 build 3777 (Docker)
- Docker Desktop 4.103.0 (Engine 29.10.2), WSL2; data Docker di D:\DockerData
- Batas per container: 2 CPU, 3 GB RAM; WSL2 6 GB, 4 prosesor, swap 2 GB
- Laptop: Windows, RAM 16 GB
- Python 3.13.5; redis-py 8.2.1; couchbase SDK 4.7.1
- Dijalankan satu per satu (hanya satu database aktif), persistensi Redis aktif (AOF everysec)
- Kredensial Couchbase hanya lewat variabel lingkungan COUCHBASE_USER dan COUCHBASE_PASSWORD; tidak pernah disimpan di berkas atau di GitHub

## Desain benchmark (berlaku untuk kedua database)
- Klien tunggal berurutan (satu proses Python). Throughput terikat latensi, bukan throughput maksimum server. Ini keterbatasan yang dinyatakan.
- n = 100.000 dokumen; 3 pengulangan penuh; seed = 1000 + nomor pengulangan; sebelum tiap pengulangan data dihapus, indeks dibuat ulang, data dimuat ulang
- Operasi: bulk insert (batch 1000), baca per kunci (10.000 kali), filter rentang text_length (ambang 295/686/1000/2000, 200 kali), agregasi per length_bucket (100 kali), update (5.000 kali), pencarian KNN top-10 (1.000 query) + recall@10 terhadap ground truth brute-force
- Hasil: results/redis_full_run{1,2,3}.json dan results/couchbase_full_run{1,2,3}.json; ringkasan rata-rata dan simpangan baku di results/summary.md (dibuat oleh scripts/04_summarize.py, dikerjakan Nikah)

## Parameter Redis
- Struktur: HASH, prefiks kunci doc:, indeks idx:wiki
- Indeks vektor: HNSW, FLOAT32, DIM 384, COSINE, M = 16, EF_CONSTRUCTION = 200
- EF_RUNTIME diuji: 50, 100, 200
- Indeks dibangun sinkron saat insert (waktu insert = waktu insert + indeks)
- Persistensi: AOF everysec
- Persistensi: AOF appendfsync everysec aktif; aturan snapshot RDB bawaan juga aktif (save 3600 1 300 100 60 10000), jadi BGSAVE mungkin terjadi saat insert massal (tidak diukur)
- Baca: HGETALL; filter: @text_length:[batas +inf] LIMIT 100; agregasi: group by length_bucket

## Parameter Couchbase
- Cluster bdl-cluster, layanan: Data, Query, Index, Search (Analytics, Eventing, Backup dimatikan)
- Kuota: Data 1024 MB, Index 512 MB, Search 512 MB
- Bucket wiki: Magma, 128 vBucket, RAM 1 GiB, replika 0, flush aktif, ejection Full, kompresi Passive, durability none, resolusi konflik Sequence Number
- Insert: KV upsert_multi, batch 1000 (dokumen berisi embedding sebagai daftar JSON)
- Indeks dibuat SETELAH data dimuat (defer_build lalu BUILD INDEX), waktu dicatat terpisah:
  - idx_len ON wiki(text_length)
  - idx_bucket ON wiki(length_bucket, text_length)
  - idx_vec: Hyperscale vector index, dimensi 384, similarity cosine, description "IVF,SQ8"
- KNN: ORDER BY APPROX_VECTOR_DISTANCE(embedding, $qv, "COSINE", nprobes) LIMIT 10; nprobes diuji 1, 5, 20, 50
- Baca: KV get; filter dan agregasi: SQL++ ad hoc (opsi --prepared tersedia, belum dijalankan penuh); update: sub-document mutate_in pada text_length dan length_bucket

## Catatan keadilan perbandingan (untuk bab keterbatasan)
- Redis memakai graf HNSW; Couchbase memakai indeks Hyperscale (konfigurasi IVF,SQ8). Algoritma berbeda, jadi recall dan latensi tidak sepenuhnya sebanding. Rincian internal Hyperscale belum diverifikasi di dokumentasi Server 8.0.
- Muatan baca per kunci berbeda (Redis: hash dengan vektor biner; Couchbase: dokumen JSON)
- SQL++ ad hoc membawa biaya parsing; uji awal menunjukkan prepared statement menurunkan latensi filter
- Ukuran indeks vektor Couchbase tidak otomatis lebih kecil karena SQ8; jangan klaim hemat penyimpanan sebelum diverifikasi
- Statistik data_dir_bytes dan index_dir_bytes Couchbase tidak stabil; pakai bucket_disk_used dan idx_vec_disk_size
- Recall Redis identik antar pengulangan; recall Couchbase bervariasi kecil (pelatihan centroid memakai sampel)
- nprobes=1 pada pengulangan 2 punya outlier p95 (30 ms vs sekitar 9 ms)

## Referensi
- Daftar awal (14 artikel dan 14 sumber dokumentasi/vendor) ada di docs/referensi.md, lengkap dengan bagian yang belum terverifikasi
- Sumber vendor (Altoros untuk Couchbase, siaran pers Redis 2015) harus ditandai berpotensi bias

## Masih terbuka
- Baca Original_License dataset dan syarat lisensi Couchbase Enterprise untuk dev/test (dimensi 7)
- Pastikan format daftar pustaka (IEEE), batas tenggat, dan ukuran font dengan dosen
- Konfirmasi Nikah sudah menerima undangan GitHub; bagi peran (satu database per orang) di docs/pembagian-tugas.md
- Lengkapi dua referensi yang belum terverifikasi (judul paper IJST 2022; penulis dan DOI paper IEEE 2021)
- Verifikasi internal indeks Hyperscale di dokumentasi Couchbase Server 8.0
- Tambah referensi jurnal 2021-2026 sampai lebih dari 20 untuk paper JICSA
- Screenshot tidak disimpan di repo; dimasukkan langsung ke laporan