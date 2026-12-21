# Catatan Penggunaan AI Generatif: Ventyola Napitupulu (Kelompok 9)

- **Alat utama:** Claude (Anthropic)
- **Tujuan dokumen:** Dasar penyusunan pernyataan penggunaan AI generatif pada Laporan Tugas dan bagian *Acknowledgements* Paper JICSA.

**Prinsip penggunaan:** AI digunakan sebatas asisten *brainstorming*, *debugging* sintaks, peninjauan draf, dan pemformatan. Seluruh keputusan teknis, eksekusi eksperimen di mesin lokal, verifikasi angka, dan penyuntingan akhir dilakukan sendiri oleh penulis.

## Log Aktivitas

| Tugas | Bantuan AI | Yang Dikerjakan / Diverifikasi Sendiri |
| :--- | :--- | :--- |
| Memahami modul tugas dan template JICSA | Claude membantu merangkum 8 dimensi, jadwal, dan rubrik penilaian | Membaca ulang modul asli `W14S01_Tugas_Benchmark_NoSQL_AI.pdf` dan template JICSA; memetakan pembagian tugas bersama Nikah |
| Memilih database dan dataset | Claude memberi opsi perbandingan dan pertimbangan | Memutuskan secara kelompok: Redis vs Couchbase dengan dataset `Supabase/wikipedia-en-embeddings` (`wiki_minilm`) |
| Pemasangan Docker, WSL2, Python, dan Git | Claude memandu langkah konfigurasi dan membantu membaca pesan galat | Menyiapkan lingkungan, mengetik dan menjalankan seluruh perintah di laptop sendiri |
| Skrip persiapan dataset (`00_`, `01_`) | Claude membantu menyusun kerangka kode Python | Menjalankan skrip secara lokal, memeriksa distribusi data dan `docs/dataset_meta.json` |
| Skrip benchmark Redis (`02_redis_benchmark.py`) | Claude membantu menyusun dan merapikan skrip | Menjalankan 3 pengulangan penuh di lokal; memeriksa keluaran JSON mentah dan tangkapan layar `redis-cli` |
| Skrip benchmark Couchbase (`03_couchbase_benchmark.py`) | Claude membantu menulis skrip dan *debugging* galat (UUID folder data, kunci statistik indeks) | Menyiapkan cluster dan bucket Magma lewat UI Couchbase; menjalankan *smoke test* dan 3 pengulangan penuh; memeriksa rencana `EXPLAIN` dan `system:indexes` |
| Skrip ringkasan (`04_summarize.py`) | Claude membantu membuat draf awal skrip; finalisasi oleh Nikah | Menjalankan skrip di lokal untuk memastikan grafik dan angka sesuai dengan JSON mentah |
| Pencarian dan penyusunan referensi (`docs/referensi.md`) | Claude membantu menyarankan beberapa kata kunci/kandidat tambahan dan merapikan format sitasi APA | Mencari dan mengumpulkan sebagian referensi secara mandiri lewat internet (portal jurnal, Google Scholar, dokumentasi resmi Redis & Couchbase), lalu membuka DOI/URL dan mencocokkan isi seluruh referensi dengan klaim di teks |
| Draf laporan dan paper JICSA | Claude membantu menyusun kerangka, merapikan struktur tabel/grafik, dan menerjemahkan kalimat teknis | Mencocokkan seluruh angka dengan `results/summary.md`; menyunting ulang gaya bahasa dan memastikan keaslian analisis |
| Peninjauan kualitas draf dan `README.md` | Claude membantu revisi format APA & Subbab 4.5/4.6; Gemini memberi kritik tajam terhadap draf 1–2, menilai terhadap rubrik, dan merapikan struktur `README.md` | Memilih kritik yang relevan, memutuskan isi akhir dokumen, dan memastikan tidak ada placeholder tersisa |

## Batasan yang Tetap Dikerjakan Mandiri

- Seluruh data performa berasal dari eksekusi langsung pada laptop kelompok (ASUS Vivobook Go E1404FA, Ryzen 5 7520U, 16 GB RAM), **bukan** angka buatan AI.
- Embedding pada dataset dibuat oleh pihak penyedia dataset (`all-MiniLM-L6-v2` pada `Supabase/wikipedia-en-embeddings`), bukan oleh kelompok maupun AI asisten.
- Sebagian referensi dicari secara mandiri melalui internet (portal jurnal, Google Scholar, dokumentasi resmi), dan seluruh sitasi yang digunakan diperiksa kembali terhadap sumber aslinya.
