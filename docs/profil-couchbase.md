# Profil Teknis: Couchbase Server Enterprise 8.0.0 (Dimensi 1–7)

- **Mata Kuliah:** 12S3102 Basis Data Lanjut — S1 Sistem Informasi, FITE, Institut Teknologi Del (2026)
- **Kelompok 9:** Nikah Suchia Panjaitan (12S24041) & Ventyola Rohani Napitupulu (12S24042)
- **Dosen Pengampu:** Humasak Tommy Argo Simanjuntak, ST, M.ISD
- **Lingkungan Pengujian:** Python 3.13.5, `redis-py` 8.2.1, `couchbase` SDK 4.7.1

Dokumen ini merangkum profil **Couchbase Server Enterprise 8.0.0** (build 3777) untuk **Dimensi 1 sampai 7**, termasuk kaitannya dengan konsep penyimpanan, pemulihan, konkurensi, konsistensi, dan replikasi (materi kuliah Minggu 9–13). Dimensi 8 (evaluasi performa empiris) dirangkum pada [results/summary.md](../results/summary.md) dan [docs/catatan.md](catatan.md).

---

## Dimensi 1: Tujuan Desain, Sejarah, & Konteks

Couchbase lahir dari penggabungan proyek **Membase** (sistem *key-value* terdistribusi berbasis Memcached dengan persistensi) dan **Apache CouchDB** (basis data dokumen JSON) pada tahun 2011. Sejak awal, Couchbase dirancang sebagai platform data operasional berlatensi rendah dengan arsitektur *memory-first* yang menggabungkan akses *key-value* sub-milidetik dan pemrosesan kueri JSON deklaratif [Borkar et al., 2016; Sadalage & Fowler, 2012].

Pada **Couchbase Server 8.0**, fokus pengembangan diperluas menjadi platform data terpadu untuk aplikasi *hyperscale AI* dan *operational analytics*, dengan dua pembaruan utama yang relevan bagi studi ini:
1. Penetapan **Magma** (dengan 128 vBucket per bucket sebagai *default*) sebagai *storage engine* standar untuk rasio data-terhadap-memori tinggi.
2. Pengenalan **Hyperscale Vector Index** dan **Composite Vector Index** pada layanan *Index/Query* (GSI) selain *Search Vector Index* pada layanan *Full-Text Search* (FTS) yang sudah hadir sejak versi 7.6.

**Kategori NoSQL:** *Multi-model* dengan fondasi utama **Document Store (JSON)** dan **Key-Value Store** berkinerja tinggi, dilengkapi kemampuan *Full-Text Search* dan *Vector Search* terintegrasi.

---

## Dimensi 2: Model Data & Dukungan Vektor

