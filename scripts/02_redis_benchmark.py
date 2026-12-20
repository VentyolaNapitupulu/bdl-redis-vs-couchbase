"""Benchmark Redis 8: bulk insert, baca per key, filter, agregasi,
update, dan pencarian vektor top-k (HNSW) dengan recall.

Uji cepat : python scripts\\02_redis_benchmark.py --n 5000 --reps 1 --reads 500 --queries 100 --tag smoke
Penuh     : python scripts\\02_redis_benchmark.py
"""
import argparse
import time

import numpy as np
import redis
import redis.commands.search.reducers as reducers
from redis.commands.search.aggregation import AggregateRequest
from redis.commands.search.field import NumericField, TagField, VectorField
from redis.commands.search.index_definition import IndexDefinition, IndexType
from redis.commands.search.query import Query

import bench_common as bc

IDX = "idx:wiki"
PREFIX = "doc:"
CONTAINER = "bdl-redis"
EF_VALUES = [50, 100, 200]
HNSW = {"TYPE": "FLOAT32", "DIM": 384, "DISTANCE_METRIC": "COSINE",
        "M": 16, "EF_CONSTRUCTION": 200}


def connect():
    return redis.Redis(host="localhost", port=6379, decode_responses=False)


def reset(r):
    try:
        r.ft(IDX).dropindex(delete_documents=True)
    except redis.ResponseError:
        pass
    r.flushall()


def create_index(r):
    schema = (
        NumericField("text_length", sortable=True),
        TagField("length_bucket", sortable=True),
        VectorField("embedding", "HNSW", HNSW),
    )
    r.ft(IDX).create_index(
        schema,
        definition=IndexDefinition(prefix=[PREFIX], index_type=IndexType.HASH))


def info_get(info, key, default=None):
    for k in (key, key.encode()):
        if k in info:
            return info[k]
    return default


def wait_indexed(r, timeout=3600):
    t0 = time.time()
    while time.time() - t0 < timeout:
        info = r.ft(IDX).info()
        indexing = str(info_get(info, "indexing", "0"))
        pct = float(info_get(info, "percent_indexed", 1))
        if indexing == "0" and pct >= 1.0:
            return
        time.sleep(1)
    raise TimeoutError("indexing belum selesai")


def bulk_insert(r, docs, emb, batch=1000):
    t0 = time.perf_counter()
    for s in range(0, len(docs), batch):
        pipe = r.pipeline(transaction=False)
        for i in range(s, min(s + batch, len(docs))):
            d = docs[i]
            pipe.hset(f"{PREFIX}{i}", mapping={
                "id": d["id"], "title": d["title"], "text": d["text"],
                "text_length": d["text_length"],
                "length_bucket": d["length_bucket"],
                "embedding": emb[i].tobytes()})
        pipe.execute()
    t_insert = time.perf_counter() - t0
    wait_indexed(r)
    return t_insert, time.perf_counter() - t0


def memory_stats(r):
    mem, pers = r.info("memory"), r.info("persistence")
    ft = r.ft(IDX).info()
    return {
        "used_memory": mem.get("used_memory"),
        "used_memory_rss": mem.get("used_memory_rss"),
        "aof_current_size": pers.get("aof_current_size"),
        "ft_total_index_memory_mb": info_get(ft, "total_index_memory_sz_mb"),
        "ft_vector_index_mb": info_get(ft, "vector_index_sz_mb"),
        "docker_mem_usage": bc.docker_mem(CONTAINER),
        "data_dir_bytes": bc.docker_du(CONTAINER, "/data"),
    }


def test_read(r, n, count, rng):
    keys = rng.integers(0, n, count).tolist()
    lat, wall = bc.timed(lambda i: r.hgetall(f"{PREFIX}{i}"), keys)
    return bc.lat_stats(lat, wall), lat


def test_filter(r, count):
    items = [bc.THRESHOLDS[j % len(bc.THRESHOLDS)] for j in range(count)]

    def run(th):
        q = (Query(f"@text_length:[{th} +inf]")
             .return_fields("title", "text_length").paging(0, 100).dialect(2))
        r.ft(IDX).search(q)

    lat, wall = bc.timed(run, items)
    return bc.lat_stats(lat, wall), lat


def test_aggregate(r, count):
    def run(_):
        req = AggregateRequest("*").group_by(
            "@length_bucket",
            reducers.count().alias("n"),
            reducers.avg("@text_length").alias("avg_len"))
        r.ft(IDX).aggregate(req)

    lat, wall = bc.timed(run, range(count))
    return bc.lat_stats(lat, wall), lat


