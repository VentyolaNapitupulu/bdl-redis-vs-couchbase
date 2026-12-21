# Studi Kasus Bonus: Arsitektur Hibrida RAG Chatbot Layanan Akademik Institut Teknologi Del

Rancangan ini memetakan hasil eksperimen **Redis 8.2.5** dan **Couchbase Server Enterprise 8.0.0** ke dalam arsitektur produksi nyata untuk **Chatbot Layanan Akademik Institut Teknologi Del (IT Del)** berbasis *Retrieval-Augmented Generation* (RAG).

---

## 1. Konteks Masalah & Kebutuhan Sistem

Chatbot Layanan Akademik IT Del melayani mahasiswa, dosen, dan staf terkait peraturan akademik, kalender akademik, silabus mata kuliah, prosedur administrasi (Cuti, KRS, MBKM, Tugas Akhir), dan pedoman kemahasiswaan. Beban kerja ini memiliki karakteristik berikut:
1. **Korpus dokumen kaya & sering direvisi:** Dokumen SK rektor, buku pedoman, dan FAQ terstruktur dalam beragam kategori/fakultas (`short`, `medium`, `long` + metadata versi, tanggal berlaku, unit penerbit) yang membutuhkan **riwayat audit** dan **konsistensi data induk**.
2. **Pencarian semantik berlatensi rendah:** Mahasiswa mengharapkan respons chatbot di bawah 1–2 detik termasuk waktu generasi LLM, sehingga fase *vector retrieval* idealnya berada di bawah **10 ms**.
3. **Memori sesi & log percakapan persisten:** Riwayat percakapan jangka pendek (konteks *multi-turn*) harus diakses sangat cepat, sementara log percakapan jangka panjang dan umpan balik pengguna harus tersimpan persisten di disk untuk evaluasi dan *fine-tuning*.

---

## 2. Pembagian Peran Arsitektur Hibrida (Couchbase + Redis)

Berdasarkan hasil benchmark pada [results/summary.md](../results/summary.md), kedua sistem dipasangkan sesuai keunggulan masing-masing:

| Lapisan | Teknologi | Peran Spesifik & Alasan Berbasis Data Benchmark |
|---|---|---|
| **System of Record & Long-Term Log** | **Couchbase Server Enterprise 8.0.0 (Magma)** | Menyimpan dokumen induk peraturan akademik (teks utuh, versi, status aktif, hak akses, *chunks* JSON), serta log percakapan dan umpan balik jangka panjang. Memanfaatkan persistensi disk **Magma**, pembaruan parsial *Sub-Document* (`p95 = 3.803 ms`), transaksi ACID saat pembaruan versi dokumen, serta kueri analitik **SQL++** untuk audit dan pelaporan admin. |
| **Vector Retrieval & Session/Semantic Cache** | **Redis 8.2.5 (HNSW + Hash/TTL)** | Menyimpan indeks vektor **HNSW** (`FLOAT32`, 384 dim) hanya untuk *chunk* aktif yang sering diakses (`p95 = 3.695 ms` pada `ef=50`, `recall@10 = 0.9582`; atau `4.135 ms`, `0.9805` pada `ef=100`), ditambah *session state* percakapan (`TTL`) dan *semantic cache* pertanyaan FAQ berulang (`read_by_key p95 = 1.869 ms`). |

### Diagram Alur Arsitektur

```text
[Pengguna / Aplikasi Web & Telegram IT Del]
                   │
                   ▼
        [API Gateway & RAG Orchestrator (Python / LangChain)]
          ├── 1. Cek sesi & semantic cache ──► [Redis 8.2.5] (Hash / TTL, p95 ~1.9 ms)
          │        (Cache Hit -> langsung jawab)
          ├── 2. Vector KNN Top-k (HNSW)   ──► [Redis 8.2.5] (ef=100, p95 ~4.1 ms, recall 0.98)
          │        (Kembalikan chunk_id + skor kemiripan)
          ├── 3. Ambil teks & metadata utuh ─► [Couchbase 8.0.0] (KV multi-get / SQL++ filter hak akses)
          ├── 4. Susun prompt & panggil LLM
          └── 5. Simpan log percakapan     ──► [Couchbase 8.0.0] (koleksi chat_logs, durable write)
                                                    ▲
[Pipeline Ingesti Dokumen Akademik]                 │ Sinkronisasi via Eventing / DCP / Kafka
  Upload PDF/SK -> Chunking & Embedding ────────────┘──► Upsert ke Couchbase -> Sinkronisasi vektor aktif ke Redis
```

---

## 3. Alur Eksekusi Kueri End-to-End

