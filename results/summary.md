| Metrik | redis (mean ± std) | couchbase (mean ± std) |
|---|---|---|
| aggregate.count | 100 ± 0 | 100 ± 0 |
| aggregate.mean_ms | 18.06 ± 4.09 | 64.62 ± 5.57 |
| aggregate.p50_ms | 16.93 ± 2.94 | 61.13 ± 7.69 |
| aggregate.p95_ms | 26.49 ± 11.1 | 85.56 ± 12.4 |
| aggregate.p99_ms | 34.06 ± 20.8 | 99.88 ± 14.3 |
| aggregate.throughput_ops | 57.09 ± 11.5 | 15.55 ± 1.33 |
| bulk_insert_plus_index_s | 151.7 ± 4.85 | 185.2 ± 11.8 |
| bulk_insert_s | 151.7 ± 4.84 | 92.74 ± 5.42 |
| filter.count | 200 ± 0 | 200 ± 0 |
| filter.mean_ms | 12.91 ± 3.31 | 13.37 ± 0.336 |
| filter.p50_ms | 11.73 ± 2.51 | 12.77 ± 0.362 |
| filter.p95_ms | 20.94 ± 7.42 | 16.84 ± 0.737 |
| filter.p99_ms | 28 ± 14.2 | 19.67 ± 1.65 |
| filter.throughput_ops | 80.56 ± 18.1 | 74.84 ± 1.88 |
| hnsw.DIM | 384 ± 0 | - |
| hnsw.EF_CONSTRUCTION | 200 ± 0 | - |
| hnsw.M | 16 ± 0 | - |
| index_build_s | - | 92.45 ± 6.6 |
| insert_docs_per_s | 659.5 ± 21.4 | 541.5 ± 35.3 |
| knn.ef_100.count | 1,000 ± 0 | - |
| knn.ef_100.mean_ms | 3.179 ± 0.377 | - |
| knn.ef_100.p50_ms | 3.049 ± 0.299 | - |
| knn.ef_100.p95_ms | 4.135 ± 0.731 | - |
| knn.ef_100.p99_ms | 5.504 ± 1.43 | - |
| knn.ef_100.recall_at_10 | 0.9805 ± 0 | - |
| knn.ef_100.throughput_ops | 317.6 ± 39.5 | - |
| knn.ef_200.count | 1,000 ± 0 | - |
| knn.ef_200.mean_ms | 3.915 ± 0.451 | - |
| knn.ef_200.p50_ms | 3.787 ± 0.409 | - |
| knn.ef_200.p95_ms | 5.16 ± 0.882 | - |
| knn.ef_200.p99_ms | 6.521 ± 0.765 | - |
| knn.ef_200.recall_at_10 | 0.9936 ± 0 | - |
| knn.ef_200.throughput_ops | 257.8 ± 31.4 | - |
| knn.ef_50.count | 1,000 ± 0 | - |
| knn.ef_50.mean_ms | 2.851 ± 0.397 | - |
| knn.ef_50.p50_ms | 2.78 ± 0.385 | - |
| knn.ef_50.p95_ms | 3.695 ± 0.633 | - |
| knn.ef_50.p99_ms | 4.636 ± 0.909 | - |
| knn.ef_50.recall_at_10 | 0.9582 ± 0 | - |
| knn.ef_50.throughput_ops | 355.5 ± 52.8 | - |
| knn.nprobes_1.count | - | 1,000 ± 0 |
| knn.nprobes_1.mean_ms | - | 8.601 ± 2.84 |
| knn.nprobes_1.p50_ms | - | 7.542 ± 1.62 |
| knn.nprobes_1.p95_ms | - | 16.2 ± 12 |
| knn.nprobes_1.p99_ms | - | 19.33 ± 14.4 |
| knn.nprobes_1.recall_at_10 | - | 0.614 ± 0.00889 |
| knn.nprobes_1.throughput_ops | - | 123.7 ± 34.6 |
| knn.nprobes_20.count | - | 1,000 ± 0 |
| knn.nprobes_20.mean_ms | - | 18.29 ± 0.39 |
| knn.nprobes_20.p50_ms | - | 17.91 ± 0.521 |
| knn.nprobes_20.p95_ms | - | 22.88 ± 0.447 |
| knn.nprobes_20.p99_ms | - | 26.66 ± 0.217 |
| knn.nprobes_20.recall_at_10 | - | 0.9606 ± 0.00119 |
| knn.nprobes_20.throughput_ops | - | 54.68 ± 1.17 |
| knn.nprobes_5.count | - | 1,000 ± 0 |
| knn.nprobes_5.mean_ms | - | 10.47 ± 1.66 |
| knn.nprobes_5.p50_ms | - | 9.784 ± 1.22 |
| knn.nprobes_5.p95_ms | - | 14.54 ± 2.97 |
| knn.nprobes_5.p99_ms | - | 23.53 ± 13.1 |
| knn.nprobes_5.recall_at_10 | - | 0.878 ± 0.00344 |
| knn.nprobes_5.throughput_ops | - | 97.06 ± 15.7 |
| knn.nprobes_50.count | - | 1,000 ± 0 |
| knn.nprobes_50.mean_ms | - | 37.69 ± 2.39 |
| knn.nprobes_50.p50_ms | - | 35.08 ± 1.9 |
| knn.nprobes_50.p95_ms | - | 53.12 ± 5.06 |
| knn.nprobes_50.p99_ms | - | 76.3 ± 11.3 |
| knn.nprobes_50.recall_at_10 | - | 0.977 ± 0.000462 |
| knn.nprobes_50.throughput_ops | - | 26.6 ± 1.68 |
| memory_after_load.aof_current_size | 241,755,001 ± 1,446,823 | - |
| memory_after_load.bucket_data_used | - | 803,203,733 ± 1,042,773 |
| memory_after_load.bucket_disk_used | - | 803,203,753 ± 1,042,783 |
| memory_after_load.bucket_item_count | - | 100,000 ± 0 |
| memory_after_load.bucket_mem_used | - | 805,151,827 ± 117,823 |
| memory_after_load.data_dir_bytes | 434,610,392 ± 2,012,337 | 1,820,528,692 ± 635,260,401 |
| memory_after_load.ft_total_index_memory_mb | 199.6 ± 0 | - |
| memory_after_load.ft_vector_index_mb | 181.7 ± 0 | - |
| memory_after_load.index_dir_bytes | - | 1,017,330,661 ± 636,029,102 |
| memory_after_load.index_stats.idx_bucket_avg_item_size | - | 59 ± 0 |
| memory_after_load.index_stats.idx_bucket_data_size | - | 8,864,372 ± 23,279 |
| memory_after_load.index_stats.idx_bucket_disk_size | - | 3,046,059 ± 34,106 |
| memory_after_load.index_stats.idx_bucket_items_count | - | 100,000 ± 0 |
| memory_after_load.index_stats.idx_bucket_memory_used | - | 11,691,005 ± 53,592 |
| memory_after_load.index_stats.idx_len_avg_item_size | - | 43 ± 0 |
| memory_after_load.index_stats.idx_len_data_size | - | 7,268,890 ± 21,876 |
| memory_after_load.index_stats.idx_len_disk_size | - | 2,663,765 ± 53,458 |
| memory_after_load.index_stats.idx_len_items_count | - | 100,000 ± 0 |
| memory_after_load.index_stats.idx_len_memory_used | - | 10,122,185 ± 32,248 |
| memory_after_load.index_stats.idx_vec_avg_item_size | - | 2,026 ± 0 |
| memory_after_load.index_stats.idx_vec_data_size | - | 280,129,376 ± 16,533,440 |
| memory_after_load.index_stats.idx_vec_disk_size | - | 267,335,311 ± 16,891,761 |
| memory_after_load.index_stats.idx_vec_items_count | - | 100,000 ± 0 |
| memory_after_load.index_stats.idx_vec_memory_used | - | 80,450,985 ± 17,890,459 |
| memory_after_load.index_stats.indexer_memory_quota | - | 536,870,912 ± 0 |
| memory_after_load.index_stats.indexer_memory_total_storage | - | 160,764,990 ± 18,822,228 |
| memory_after_load.index_stats.indexer_memory_used | - | 357,491,704 ± 45,556,283 |
| memory_after_load.kv_dir_bytes | - | 803,197,999 ± 1,052,381 |
| memory_after_load.used_memory | 570,978,595 ± 16,767 | - |
| memory_after_load.used_memory_rss | 571,034,283 ± 89,863 | - |
| memory_before_load | 1,544,101 ± 65,713 | - |
| read_by_key.count | 10,000 ± 0 | 10,000 ± 0 |
| read_by_key.mean_ms | 1.273 ± 0.0944 | 1.844 ± 0.0817 |
| read_by_key.p50_ms | 1.202 ± 0.108 | 1.771 ± 0.0778 |
| read_by_key.p95_ms | 1.869 ± 0.133 | 2.419 ± 0.1 |
| read_by_key.p99_ms | 2.575 ± 0.206 | 3.166 ± 0.321 |
| read_by_key.throughput_ops | 788 ± 60.8 | 542.8 ± 24.7 |
| update.count | 5,000 ± 0 | 5,000 ± 0 |
| update.mean_ms | 4.005 ± 0.35 | 2.58 ± 0.155 |
| update.p50_ms | 3.767 ± 0.185 | 2.31 ± 0.122 |
| update.p95_ms | 5.791 ± 1.25 | 3.803 ± 0.329 |
| update.p99_ms | 7.425 ± 2.06 | 7.507 ± 1.5 |
| update.throughput_ops | 250.9 ± 20.9 | 388.3 ± 22.7 |
| vector_index.dimension | - | 384 ± 0 |