def test_knn(r, queries, gt, ef):
    def search(i):
        q = (Query(f"*=>[KNN {bc.K} @embedding $vec EF_RUNTIME {ef} AS score]")
             .sort_by("score").return_fields("score").dialect(2))
        res = r.ft(IDX).search(q, query_params={"vec": queries[i].tobytes()})
        return [int(d.id[len(PREFIX):]) for d in res.docs]

    found, lat = [], []
    t0 = time.perf_counter()
    for i in range(len(queries)):
        s = time.perf_counter()
        found.append(search(i))
        lat.append(time.perf_counter() - s)
    wall = time.perf_counter() - t0
    recalls = [bc.recall_at_k(found[i], gt[i]) for i in range(len(queries))]
    stats = bc.lat_stats(lat, wall)
    stats["recall_at_10"] = float(np.mean(recalls))
    return stats, lat


def test_update(r, n, count, rng, meta):
    idx = rng.integers(0, n, count).tolist()
    new_len = rng.integers(100, 5000, count).tolist()

    def run(pair):
        i, length = pair
        r.hset(f"{PREFIX}{i}", mapping={
            "text_length": length,
            "length_bucket": bc.bucket_of(length, meta)})

    lat, wall = bc.timed(run, list(zip(idx, new_len)))
    return bc.lat_stats(lat, wall), lat


def run_once(rep, args, docs, emb, queries, gt, meta):
    print(f"\n=== Run {rep}/{args.reps} (n={len(docs)}) ===")
    r = connect()
    reset(r)
    create_index(r)
    base = r.info("memory")["used_memory"]
    out = {"database": "redis", "run": rep, "n": len(docs),
           "redis_version": r.info("server").get("redis_version"),
           "hnsw": HNSW, "memory_before_load": base}

    print("bulk insert + indexing...")
    t_ins, t_idx = bulk_insert(r, docs, emb)
    out["bulk_insert_s"] = t_ins
    out["bulk_insert_plus_index_s"] = t_idx
    out["insert_docs_per_s"] = len(docs) / t_idx
    print(f"  insert {t_ins:.1f}s, sampai terindeks {t_idx:.1f}s")
    time.sleep(5)
    out["memory_after_load"] = memory_stats(r)

    rng = np.random.default_rng(1000 + rep)
    raw = {}
    out["read_by_key"], raw["read"] = test_read(r, len(docs), args.reads, rng)
    print("  read:", out["read_by_key"])
    out["filter"], raw["filter"] = test_filter(r, args.filter_runs)
    print("  filter:", out["filter"])
    out["aggregate"], raw["aggregate"] = test_aggregate(r, args.agg_runs)
    print("  aggregate:", out["aggregate"])
    out["knn"] = {}
    for ef in EF_VALUES:
        stats, lat = test_knn(r, queries[:args.queries], gt[:args.queries], ef)
        out["knn"][f"ef_{ef}"] = stats
        raw[f"knn_ef{ef}"] = lat
        print(f"  knn ef={ef}: recall={stats['recall_at_10']:.4f} "
              f"p95={stats['p95_ms']:.2f}ms")
    out["update"], raw["update"] = test_update(
        r, len(docs), args.updates, rng, meta)
    print("  update:", out["update"])

    name = f"redis_{args.tag}_run{rep}"
    bc.save_json(bc.RESULTS / f"{name}.json", out)
    np.savez(bc.RAW / f"{name}_latencies.npz",
             **{k: np.asarray(v) for k, v in raw.items()})
    print(f"  tersimpan: results/{name}.json")


def main():
    p = argparse.ArgumentParser()
    p.add_argument("--n", type=int, default=100_000)
    p.add_argument("--reps", type=int, default=3)
    p.add_argument("--reads", type=int, default=10_000)
    p.add_argument("--filter-runs", type=int, default=200)
    p.add_argument("--agg-runs", type=int, default=100)
    p.add_argument("--updates", type=int, default=5_000)
    p.add_argument("--queries", type=int, default=1_000)
    p.add_argument("--tag", default="full")
    args = p.parse_args()

    docs, emb, queries, meta = bc.load_data(args.n)
    print("menghitung/memuat ground truth...")
    gt = bc.ground_truth(emb, queries[:args.queries])
    for rep in range(1, args.reps + 1):
        run_once(rep, args, docs, emb, queries, gt, meta)


if __name__ == "__main__":
    main()