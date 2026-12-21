# Referensi awal: Redis vs Couchbase (Kelompok 9)

Disusun 21 Des 2026. Format IEEE. Setiap entri di bagian A dan B sudah dicocokkan
dengan halaman sumbernya (penulis, venue, tahun, halaman, DOI) lewat pencarian web.
Bagian C berisi hal yang BELUM terverifikasi dan tidak boleh dipakai sebelum dicek.
Sebelum masuk ke laporan atau paper, buka sendiri tiap DOI dan pastikan sesuai.

## A. Artikel ilmiah (terverifikasi)

| No | Referensi (IEEE) | Dipakai untuk |
|---|---|---|
| [1] | J. J. Pan, J. Wang, and G. Li, "Survey of vector database management systems," *VLDB J.*, vol. 33, pp. 1591–1615, 2024, doi: 10.1007/s00778-024-00864-x. | Dim 2, 3, 6; AI (pencarian vektor); keterbatasan perbandingan HNSW vs IVF |
| [2] | T. Taipalus, "Vector database management systems: Fundamental concepts, use-cases, and current challenges," *Cogn. Syst. Res.*, vol. 85, Art. no. 101216, 2024, doi: 10.1016/j.cogsys.2024.101216. | Dim 1, 2; AI (vektor, RAG) |
| [3] | I. Carvalho, F. Sá, and J. Bernardino, "Performance evaluation of NoSQL document databases: Couchbase, CouchDB, and MongoDB," *Algorithms*, vol. 16, no. 2, Art. no. 78, 2023, doi: 10.3390/a16020078. | Dim 2, 8 (Couchbase, YCSB); pembanding literatur |
| [4] | D. Bodra and S. Khairnar, "Comparative performance analysis of modern NoSQL data technologies: Redis, Aerospike, and Dragonfly," *J. Res. Innov. Technol.*, vol. 4, no. 2, pp. 193–200, 2025, doi: 10.57017/jorit.v4.2(8).05. (arXiv:2510.08863) | Dim 8 (Redis, YCSB); pembanding literatur |
| [5] | W. Fan *et al.*, "A survey on RAG meeting LLMs: Towards retrieval-augmented large language models," in *Proc. 30th ACM SIGKDD Conf. Knowl. Discov. Data Mining (KDD '24)*, Barcelona, Spain, 2024, pp. 6491–6501, doi: 10.1145/3637528.3671470. | AI (vector search + RAG), studi kasus |
| [6] | J. Wang *et al.*, "Milvus: A purpose-built vector data management system," in *Proc. ACM SIGMOD Int. Conf. Manage. Data (SIGMOD '21)*, 2021, pp. 2614–2627, doi: 10.1145/3448016.3457550. | Dim 2, 3, 6 (sistem vektor khusus sebagai pembanding) |
| [7] | D. Borkar, R. Mayuram, G. Sangudi, and M. Carey, "Have your data and query it too: From key-value caching to big data management," in *Proc. ACM SIGMOD Int. Conf. Manage. Data (SIGMOD '16)*, San Francisco, CA, USA, 2016, doi: 10.1145/2882903.2904443. | Dim 1, 3, 5, 6 (arsitektur Couchbase: replikasi, konsistensi, memory-first) |
| [8] | Yu. A. Malkov and D. A. Yashunin, "Efficient and robust approximate nearest neighbor search using hierarchical navigable small world graphs," *IEEE Trans. Pattern Anal. Mach. Intell.*, vol. 42, no. 4, pp. 824–836, Apr. 2020, doi: 10.1109/TPAMI.2018.2889473. | Dim 3 (HNSW di Redis), dim 8 |
| [9] | H. Jégou, M. Douze, and C. Schmid, "Product quantization for nearest neighbor search," *IEEE Trans. Pattern Anal. Mach. Intell.*, vol. 33, no. 1, pp. 117–128, Jan. 2011, doi: 10.1109/TPAMI.2010.57. | Dim 3 (kuantisasi dan inverted file, latar Couchbase) |
| [10] | M. Aumüller, E. Bernhardsson, and A. Faithfull, "ANN-Benchmarks: A benchmarking tool for approximate nearest neighbor algorithms," in *Similarity Search and Applications (SISAP 2017)*, Lecture Notes in Computer Science, vol. 10609. Cham, Switzerland: Springer, 2017, doi: 10.1007/978-3-319-68474-1_3. | Dim 8 (metodologi recall dan latensi) |
| [11] | E. Brewer, "CAP twelve years later: How the 'rules' have changed," *Computer*, vol. 45, no. 2, pp. 23–29, Feb. 2012, doi: 10.1109/MC.2012.37. | Dim 5 (CAP, ACID vs BASE) |
| [12] | B. F. Cooper, A. Silberstein, E. Tam, R. Ramakrishnan, and R. Sears, "Benchmarking cloud serving systems with YCSB," in *Proc. 1st ACM Symp. Cloud Comput. (SoCC '10)*, Indianapolis, IN, USA, 2010, pp. 143–154, doi: 10.1145/1807128.1807152. | Dim 8 (metodologi benchmark NoSQL) |
| [13] | P. Lewis *et al.*, "Retrieval-augmented generation for knowledge-intensive NLP tasks," in *Adv. Neural Inf. Process. Syst. (NeurIPS)*, vol. 33, 2020. [Online]. Available: https://papers.nips.cc/paper/2020/hash/6b493230205f780e1bc26945df7481e5-Abstract.html | AI (dasar RAG). Tidak ada DOI. Halaman belum diverifikasi. |
| [14] | D. Edge *et al.*, "From local to global: A graph RAG approach to query-focused summarization," arXiv:2404.16130, 2024, doi: 10.48550/arXiv.2404.16130. | AI (GraphRAG, knowledge graph). **Preprint**, bukan artikel jurnal. |

Catatan atribut:
- [6]: urutan penulis belum dipastikan dari halaman ACM. Buka DOI-nya dan salin daftar penulis lengkap.
- [7], [10]: nomor halaman belum diverifikasi. Tambahkan dari halaman penerbit.
- [3] sampai [6] dan [8] terbit 2021 atau setelahnya. Hitung hanya ini untuk syarat "5 tahun terakhir".

## B. Dokumentasi resmi dan sumber vendor (sumber primer untuk fitur produk)

Tanggal akses semuanya 21 Des 2026. Format IEEE untuk sumber online.

| No | Referensi | Dipakai untuk |
|---|---|---|
| [15] | Redis, "Vector search concepts," Redis Documentation. [Online]. Available: https://redis.io/docs/latest/develop/ai/search-and-query/vectors/ (accessed Dec. 21, 2026). | Dim 2, 4, 6: Redis mendukung indeks FLAT, HNSW, dan SVS-VAMANA (ditambahkan di Redis 8.2) |
| [16] | Redis, "Redis persistence," Redis Documentation. [Online]. Available: https://redis.io/docs/latest/operate/oss_and_stack/management/persistence/ (accessed Dec. 21, 2026). | Dim 3, 5: RDB, AOF, kebijakan appendfsync |
| [17] | Redis, "Redis replication," Redis Documentation. [Online]. Available: https://redis.io/docs/latest/operate/oss_and_stack/management/replication/ (accessed Dec. 21, 2026). | Dim 5, 6: replikasi asinkron; WAIT tidak menjadikan Redis CP |
| [18] | Redis, "Redis cluster specification," Redis Documentation. [Online]. Available: https://redis.io/docs/operate/oss_and_stack/reference/cluster-spec/ (accessed Dec. 21, 2026). | Dim 6 |
| [19] | Redis, "Licenses," redis.io. [Online]. Available: https://redis.io/legal/licenses/ (accessed Dec. 21, 2026). | Dim 7: mulai Redis 8, tri-lisensi RSALv2, SSPLv1, AGPLv3 |
| [20] | Couchbase, "What's new in version 8.0," Couchbase Server Documentation. [Online]. Available: https://docs.couchbase.com/server/current/introduction/whats-new.md (accessed Dec. 21, 2026). | Dim 1, 2: Hyperscale dan Composite Vector Index diperkenalkan di Server 8.0 |
| [21] | Couchbase, "Indexes," Couchbase Server Documentation. [Online]. Available: https://docs.couchbase.com/server/current/learn/services-and-indexes/indexes/indexes.md (accessed Dec. 21, 2026). | Dim 3, 4 |
| [22] | Couchbase, "Durability," Couchbase Server 8.0 Documentation. [Online]. Available: https://docs.couchbase.com/server/8.0/learn/data/durability.html (accessed Dec. 21, 2026). | Dim 5: durable write, replika |
| [23] | Couchbase, "Couchbase Server editions," Couchbase Server 7.6 Documentation. [Online]. Available: https://docs.couchbase.com/server/7.6/introduction/editions.html (accessed Dec. 21, 2026). | Dim 7: Enterprise dan Community. Versi 7.6, cek halaman 8.0. |
| [24] | Couchbase, "CREATE VECTOR INDEX," Couchbase Documentation (Capella, Server 8.0). [Online]. Available: https://docs.couchbase.com/cloud/n1ql/n1ql-language-reference/createvectorindex.html (accessed Dec. 21, 2026). | Dim 4: sintaks; pelatihan codebook dari sampel data |
| [25] | Couchbase, "Choose the right vector index," Couchbase Capella Documentation. [Online]. Available: https://docs.couchbase.com/cloud/vector-index/use-vector-indexes.html (accessed Dec. 21, 2026). | Dim 2, 3: perbedaan Hyperscale, Composite, Search |
| [26] | Couchbase, "Couchbase 8.0: Unified data platform for hyperscale AI applications," Couchbase Blog. [Online]. Available: https://www.couchbase.com/blog/couchbase-8-hyperscale-ai (accessed Dec. 21, 2026). | Dim 3: blog vendor. Menyebut algoritma Hyperscale sebagai IVF + Vamana (hibrida) |
| [27] | Altoros, "2023 NoSQL DBaaS performance: Couchbase Capella vs. Redis Enterprise Cloud," commissioned by Couchbase, 2023. [Online]. Available: https://info.couchbase.com/rs/302-GJY-034/images/2023-NoSQL-DBaaS_Couchbase-Capella-and-Redis-Enterprise-Cloud.pdf (accessed Dec. 21, 2026). | Dim 8, diskusi: contoh benchmark **dibiayai vendor** (bias) |
| [28] | Redis Labs, "Redis Labs dominates independent NoSQL performance benchmark," press release, Jun. 2015. [Online]. Available: https://redis.io/press/redis-labs-dominates-independent-nosql-performance-benchmark.md (accessed Dec. 21, 2026). | Diskusi: klaim benchmark dari sisi Redis (2015, vendor) |

## C. Belum terverifikasi atau perlu tindak lanjut (jangan dipakai dulu)

1. **Paper IJST 2022** (Abu Kausar, Nasar, Soosaimanickam; Indian J. Sci. Technol., vol. 15, no. 31, pp. 1532–1540, doi 10.17485/IJST/v15i31.1352): metadata sudah cocok, tetapi **judulnya belum terbaca** dari halamannya. Buka DOI dan salin judulnya. Isinya relevan (Redis dibanding MongoDB dan Cassandra dengan YCSB).
2. **Paper IEEE 2021**, "Performance Benchmarking and Comparison of NoSQL Databases: Redis vs MongoDB vs Cassandra Using YCSB Tool" (konferensi 21–22 Sep 2021, IEEE Xplore dokumen 9585956): judul dan tanggal konferensi terbaca, tapi **penulis, nama konferensi, dan DOI belum**. Buka halaman IEEE-nya.
3. **Lisensi Couchbase Enterprise (penting untuk dimensi 7 dan bagian keterbatasan).** Ada dua sumber yang tidak sejalan: halaman edisi Couchbase menyatakan Enterprise gratis untuk pengembangan dan pengujian, tetapi sebuah thread forum yang mengutip syarat langganan menyebut lisensi gratis hanya untuk pengembangan dan evaluasi, sedangkan pengujian memerlukan Enterprise License. **Baca sendiri perjanjian lisensi yang kamu terima saat mengunduh image `couchbase/server:enterprise-8.0.0`**, lalu tulis di laporan bahwa eksperimen ini bersifat evaluasi akademik. Kalau ragu, tanyakan ke dosen.
4. **Apakah Community Edition 8.0 punya vector search (Hyperscale)?** Belum terverifikasi. Perlu halaman perbandingan edisi 8.0.
5. **Internal indeks Hyperscale.** Sumber [26] (blog vendor) menyebut IVF + Vamana hibrida, dengan kuantisasi PQ/SQ. Verifikasi di dokumentasi Server 8.0 sebelum menulis klaim di laporan. Ini juga mengubah kerangka keadilan eksperimen: Redis memakai HNSW, Couchbase memakai IVF + graf Vamana, jadi bukan sekadar IVF lawan HNSW. Ukuran indeks vektor kita (sekitar 2 KB per item) belum bisa dijelaskan dengan SQ8 saja.
6. Dokumen [24] dan [25] adalah dokumentasi **Capella** yang menyatakan berlaku untuk Server 8.0. Cari halaman padanannya di docs.couchbase.com/server.

## D. Celah yang masih ada

- Syarat paper JICSA: lebih dari 20 referensi dan minimal 80% artikel jurnal 5 tahun terakhir (2021–2026) dengan DOI/URL. Saat ini artikel jurnal 2021+ hanya [1], [2], [3], [4] ditambah dua konferensi ([5], [6]). **Masih kurang sekitar 15 artikel jurnal 2021–2026.**
- Topik yang belum tertutup: NoSQL untuk AI (feature store, agent memory), konsistensi dan transaksi (ACID di Couchbase, BASE di Redis), skalabilitas dan sharding, serta GraphRAG dengan penyimpanan di NoSQL.
- Referensi laporan (Bahasa Indonesia) boleh lebih santai terhadap syarat "jurnal 5 tahun", tapi tetap harus nyata dan bisa dilacak.