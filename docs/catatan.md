# Catatan Keputusan

## Dataset (diputuskan 21 Des 2026)
- Dataset: Supabase/wikipedia-en-embeddings, file wiki_minilm.ndjson.gz (655 MB)
- Isi: artikel Wikipedia Simple English + embedding all-MiniLM-L6-v2
- Jumlah tersedia: 224.482 vektor; dipakai untuk benchmark: 100.000
- Lisensi: MIT (embedding); lisensi Wikipedia dan syarat OpenAI berlaku untuk teks/embedding terkait
- Catatan integritas: embedding dibuat pihak ketiga, bukan oleh kelompok
- Status: menunggu konfirmasi dosen bahwa dataset publik diperbolehkan
- Dimensi embedding: (isi setelah skrip pengecekan)
- Kolom data: (isi setelah skrip pengecekan)

## Lingkungan
- Redis 8.2.5, Couchbase Server Enterprise 8.0.0 (Docker)
- Batas per container: 2 CPU, 3 GB RAM; WSL2 6 GB, 4 prosesor
- Dijalankan satu per satu, persistensi Redis aktif (AOF everysec)