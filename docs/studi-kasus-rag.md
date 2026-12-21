# Studi Kasus Bonus: Arsitektur Hibrida RAG Chatbot Layanan Akademik Institut Teknologi Del

- **Mata Kuliah:** 12S3102 Basis Data Lanjut — S1 Sistem Informasi, FITE, Institut Teknologi Del (2026)
- **Kelompok 9:** Nikah Suchia Panjaitan (12S24041) & Ventyola Rohani Napitupulu (12S24042)
- **Dosen Pengampu:** Humasak Tommy Argo Simanjuntak, ST, M.ISD
- **Lingkungan Referensi:** Python 3.13.5, `redis-py` 8.2.1, `couchbase` SDK 4.7.1

Rancangan ini memetakan hasil eksperimen **Redis 8.2.5** dan **Couchbase Server Enterprise 8.0.0** ke dalam arsitektur produksi untuk **Chatbot Layanan Akademik Institut Teknologi Del (IT Del)** berbasis *Retrieval-Augmented Generation* (RAG).

---

## 1. Konteks Masalah & Kebutuhan Sistem

Chatbot Layanan Akademik IT Del melayani pertanyaan terkait peraturan akademik, kalender akademik, silabus, prosedur KRS/cuti/MBKM/Tugas Akhir, dan pedoman kemahasiswaan. Beban kerja ini menuntut:
1. **System of Record Persisten (**ACID** & *Nonvolatile Storage*):** Dokumen SK rektor, buku pedoman, dan log percakapan harus tersimpan persisten di disk dengan versi yang konsisten dan dapat diaudit.
2. **Vector Retrieval & Session Cache Berlatensi Rendah (**BASE** & *Volatile Storage*):** Fase *retrieval* sebaiknya berada di bawah **10 ms** agar total latensi respons chatbot tetap interaktif.
3. **Kapasitas Memori Terkontrol:** Hanya vektor aktif dan *cache* sesi yang ditempatkan di RAM (*volatile storage*), sedangkan teks panjang dan log historis tetap di disk (**Magma**).

---

## 2. Pembagian Peran Arsitektur Hibrida (Couchbase + Redis)

| Lapisan | Teknologi & Sifat | Peran Spesifik & Bukti Empiris |
|---|---|---|
| **System of Record & Long-Term Log** | **Couchbase 8.0.0 (Magma)** — *Nonvolatile/Stable Storage*, **ACID**, opsi replikasi **two-safe** (`PERSIST_TO_MAJORITY`) | Menyimpan dokumen induk peraturan akademik (pola **embedded** untuk metadata + daftar *chunk*) dan log percakapan jangka panjang (pola **reference** ke `doc_id` dan `chunk_id`). Memanfaatkan *Sub-Document* `mutate_in` (`p95 = 3.803 ms`), transaksi **ACID** saat rilis versi SK baru, **OCC (`CAS`)**, dan kueri analitik **SQL++**. |
| **Vector Retrieval & Cache Sesi** | **Redis 8.2.5 (HNSW + Hash/TTL)** — *Volatile Storage*, **BASE**, **AOF redo log / RDB checkpoint**, replikasi **one-safe** | Menyimpan indeks vektor **HNSW** (`FLOAT32`, 384 dim) untuk ~5.000 *chunk* aktif (`p95 = 3.695 ms` pada `ef=50`, `recall@10 = 0.9582`; atau `4.135 ms`, `0.9805` pada `ef=100`), ditambah *session state* dan *semantic cache* FAQ (`read_by_key p95 = 1.869 ms`). |

---

## 3. Desain Skema Data

### A. Skema JSON Couchbase (Bucket `itdel_akademik`)

1. **Pola *Embedded* — Koleksi `academic_docs`** (metadata dokumen + *chunks* disatukan agar terbaca atomik dalam 1 operasi KV `get`):

