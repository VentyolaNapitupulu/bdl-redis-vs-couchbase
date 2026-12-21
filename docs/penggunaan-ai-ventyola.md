# Catatan Penggunaan AI Generatif: Ventyola Napitupulu (Kelompok 9)

Alat: Claude (Anthropic). Berkas ini mencatat bantuan AI selama proyek, sebagai bahan
pernyataan penggunaan AI di laporan dan di Acknowledgments paper JICSA.
Prinsip: AI membantu menyusun dan menjelaskan; keputusan, penjalanan kode, dan
pengecekan fakta dilakukan sendiri. Kolom "Tanggal" yang masih [isi] harus kamu lengkapi
dari ingatanmu atau riwayat chat.

| Tanggal | Tugas | Bantuan AI | Yang saya lakukan/cek sendiri |
|---|---|---|---|
| [isi] | Memahami modul tugas dan template JICSA | Menjelaskan isi tugas, 8 dimensi, jadwal, dan penilaian | Membaca modul dan template asli |
| [isi] | Memilih database dan dataset | Memberi opsi dan pertimbangan | Keputusan akhir: Redis dan Couchbase; dataset Supabase wiki_minilm (keputusan kelompok) |
| [isi] | Pemasangan Docker, WSL2, Python, Git | Memandu langkah dan membaca pesan galat dari tangkapan layar | Mengetik dan menjalankan semua perintah di laptop sendiri |
| [isi] | Skrip persiapan dataset (`00_`, `01_`) | Membantu menulis skrip | Menjalankan, memeriksa statistik dan `dataset_meta.json` |
| [isi] | Skrip benchmark Redis (`02_redis_benchmark.py`) | Membantu menulis skrip | Menjalankan 3 kali penuh; memeriksa hasil JSON |
| [isi] | Skrip benchmark Couchbase (`03_couchbase_benchmark.py`) | Menulis skrip dan memperbaiki galat (UUID folder data, kunci statistik indeks) | Menyiapkan cluster dan bucket di UI, menjalankan smoke test dan 3 kali penuh, memeriksa hasil |
| [isi] | Skrip ringkasan (`04_summarize.py`) | Menulis draf skrip. Versi final dan commit-nya oleh Nikah | Menjalankan di lokal untuk memeriksa, tidak di-commit |
| 21 Des 2026 | Pencarian dan penyusunan referensi (`docs/referensi.md`) | Mencari kandidat dan menyusun format IEEE | Membuka DOI dan mencocokkan penulis, judul, tahun [LENGKAPI setelah benar-benar dicek] |
| 21 Des 2026 | Pembaruan `docs/catatan.md` | Menyusun ulang catatan dari keputusan kami | Memeriksa isi sesuai yang benar-benar dijalankan |

## Hal yang AI tidak boleh dianggap menggantikan
- Data hasil benchmark berasal dari eksekusi di laptop kami, bukan dari AI.
- Referensi hanya dipakai setelah DOI/URL dibuka dan dicocokkan sendiri.
- Embedding dataset dibuat pihak ketiga (model all-MiniLM-L6-v2 di dataset Supabase), bukan oleh kelompok.

## Draf kalimat untuk laporan (sesuaikan nanti)
"Penulis menggunakan Claude (Anthropic) sebagai asisten untuk menjelaskan tugas, membantu
menulis skrip benchmark, menyusun draf daftar referensi, dan memperbaiki galat. Seluruh
skrip dijalankan dan hasilnya diperiksa oleh penulis, dan semua referensi diverifikasi
manual sebelum digunakan."