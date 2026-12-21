# Profil Teknis: Couchbase Server Enterprise 8.0.0 (Dimensi 1–7)

Dokumen ini merangkum profil **Couchbase Server Enterprise 8.0.0** (build 3777) untuk **Dimensi 1 sampai 7** dalam evaluasi Kelompok 9 (*12S3102 Basis Data Lanjut*). Dimensi 8 (evaluasi performa empiris) dirangkum terpisah pada [results/summary.md](../results/summary.md) dan [docs/catatan.md](catatan.md).

---

## Dimensi 1: Tujuan Desain, Sejarah, & Konteks

Couchbase lahir dari penggabungan proyek **Membase** (sistem *key-value* terdistribusi berbasis Memcached dengan persistensi) dan **Apache CouchDB** (basis data dokumen JSON) pada tahun 2011. Sejak awal, Couchbase dirancang sebagai platform data operasional berlatensi rendah dengan arsitektur *memory-first* yang menggabungkan akses *key-value* sub-milidetik dan pemrosesan kueri JSON deklaratif [Borkar et al., 2016].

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
- Tidak ada skema kaku pada tingkat bucket/collection; struktur dokumen dapat berevolusi (*schema-flexible*), sebagaimana pada eksperimen ini setiap dokumen Wikipedia menyimpan `id`, `title`, `text`, `text_length`, `length_bucket`, dan `embedding` (array 384 float).

### Dukungan Vektor (Couchbase Server 8.0)
Couchbase Server 8.0 menyediakan tiga jenis indeks vektor sesuai pola beban kerja:
1. **Hyperscale Vector Index (GSI):** Diperkenalkan pada Server 8.0 melalui perintah `CREATE VECTOR INDEX ... USING GSI`, dioptimalkan untuk dataset vektor bervolume besar dengan jejak memori terkontrol dan mendukung kuantisasi (seperti `IVF,SQ8` pada eksperimen ini).
2. **Composite Vector Index (GSI):** Menggabungkan kolom skalar (filter terstruktur) dengan kolom vektor dalam satu indeks sekunder global (*pre-filtering* atau filter gabungan).
3. **Search Vector Index (FTS):** Berjalan di layanan Search untuk pencarian hibrida (*vector* + teks lengkap + geospasial + rentang numerik).

---

## Dimensi 3: Arsitektur Penyimpanan & Mesin Indeks

### *Memory-First* & Storage Engine Magma
Couchbase memisahkan jalur baca/tulis cepat (*Managed Cache* di RAM) dari penyimpanan persisten di disk melalui **Magma** (*default* di 8.0) atau **Couchstore** (*legacy*):
- **Magma** dirancang dengan paradigma *index-plus-log* dan *LSM-like concurrent incremental compaction* untuk mendukung rasio data-terhadap-memori yang jauh lebih besar daripada RAM tersedia (misalnya kuota bucket minimum turun hingga 100 MiB dengan 128 vBucket di 8.0), sekaligus menekan *write amplification* [Lakshman et al., 2022].
- Kebijakan *ejection* (`Value-only` atau `Full Ejection`) mengatur apakah hanya metadata atau keseluruhan nilai dokumen yang dapat dikeluarkan dari RAM saat kapasitas memori penuh. Pada eksperimen Kelompok 9, bucket `wiki` menggunakan Magma (128 vBucket, 1 GiB RAM, `Full Ejection`, kompresi `Passive`).

### *Multidimensional Scaling* (MDS)
Layanan inti Couchbase—**Data (KV)**, **Index (GSI)**, **Query (SQL++)**, **Search (FTS)**, **Analytics**, dan **Eventing**—bersifat modular dan dapat diskalakan secara independen per node (*Multidimensional Scaling*). Pada pengujian lokal satu node, hanya layanan Data, Query, Index, dan Search yang diaktifkan (`Data 1024 MB`, `Index 512 MB`, `Search 512 MB`), sedangkan Analytics, Eventing, dan Backup dimatikan.

### Mekanisme Indeks Vektor (`IVF,SQ8` pada GSI)
Berbeda dengan Redis yang membangun graf HNSW secara sinkron saat *insert*, *Hyperscale Vector Index* (`IVF,SQ8`) dibangun secara *deferred* (`BUILD INDEX`) setelah data dimuat agar *codebook* / *centroid* klaster (*Inverted File*, IVF) dapat dilatih dari sampel korpus, serta mengompresi komponen vektor dengan kuantisasi skalar 8-bit (SQ8) [Jégou et al., 2011; Couchbase Docs]. Parameter waktu-kueri `nprobes` mengatur jumlah partisi klaster yang dipindai saat pencarian *approximate nearest neighbor* (ANN).

---

## Dimensi 4: Bahasa Kueri & Kemampuan Pemrosesan

Couchbase menyediakan tiga jalur akses yang saling melengkapi:
1. **Key-Value (KV) API langsung:** Operasi `get`, `upsert`, `upsert_multi`, `replace`, dan `remove` langsung menuju node pemilik *vBucket* dalam satu *network hop* (melewati layanan Query/SQL++).
2. **Sub-Document API (`mutate_in` / `lookup_in`):** Memungkinkan pembacaan atau pembaruan sebagian *field* JSON di sisi server tanpa mengirim ulang seluruh dokumen—sangat efektif untuk dokumen bervektor besar seperti pada operasi `update` benchmark (`mutate_in` pada `text_length` dan `length_bucket` mencatat `p95 = 3.803 ms`, lebih cepat dibandingkan `HSET` Redis `5.791 ms`).
3. **SQL++ (sebelumnya N1QL):** Bahasa kueri deklaratif yang merupakan superset SQL untuk data JSON bersarang, mendukung `JOIN`, `GROUP BY`, agregasi, *window functions*, *prepared statements*, *covering indexes*, serta fungsi pencarian vektor `APPROX_VECTOR_DISTANCE(embedding, $qv, "COSINE", nprobes)`.