```json
{
  "doc_id": "sk_akademik_2026_01",
  "title": "Pedoman Penyelenggaraan Pendidikan IT Del 2026",
  "category": "peraturan_akademik",
  "prodi": "S1_SI",
  "effective_date": "2026-08-01",
  "version": 3,
  "status": "active",
  "chunks": [
    {
      "chunk_id": "sk_akademik_2026_01#c012",
      "section": "Pasal 14 - Cuti Akademik",
      "text": "Mahasiswa dapat mengajukan cuti akademik paling lama dua semester...",
      "text_length": 412
    }
  ]
}
```

2. **Pola *Reference* — Koleksi `chat_logs`** (merujuk `session_id`, `doc_id`, `chunk_id`, dan `version` tanpa menyalin ulang teks dokumen):

```json
{
  "log_id": "log_20261221_00941",
  "session_id": "sess_12S24041_web",
  "user_role": "mahasiswa",
  "query": "Berapa maksimal semester untuk pengajuan cuti akademik?",
  "answer": "Berdasarkan SK Akademik Pasal 14 (v3), maksimal 2 semester.",
  "referenced_chunks": [
    {
      "doc_id": "sk_akademik_2026_01",
      "chunk_id": "sk_akademik_2026_01#c012",
      "doc_version": 3,
      "score": 0.914
    }
  ],
  "cache_hit": false,
  "latency_ms": 642.5,
  "created_at": "2026-12-21T14:20:05+07:00"
}
```

### B. Skema Redis Hash (`idx:academic` & Cache Sesi)

1. **Hash Vektor Aktif** (`key: chunk:sk_akademik_2026_01#c012`):

| Field Redis Hash | Tipe Indeks / Nilai | Contoh Isi |
|---|---|---|
| `doc_id` | `TagField` | `"sk_akademik_2026_01"` |
| `chunk_id` | `TagField` | `"sk_akademik_2026_01#c012"` |
| `prodi` | `TagField` | `"S1_SI"` |
| `status` | `TagField` | `"active"` |
| `version` | `NumericField` | `3` |
| `embedding` | `VectorField (HNSW, FLOAT32, DIM=384, COSINE)` | *1.536 byte binary float32* |

2. **Hash Sesi & Semantic Cache** (`key: session:{session_id}` dan `semcache:{query_hash}`):

| Key Pattern | Field Utama | Kebijakan TTL & Validasi |
|---|---|---|
| `session:sess_12S24041_web` | `last_turns_json`, `prodi`, `updated_at` | `EXPIRE 3600` (1 jam) |
| `semcache:8f2a9c...` | `query_emb` (`FLOAT32`), `answer`, `doc_id`, `doc_version` | `EXPIRE 86400`; sah hanya jika `doc_version` sama dengan versi aktif |

---

## 4. Estimasi Kapasitas RAM Redis (~5.000 Chunk)

Berdasarkan data korpus akademik IT Del yang diperkirakan sekitar **~5.000 *chunk*** (384 dimensi `FLOAT32`):
- **Vektor mentah:** $5.000 \times 384 \times 4\text{ byte} = 7.680.000\text{ byte} \approx \mathbf{7,32\text{ MiB}}$ (~7,68 MB desimal).
- **Overhead graf HNSW & Hash metadata:** Dari hasil empiris benchmark pada [results/summary.md](../results/summary.md), 100.000 vektor HNSW (`M=16`, `EF_CONSTRUCTION=200`) memakan `ft_vector_index_mb = 181.7 MB` (`~1,82 MB` per 1.000 vektor). Untuk 5.000 *chunk*, struktur indeks vektor + metadata Hash ringkas (`doc_id`, `chunk_id`, `version`, `status`, `prodi`) serta *session/semantic cache* diperkirakan hanya membutuhkan **~9–10 MB RAM** di *volatile storage*.
- Angka ini sangat ringan dibandingkan menyimpan seluruh teks dokumen dan riwayat percakapan di Redis, sekaligus membuktikan bahwa pemisahan penyimpanan teks/log ke **Couchbase Magma** menjaga jejak RAM tetap minimal.

---

