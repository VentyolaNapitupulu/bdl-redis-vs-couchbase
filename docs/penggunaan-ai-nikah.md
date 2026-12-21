# Catatan Penggunaan AI Generatif: Nikah (Kelompok 9)

Berkas ini mencatat penggunaan AI generatif secara transparan pada tahap peringkasan hasil benchmark dan pembuatan visualisasi (`scripts/04_summarize.py`, `results/summary.*`, dan `results/figures/`), sebagai bahan pernyataan penggunaan AI di laporan dan bagian *Acknowledgments* paper.

Prinsip: AI membantu menyusun, memformat, dan menyempurnakan kode; seluruh eksekusi skrip dan verifikasi angka terhadap data mentah dilakukan dan diperiksa langsung.

## Alat AI yang Digunakan

1. **Claude (Anthropic)** — menyusun draf awal `scripts/04_summarize.py` yang disiapkan oleh rekan tim (Ventyola Napitupulu) untuk meratakan JSON hasil benchmark, menghitung mean dan simpangan baku (`ddof=1`), serta menghasilkan tabel ringkasan dan dua grafik awal (`latensi_p95.png` dan `recall_vs_latensi.png`).
2. **Google Antigravity & Gemini** — menyempurnakan `scripts/04_summarize.py` pada tahap finalisasi:
   - Memperbaiki pembukaan berkas JSON di `load_runs` agar menggunakan `with open(...)`.
   - Memperbaiki format tabel `results/summary.md` (menetapkan `std < 1e-12` menjadi `0` untuk menghilangkan artefak floating-point seperti `1.36e-16`, menghilangkan notasi ilmiah seperti `1e+04`, serta menambahkan ringkasan memori dan ukuran disk dalam satuan MB) tanpa mengubah presisi mentah pada `results/summary.csv`.
   - Menambahkan label angka di atas batang pada `latensi_p95.png`.
   - Menambahkan dua grafik baru dengan gaya visual konsisten: `throughput_ops.png` (`read_by_key`, `filter`, `aggregate`, `update`) dan `bulk_dan_storage.png` (panel kiri `bulk_insert_s` vs `bulk_insert_plus_index_s`; panel kanan `data_dir_bytes` dalam MB).
   - Membantu verifikasi silang angka antara `results/summary.md` dan file JSON mentah.

## Rincian Aktivitas dan Verifikasi

| Tanggal | Tugas | Bantuan AI | Cara Verifikasi / Pemeriksaan Mandiri |
|---|---|---|---|
| 21 Des 2026 | Pembuatan `scripts/04_summarize.py` (draf awal) | Claude menyusun draf awal skrip peringkasan | Memeriksa logika fungsi `flatten`, `load_runs`, dan mengganti `open(...)` menjadi `with open(...)` |
| 21 Des 2026 | Penyempurnaan skrip, format tabel, dan grafik | Google Antigravity & Gemini menyempurnakan format `summary.md`, bagian memori/disk MB, label angka, serta grafik `throughput_ops.png` dan `bulk_dan_storage.png` | Menjalankan `python scripts\04_summarize.py`, memeriksa seluruh isi `results/summary.md`, memeriksa `results/summary.csv` tetap berpresisi penuh, dan meninjau keempat berkas PNG di `results/figures/` |
| 21 Des 2026 | Verifikasi silang angka | Google Antigravity & Gemini membantu menghitung ulang statistik pembanding | Mencocokkan ulang perhitungan mean dan simpangan baku sampel (`ddof=1`) secara langsung terhadap enam file JSON mentah (`results/redis_full_run1..3.json` dan `results/couchbase_full_run1..3.json`) pada metrik `bulk_insert_s`, `read_by_key.p95_ms`, dan `knn.*.recall_at_10` |

## Hal yang AI Tidak Menggantikan
- Seluruh angka pada `results/summary.csv`, `results/summary.md`, dan grafik berasal murni dari file `results/redis_full_run*.json` dan `results/couchbase_full_run*.json` hasil eksekusi benchmark kelompok, bukan dibuat oleh AI.
- Kebenaran ringkasan diverifikasi dengan mencocokkan ulang perhitungan mean dan simpangan baku (`ddof=1`) terhadap data mentah di file JSON.

## Draf Kalimat untuk Laporan
"Pada tahap peringkasan hasil dan visualisasi, penulis menggunakan draf awal skrip `scripts/04_summarize.py` yang dibantu oleh Claude (Anthropic), kemudian menyempurnakan skrip, format tabel, penambahan grafik, serta verifikasi silang angka menggunakan Google Antigravity & Gemini. Seluruh perhitungan rata-rata dan simpangan baku (`ddof=1`) dicocokkan ulang terhadap file JSON mentah hasil benchmark."
