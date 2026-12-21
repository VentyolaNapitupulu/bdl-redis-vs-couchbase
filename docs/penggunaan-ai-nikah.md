# Catatan Penggunaan AI Generatif — Nikah Suchia Panjaitan

- **Pengolahan hasil (`scripts/04_summarize.py`):** Draf awal skrip dari rekan tim disusun dengan bantuan Claude, kemudian Gemini/Google Antigravity digunakan secara terbatas untuk *debugging* sintaks serta merapikan pemformatan tabel Markdown dan tata letak grafik `matplotlib`.
- **Verifikasi:** Seluruh logika perhitungan rata-rata dan simpangan baku sampel (`ddof=1`) diperiksa langsung terhadap data mentah pada 6 file JSON hasil eksperimen Redis dan Couchbase, serta seluruh grafik diverifikasi secara visual sebelum dimasukkan ke repositori.
