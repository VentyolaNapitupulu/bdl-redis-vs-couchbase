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
- Bucket panjang teks: short < 295, medium < 686, long >= 686 (sekitar sepertiga data tiap bucket)
- Statistik panjang teks: median 446, rata-rata 954, p95 3.294 karakter
- Skrip: scripts/00_inspect_dataset.py, scripts/01_prepare_dataset.py; metadata: docs/dataset_meta.json
- Unduhan: curl dengan fitur lanjut (-C -) karena koneksi sering putus (error 10054)

## Lingkungan
- Redis 8.2.5, Couchbase Server Enterprise 8.0.0 (Docker)
- Docker Desktop 4.103.0 (Engine 29.10.2), WSL2; data Docker di D:\DockerData
- Batas per container: 2 CPU, 3 GB RAM; WSL2 6 GB, 4 prosesor, swap 2 GB
- Laptop: Windows, RAM 16 GB
- Python 3.13.5; redis-py 8.2.1; couchbase SDK 4.7.1
- Dijalankan satu per satu, persistensi Redis aktif (AOF everysec)

## Masih terbuka
- Baca Original_License dataset dan syarat lisensi Couchbase Enterprise untuk dev/test (dimensi 7)
- Pastikan format daftar pustaka (IEEE), batas tenggat, dan ukuran font dengan dosen
- Konfirmasi Nikah sudah menerima undangan GitHub; bagi peran (satu database per orang)
- Kumpulkan >= 10 referensi awal (Minggu 1) dan >= 20 untuk paper