### Hierarki Model Data
Couchbase mengorganisasikan data dalam empat tingkat hierarki logis:
- **Cluster** → **Bucket** (unit isolasi sumber daya memori, *storage engine*, replika, dan kuota) → **Scope** (pengelompokan logis setara *schema* atau *tenant*) → **Collection** (wadah dokumen bertipe sejenis, setara tabel relasional).
- Setiap dokumen memiliki **kunci unik** (maksimal 250 byte), **metadata** (CAS/*Compare-And-Swap*, TTL, flags), dan **isi** berupa JSON (hingga 20 MiB per dokumen) atau data biner.
- Tidak ada skema kaku pada tingkat bucket/collection (*schema-flexible*), mendukung pola pemodelan **embedded** maupun **reference** sesuai pola akses kueri. Pada eksperimen ini setiap dokumen Wikipedia menyimpan `id`, `title`, `text`, `text_length`, `length_bucket`, dan `embedding` (array 384 float).

### Dukungan Vektor (Couchbase Server 8.0)
Couchbase Server 8.0 menyediakan tiga jenis indeks vektor sesuai pola beban kerja:
1. **Hyperscale Vector Index (GSI):** Diperkenalkan pada Server 8.0 melalui `CREATE VECTOR INDEX ... USING GSI`, dioptimalkan untuk dataset vektor bervolume besar dengan jejak memori terkontrol dan mendukung kuantisasi (seperti `IVF,SQ8` pada eksperimen ini).
2. **Composite Vector Index (GSI):** Menggabungkan kolom skalar (filter terstruktur) dengan kolom vektor dalam satu indeks sekunder global (*pre-filtering* atau filter gabungan).
3. **Search Vector Index (FTS):** Berjalan di layanan Search untuk pencarian hibrida (*vector* + teks lengkap + geospasial + rentang numerik).

---

## Dimensi 3: Arsitektur Penyimpanan, Persistensi, & Mesin Indeks

### *Volatile Storage* vs. *Nonvolatile / Stable Storage* (Minggu 10–11)
Dalam teori sistem basis data [Silberschatz et al., 2020], media penyimpanan dibedakan menjadi **volatile storage** (RAM/memori utama yang cepat namun hilang saat daya mati) dan **nonvolatile / stable storage** (SSD/NVMe yang tahan terhadap kegagalan daya):
- **Couchbase 8.0** menggabungkan *Managed Cache* di **volatile storage** (RAM) untuk jalur baca/tulis cepat dengan **nonvolatile / stable storage** berbasis disk melalui *storage engine* **Magma** (*default* di 8.0, 128 vBucket). Magma memakai paradigma *index-plus-log* dengan *Write-Ahead Log* (WAL) dan *concurrent incremental compaction* sehingga kapasitas korpus dapat jauh melampaui RAM (kuota minimum bucket turun hingga 100 MiB) sambil menekan *write amplification* [Lakshman et al., 2022]. Kebijakan *ejection* (`Value-only` atau `Full Ejection`) mengatur pemindahan nilai dari *volatile* RAM ketika memori penuh (pada eksperimen: Magma 1 GiB RAM, `Full Ejection`, kompresi `Passive`).
- **Kontras dengan Redis 8.2.5:** Redis menaruh seluruh data dan graf HNSW di **volatile storage** (RAM), lalu menuliskan salinan ke **nonvolatile storage** melalui dua mekanisme pemulihan: **AOF (*Append-Only File*) sebagai *redo log*** yang mencatat setiap operasi mutasi (`--appendonly yes --appendfsync everysec`), serta **RDB sebagai *checkpoint* / snapshot *point-in-time*** periodik. Karena `appendfsync everysec` melakukan *flush* ke disk setiap 1 detik, masih ada jendela kehilangan mutasi < 1 detik bila terjadi *crash* mendadak.

### *Multidimensional Scaling* (MDS) & Indeks Vektor (`IVF,SQ8`)
Layanan inti Couchbase—**Data (KV)**, **Index (GSI)**, **Query (SQL++)**, **Search (FTS)**, **Analytics**, dan **Eventing**—bersifat modular dan dapat diskalakan secara independen (*Multidimensional Scaling*). Pada pengujian lokal satu node, hanya layanan Data, Query, Index, dan Search yang diaktifkan (`Data 1024 MB`, `Index 512 MB`, `Search 512 MB`).

Berbeda dengan Redis yang membangun graf HNSW secara sinkron saat *insert*, *Hyperscale Vector Index* (`IVF,SQ8`) dibangun secara *deferred* (`BUILD INDEX`) setelah data dimuat agar *codebook/centroid* klaster (*Inverted File*, IVF) dilatih dari sampel korpus, serta mengompresi komponen vektor dengan kuantisasi skalar 8-bit (SQ8) [Jégou et al., 2011]. Parameter `nprobes` mengatur jumlah partisi klaster yang dipindai saat pencarian ANN.

---

## Dimensi 4: Bahasa Kueri & Kemampuan Pemrosesan

Couchbase menyediakan tiga jalur akses yang saling melengkapi:
1. **Key-Value (KV) API langsung:** Operasi `get`, `upsert`, `upsert_multi`, `replace`, dan `remove` langsung menuju node pemilik *vBucket* dalam satu *network hop*.
2. **Sub-Document API (`mutate_in` / `lookup_in`):** Memperbarui atau membaca sebagian *field* JSON di sisi server tanpa mengirim ulang seluruh dokumen—terbukti mempercepat operasi `update` benchmark (`p95 = 3.803 ms`, lebih cepat dibandingkan `HSET` Redis `5.791 ms`).
3. **SQL++ (sebelumnya N1QL):** Bahasa kueri deklaratif superset SQL untuk data JSON bersarang, mendukung `JOIN`, `GROUP BY`, agregasi, *prepared statements*, *covering indexes*, serta pencarian vektor `APPROX_VECTOR_DISTANCE(embedding, $qv, "COSINE", nprobes)`.

**Optimasi Kueri:** Indeks sekunder global (**GSI**) seperti `idx_len ON wiki(text_length)` dan `idx_bucket ON wiki(length_bucket, text_length)` memungkinkan *covering index scan* tanpa mengambil dokumen utuh dari Data Service bila seluruh atribut `SELECT` tercakup di indeks. Pada benchmark ini kueri SQL++ dijalankan secara *ad hoc* (membawa biaya *parsing* per kueri); opsi `--prepared` disarankan di produksi.

---

## Dimensi 5: Konsistensi, Konkurensi, & Transaksi (ACID vs. BASE, OCC)

- **ACID vs. BASE (Minggu 9 & 11):**
  - **Couchbase 8.0** menyediakan jaminan **ACID** penuh pada level dokumen tunggal dan **Distributed Multi-Document & Multi-Bucket ACID Transactions** (melalui `cluster.transactions().run(...)` pada SDK maupun `BEGIN WORK` / `COMMIT` / `ROLLBACK` di SQL++) dengan isolasi *Monotonic Atomic View* serta *staged writes* sehingga mutasi yang belum di-commit tidak terlihat oleh pembaca lain [Silberschatz et al., 2020; Couchbase Docs].
  - **Kontras dengan Redis:** Redis umumnya diposisikan lebih dekat ke paradigma **BASE** (*Basically Available, Soft-state, Eventual consistency*) pada replikasi dan klaster [Pritchett, 2008; Brewer, 2012]. Blok `MULTI/EXEC` pada Redis bersifat atomik dalam urutan eksekusi di satu antrean, tetapi **tidak memiliki *rollback*** ketika salah satu perintah di tengah transaksi gagal secara semantik.
- **Kontrol Konkurensi Optimistik (OCC — Minggu 11):**
  - **Couchbase** menerapkan **OCC** berbasis nilai **CAS (*Compare-And-Swap*)** pada setiap dokumen (pembaruan ditolak jika versi CAS berubah sejak dibaca), di samping *pessimistic locking* (`getAndLock`).
  - **Redis** menerapkan **OCC** melalui perintah **`WATCH`** sebelum `MULTI/EXEC`: jika kunci yang diawasi berubah oleh klien lain sebelum `EXEC`, seluruh blok transaksi dibatalkan (*abort*) dan aplikasi melakukan *retry*.
- **Posisi CAP:** Pada operasi KV tunggal, Couchbase cenderung **CP** (*strong consistency* per dokumen pada *active vBucket*), sedangkan klaster Redis dengan replikasi asinkron cenderung **AP/eventual** saat partisi jaringan [Gilbert & Lynch, 2002].

---

## Dimensi 6: Skalabilitas, Replikasi (*One-Safe* vs. *Two-Safe*), & Ketersediaan Tinggi

- **Sharding Berbasis vBucket:** Setiap bucket dipecah menjadi partisi logis **vBucket** (1.024 vBucket standar, atau 128 vBucket *default* pada Magma di 8.0). SDK menyimpan peta *vBucket-to-node* sehingga klien melakukan *hashing* kunci langsung ke node pemilik (*zero-hop routing*).
- **Database Change Protocol (DCP):** Protokol *streaming* memori-ke-memori berlatensi rendah yang mengalirkan mutasi per *vBucket* ke replika intra-klaster, layanan *Index/Query/Search/Eventing*, dan **XDCR** (*Cross-Datacenter Replication*).
- **Replikasi *One-Safe* vs. *Two-Safe* (Minggu 12):**
  - Dalam replikasi terdistribusi [Silberschatz et al., 2020], mode **one-safe** menganggap penulisan selesai segera setelah tercatat di node primer (*active vBucket*), lalu direplikasi secara asinkron ke salinan (*replica*). Mode **default Couchbase** (`durability = NONE`) maupun replikasi standar **Redis** (tanpa `WAIT`) berperilaku **one-safe**: latensi rendah, tetapi berisiko kehilangan mutasi terbaru jika node primer gagal sebelum replikasi selesai.
  - Sebaliknya, mode **two-safe** menunda konfirmasi sukses hingga minimal replika sinkron menerima/menyimpan mutasi. Pada Couchbase 8.0, hal ini diatur per operasi lewat tingkat durabilitas **`MAJORITY`**, **`MAJORITY_AND_PERSIST_TO_ACTIVE`**, atau **`PERSIST_TO_MAJORITY`** (*synchronous durability*), yang menjamin ketahanan terhadap *failover* dengan konsekuensi peningkatan latensi penulisan.
- **Rebalance Online:** Penambahan/pengurangan node memindahkan *vBucket* secara daring tanpa menghentikan lalu lintas aplikasi.

---

## Dimensi 7: Ekosistem, Lisensi, & Integrasi AI

- **Lisensi:** Couchbase tersedia dalam **Community Edition** dan **Enterprise Edition** (Business Source License / langganan komersial; gratis untuk evaluasi dan pengembangan non-produksi). Eksperimen ini menggunakan `couchbase/server:enterprise-8.0.0` untuk evaluasi akademik.
- **Ekosistem SDK & AI:** SDK resmi Python (`couchbase` 4.7.1) serta paket **`langchain-couchbase`** menyediakan `CouchbaseQueryVectorStore` (untuk *Hyperscale* dan *Composite Vector Index* Server 8.0+), `CouchbaseSearchVectorStore` (FTS), dan `CouchbaseCache` / *Semantic Caching* untuk sistem RAG dan memori agen AI.

---

## Rujukan Utama
- Silberschatz, Korth, & Sudarshan (2020), *Database System Concepts* (7th ed., McGraw-Hill).
- Sadalage & Fowler (2012), *NoSQL Distilled* (Addison-Wesley).
- Borkar et al. (2016), *Have your data and query it too* (SIGMOD '16, DOI: `10.1145/2882903.2904443`).
- Lakshman et al. (2022), *Magma: A High Data Density Storage Engine Used in Couchbase* (PVLDB 15(12), DOI: `10.14778/3554821.3554839`).
- Pritchett (2008), *BASE: An ACID Alternative* (ACM Queue, DOI: `10.1145/1394127.1394128`); Brewer (2012), *CAP Twelve Years Later* (DOI: `10.1109/MC.2012.37`).