## 5. Alur Kueri & Sinkronisasi Berbasis Versi

```text
[Pengguna IT Del] ──► [Orkestrator RAG (Python)]
  1. Baca sesi & semantic cache ──► [Redis 8.2.5] (Hash + TTL, p95 ~1.9 ms)
  2. Validasi versi cache       ──► Cocokkan semcache.doc_version vs active_version
  3. Vector KNN (jika miss)     ──► [Redis 8.2.5] (HNSW ef=100, p95 ~4.1 ms, recall ~0.98)
  4. Ambil teks SK + cek status ──► [Couchbase 8.0.0] (KV get academic_docs, verify status=="active" & version)
  5. Simpan log referensi       ──► [Couchbase 8.0.0] (insert chat_logs, two-safe durability opsional)
```

### Mekanisme Sinkronisasi Berbasis Versi
1. **Pembaruan Dokumen Induk (ACID + OCC `CAS`):** Admin mengunggah revisi SK ke Couchbase dalam transaksi **ACID** (dilindungi `CAS` agar tidak terjadi bentrokan suntingan paralel) yang menaikkan `version` menjadi $v+1$ dan menandai dokumen lama `archived`.
2. **Propagasi ke Redis (OCC `WATCH` + Version Tag):** Worker sinkronisasi (via Couchbase Eventing/DCP) meng-upsert *chunk* versi $v+1$ ke Redis, memperbarui kunci `doc_version:{doc_id}` menggunakan **`WATCH` + `MULTI/EXEC`**, lalu menghapus *chunk* versi lama (`version < v+1`).
3. **Verifikasi Ganda Saat Retrieval:** Ketika Redis mengembalikan kandidat `chunk_id` + `version`, orkestrator mengambil dokumen dari Couchbase `academic_docs` dan memastikan `couchbase_doc.version == redis_chunk.version` serta `status == "active"` sebelum menyusun *prompt* LLM.

---

## 6. Analisis Risiko & Strategi Mitigasi

| Risiko | Dampak | Strategi Mitigasi |
|---|---|---|
| **Stale Vector / Cache Saat SK Direvisi** | Mahasiswa menerima kutipan peraturan yang sudah dicabut. | Terapkan **sinkronisasi berbasis `version`** (`doc_version` check) dan verifikasi `status == "active"` di Couchbase sebelum jawaban dikirim ke LLM. |
| **Kehilangan Data pada Node Failure** | Mutasi terbaru hilang jika *crash* terjadi sebelum flush. | Data induk & log audit disimpan di **Couchbase Magma** (*nonvolatile*) dengan opsi durabilitas **two-safe** (`PERSIST_TO_MAJORITY`); Redis hanya berfungsi sebagai lapisan *cache/index* (**BASE** + **AOF/RDB** opsional) yang dapat dibangun ulang penuh dari Couchbase. |
| **Redis Tidak Tersedia Sementara** | Pencarian HNSW ~4 ms terganggu. | **Graceful degradation:** alihkan kueri vektor sementara ke **Couchbase Hyperscale/Composite Vector Index** (`p95 ~22.9 ms` pada `nprobes=20`) sehingga layanan chatbot tetap aktif tanpa *downtime*. |

---

## Rujukan Terkait
- Silberschatz, Korth, & Sudarshan (2020), *Database System Concepts* (7th ed., McGraw-Hill).
- Lewis et al. (2020), *Retrieval-Augmented Generation for Knowledge-Intensive NLP Tasks* (NeurIPS 33).
- Fan et al. (2024), *A Survey on RAG Meeting LLMs* (KDD '24, DOI: `10.1145/3637528.3671470`).
- Wang, Yang, & Liu (2025), *Research on the Construction and Application of RAG Model Based on Knowledge Graph* (Scientific Reports 15, DOI: `10.1038/s41598-025-21222-z`).
- Susilo et al. (2026), *Enhancing student academic services through AI-driven virtual assistants using the RAG method* (JITP, DOI: `10.21831/jitp.v13i1.83632`).