**Optimasi Kueri & Indeks:**
- **Global Secondary Index (GSI)** seperti `idx_len ON wiki(text_length)` dan indeks komposit `idx_bucket ON wiki(length_bucket, text_length)` memungkinkan *covering index scan* tanpa mengambil dokumen utuh dari layanan Data apabila seluruh atribut pada `SELECT` sudah tercakup di indeks.
- Catatan dari pengujian: kueri SQL++ *ad hoc* menanggung biaya *parsing* dan perencanaan per kueri, sehingga penggunaan `--prepared` (*prepared statement*) disarankan di lingkungan produksi.

---

## Dimensi 5: Konsistensi, Konkurensi, & Transaksi (CAP / ACID)

- **Posisi CAP & Konsistensi:** Couchbase pada level KV bersifat **CP-cenderung kuat (Strong Consistency per dokumen pada vBucket aktif)** karena setiap kunci hanya memiliki satu *active vBucket* yang melayani seluruh pembacaan dan penulisan standar.
- **Konkurensi:** Didukung melalui *optimistic locking* berbasis nilai **CAS (Compare-And-Swap)** maupun *pessimistic locking* (`getAndLock`).
- **Durabilitas yang Dapat Dikonfigurasi:** Penulis dapat memilih tingkat *durability* per operasi (`NONE`, `MAJORITY`, `MAJORITY_AND_PERSIST_TO_ACTIVE`, `PERSIST_TO_MAJORITY`) sesuai kebutuhan *trade-off* latensi dan ketahanan data terhadap kegagalan node [Brewer, 2012].
- **Transaksi ACID Terdistribusi:** Sejak versi 6.5/7.x dan berlanjut ke 8.0, Couchbase mendukung **Distributed Multi-Document & Multi-Bucket ACID Transactions** baik melalui SDK (`cluster.transactions().run(...)`) maupun pernyataan SQL++ (`BEGIN WORK`, `COMMIT`, `ROLLBACK`) dengan isolasi *Monotonic Atomic View* serta *staged writes* agar data yang belum di-commit tidak terlihat oleh transaksi lain.

---

## Dimensi 6: Skalabilitas, Replikasi, & Ketersediaan Tinggi

- **Sharding Berbasis vBucket:** Setiap bucket dibagi menjadi partisi logis **vBucket** (1.024 vBucket standar, atau 128 vBucket *default* pada Magma di 8.0). SDK menyimpan peta *vBucket-to-node* sehingga klien melakukan *hashing* kunci (CRC32) dan langsung terhubung ke node yang tepat (*zero-hop routing*).
- **Database Change Protocol (DCP):** Protokol *streaming* memori-ke-memori berlatensi rendah yang mengalirkan setiap mutasi per *vBucket* ke:
  1. **Intra-cluster Replica** (0–3 salinan replika pada node berbeda untuk *failover* otomatis).
  2. **Index, Query, Search, & Eventing Services** untuk pembaruan indeks asinkron.
  3. **XDCR (Cross-Datacenter Replication)** untuk replikasi antar-pusat data aktif-aktif atau aktif-pasif.
- **Rebalance Online:** Penambahan atau pengurangan node memindahkan *vBucket* melalui *orchestrator* cluster secara daring tanpa menghentikan lalu lintas aplikasi.

---

## Dimensi 7: Ekosistem, Lisensi, & Integrasi AI

- **Lisensi:** Couchbase tersedia dalam **Community Edition** (Apache 2.0, dengan batasan fitur skala besar dan tanpa MDS penuh/Enterprise vector index tertentu) dan **Enterprise Edition** (lisensi komersial berbasis langganan node/cloud; gratis digunakan untuk pengembangan dan evaluasi non-produksi sesuai syarat lisensi evaluasi Couchbase). Eksperimen ini menggunakan `couchbase/server:enterprise-8.0.0` khusus untuk keperluan evaluasi akademik.
- **Ekosistem SDK & Konektor:** SDK resmi tersedia untuk Python (`couchbase` 4.7.1), Java, Go, Node.js, .NET, C++, PHP, serta konektor Kafka, Spark, dan Kubernetes (*Autonomous Operator*).
- **Integrasi AI & Ekosistem LLM:** Paket resmi **`langchain-couchbase`** menyediakan `CouchbaseQueryVectorStore` (khusus Server 8.0+ untuk *Hyperscale* dan *Composite Vector Index*), `CouchbaseSearchVectorStore` (berbasis FTS), serta `CouchbaseCache` / *Semantic Caching* untuk menyimpan respons LLM dan riwayat percakapan agen AI dalam satu basis data dokumen yang sama.

---

## Rujukan Singkat
- Borkar et al. (2016), *Have your data and query it too* (SIGMOD '16, DOI: `10.1145/2882903.2904443`).
- Lakshman et al. (2022), *Magma: A High Data Density Storage Engine Used in Couchbase* (PVLDB 15(12), DOI: `10.14778/3554821.3554839`).
- Brewer (2012), *CAP twelve years later* (IEEE Computer, DOI: `10.1109/MC.2012.37`).
- Dokumentasi resmi Couchbase Server 8.0 (*What's New*, *Durability*, *Transactions*, *CREATE VECTOR INDEX*, dan `langchain-couchbase`).