1. **Autentikasi & Konteks Sesi:** Orkestrator mengambil ringkasan 5 giliran percakapan terakhir dari Redis (`session:{user_id}`, `read_by_key p95 = 1.869 ms`).
2. **Semantic Cache Check:** Pertanyaan pengguna di-embed (`all-MiniLM-L6-v2` atau model setara). Redis memeriksa kemiripan terhadap kueri FAQ populer di indeks *cache*. Jika skor kosinus melebihi ambang batas (mis. `>= 0.95`) dan versi dokumen belum berubah, jawaban langsung dikembalikan tanpa memanggil LLM.
3. **Hybrid Retrieval (Redis → Couchbase):**
   - Jika *cache miss*, Redis menjalankan `FT.SEARCH idx:academic "*=>[KNN 10 @embedding $vec EF_RUNTIME 100 AS score]"` dengan filter metadata ringkas (`@status:{aktif} @jenjang:{S1}`) sehingga diperoleh kandidat `chunk_id` terbaik dalam ~4 ms.
   - Orkestrator memanggil Couchbase KV (`get_multi` berdasarkan `chunk_id`) untuk mengambil teks lengkap, tautan SK sumber, dan nomor halaman—menghindari penyimpanan teks panjang berlebihan di RAM Redis.
4. **Generasi & Penyimpanan Log:** Konteks dirangkai menjadi *prompt* untuk LLM beserta sitasi dokumen. Jawaban dikirim ke pengguna, sesi diperbarui di Redis dengan `EXPIRE 3600`, dan pasangan `(pertanyaan, chunk_sitasi, jawaban, latensi)` dicatat ke koleksi `chat_logs` di Couchbase.

---

## 4. Analisis Risiko & Strategi Mitigasi

| Risiko | Dampak pada Sistem | Strategi Mitigasi |
|---|---|---|
| **Inkonsistensi / Stale Vector antara Couchbase dan Redis** | Dokumen peraturan yang sudah dicabut di Couchbase masih muncul dari indeks HNSW Redis saat menjawab pertanyaan mahasiswa. | Jadikan Couchbase satu-satunya *source of truth*; jalankan sinkronisasi berbasis **Couchbase Eventing / DCP** (atau *message queue* saat *publish* dokumen) yang otomatis menghapus/memperbarui kunci di Redis, serta lakukan verifikasi status `active=true` saat mengambil teks utuh dari Couchbase sebelum dikirim ke LLM. |
| **Kelebihan Pemakaian RAM Redis (OOM)** | Pada korpus yang membesar, menyimpan seluruh teks + embedding HNSW di Redis memicu *eviction* atau kegagalan penulisan. | Simpan **hanya vektor + `chunk_id` + tag filter ringkas** di Redis (bukan teks artikel utuh), batasi `maxmemory` dengan kebijakan `volatile-lru` hanya untuk kunci *cache* sesi (jangan meng-*evict* kunci vektor aktif), dan manfaatkan **Couchbase Magma** untuk menampung arsip dokumen lama yang jarang diakses. |
| **Latensi & Biaya Operasional Dua Sistem** | Pemeliharaan dua klaster basis data menambah kompleksitas pemantauan, *backup*, dan konfigurasi kredensial. | Terapkan *health check* terpisah: jika Redis sementara tidak tersedia, orkestrator dapat melakukan **graceful degradation** dengan mengalihkan kueri vektor langsung ke **Couchbase Hyperscale/Composite Vector Index** (`p95 ~22.9 ms` pada `nprobes=20`) sehingga layanan chatbot tetap berjalan tanpa *downtime*. |
| **Kualitas Jawaban & Halusinasi LLM** | Konteks yang kurang relevan atau tercampur antar-prodi menghasilkan jawaban akademik yang keliru. | Terapkan filter metadata wajib (`prodi`, `tahun_akademik`, `status_dokumen`), tampilkan sumber SK/pasal rujukan pada setiap jawaban, dan audit log di koleksi `chat_logs` Couchbase secara berkala menggunakan SQL++. |

---

## Rujukan Terkait
- Lewis et al. (2020), *Retrieval-Augmented Generation for Knowledge-Intensive NLP Tasks* (NeurIPS 33).
- Fan et al. (2024), *A Survey on RAG Meeting LLMs* (KDD '24, DOI: `10.1145/3637528.3671470`).
- Pan et al. (2024), *Survey of Vector Database Management Systems* (VLDB J. 33, DOI: `10.1007/s00778-024-00864-x`).
- Dokumentasi `langchain-couchbase` (`CouchbaseQueryVectorStore` & `CouchbaseCache`).