## Ringkasan Memori & Ukuran Disk (MB)

| Metrik | redis (mean ± std MB) | couchbase (mean ± std MB) |
|---|---|---|
| Memori sebelum muat data (bytes -> MB) | 1.473 ± 0.0627 | - |
| Redis used_memory (MB) | 544.5 ± 0.016 | - |
| Redis used_memory_rss (MB) | 544.6 ± 0.0857 | - |
| Redis AOF size (MB) | 230.6 ± 1.38 | - |
| Redis total index memory (MB) | 199.6 ± 0 | - |
| Redis vector index memory (MB) | 181.7 ± 0 | - |
| Couchbase bucket_mem_used (MB) | - | 767.9 ± 0.112 |
| Couchbase bucket_data_used (MB) | - | 766 ± 0.994 |
| Couchbase bucket_disk_used (MB) | - | 766 ± 0.994 |
| Couchbase indexer_memory_used (MB) | - | 340.9 ± 43.4 |
| Couchbase idx_vec_memory_used (MB) | - | 76.72 ± 17.1 |
| Couchbase idx_vec_disk_size (MB) | - | 255 ± 16.1 |
| Couchbase kv_dir_bytes di disk (MB) | - | 766 ± 1 |
| Couchbase index_dir_bytes di disk (MB) | - | 970.2 ± 607 |
| Total ukuran direktori data di disk (MB) | 414.5 ± 1.92 | 1,736 ± 606 |
