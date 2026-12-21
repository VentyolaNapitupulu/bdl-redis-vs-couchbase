"""Benchmark Couchbase Server 8.0 (Hyperscale Vector Index) dengan protokol
yang sama seperti 02_redis_benchmark.py. Hasil: results/couchbase_<tag>_run<N>.json

Kredensial dibaca dari environment variable (jangan ditulis di file):
    $env:COUCHBASE_USER = "..."
    $env:COUCHBASE_PASSWORD = "..."
"""
import argparse
import base64
import json
import os
import subprocess
import sys
import time
import urllib.request
from datetime import timedelta

import numpy as np

import bench_common as bc

from couchbase.auth import PasswordAuthenticator
from couchbase.cluster import Cluster
from couchbase.options import ClusterOptions, ClusterTimeoutOptions, QueryOptions
import couchbase.subdocument as SD

HOST = "localhost"
BUCKET = "wiki"
CONTAINER = "bdl-couchbase"
PREFIX = "doc:"
BATCH = 1000
DATA_PATH = "/opt/couchbase/var/lib/couchbase/data"
USER = os.environ.get("COUCHBASE_USER")
PASSWORD = os.environ.get("COUCHBASE_PASSWORD")

# Konfigurasi indeks vektor (Hyperscale, kuantisasi SQ8). Dicatat di JSON hasil.
VECTOR_INDEX = {"type": "Hyperscale (GSI)", "dimension": 384,
                "similarity": "COSINE", "description": "IVF,SQ8"}
DEFAULT_NPROBES = [1, 5, 20]


# ---------- koneksi dan REST ----------
def connect():
    if not USER or not PASSWORD:
        sys.exit("Isi dulu $env:COUCHBASE_USER dan $env:COUCHBASE_PASSWORD "
                 "di terminal ini.")
    timeouts = ClusterTimeoutOptions(
        kv_timeout=timedelta(seconds=60),
        query_timeout=timedelta(seconds=300),
        connect_timeout=timedelta(seconds=30))
    cluster = Cluster(
        f"couchbase://{HOST}",
        ClusterOptions(PasswordAuthenticator(USER, PASSWORD),
                       timeout_options=timeouts))
    cluster.wait_until_ready(timedelta(seconds=60))
    return cluster


def rest(path, method="GET", data=None):
    req = urllib.request.Request(f"http://{HOST}:8091{path}",
                                 method=method, data=data)
    token = base64.b64encode(f"{USER}:{PASSWORD}".encode()).decode()
    req.add_header("Authorization", "Basic " + token)
    with urllib.request.urlopen(req, timeout=300) as resp:
        body = resp.read()
    if body[:1] in (b"{", b"["):
        return json.loads(body)
    return body.decode(errors="replace")


def run(cluster, stmt, params=None, prepared=False):
    opts = QueryOptions(named_parameters=params or {}, adhoc=not prepared)
    return list(cluster.query(stmt, opts).rows())


def item_count():
    return rest(f"/pools/default/buckets/{BUCKET}")["basicStats"]["itemCount"]


# ---------- persiapan: reset, indeks ----------
def reset(cluster):
    for name in ("idx_vec", "idx_len", "idx_bucket"):
        try:
            run(cluster, f"DROP INDEX {name} ON {BUCKET}")
        except Exception:  # noqa: BLE001  (indeks belum ada)
            pass
    rest(f"/pools/default/buckets/{BUCKET}/controller/doFlush", "POST", b"")
    t0 = time.time()
    while item_count() != 0:
        if time.time() - t0 > 300:
            raise TimeoutError("Flush bucket tidak selesai (Flush aktif?)")
        time.sleep(2)
    time.sleep(3)


def wait_online(cluster, names, timeout=3600):
    t0 = time.time()
    while time.time() - t0 < timeout:
        rows = run(cluster, "SELECT name, state FROM system:indexes "
                            f'WHERE keyspace_id = "{BUCKET}"')
        state = {r["name"]: r["state"] for r in rows}
        if all(state.get(n) == "online" for n in names):
            return
        time.sleep(2)
    raise TimeoutError(f"Indeks belum online: {names}")


def build_indexes(cluster):
    """Buat semua indeks setelah data dimuat (indeks vektor perlu data untuk
    melatih centroid), lalu tunggu sampai online. Kembalikan durasi (detik)."""
    t0 = time.perf_counter()
    run(cluster, f"CREATE INDEX idx_len ON {BUCKET}(text_length) "
                 'WITH {"defer_build": true}')
    run(cluster, f"CREATE INDEX idx_bucket ON {BUCKET}"
                 "(length_bucket, text_length) "
                 'WITH {"defer_build": true}')
    created = False
    last_err = None
    for sim in ("cosine", "COSINE"):
        stmt = (f"CREATE VECTOR INDEX idx_vec ON {BUCKET}(embedding VECTOR) "
                f'USING GSI WITH {{"dimension": {VECTOR_INDEX["dimension"]}, '
                f'"similarity": "{sim}", '
                f'"description": "{VECTOR_INDEX["description"]}", '
                '"defer_build": true}')
        try:
            run(cluster, stmt)
            created = True
            break
        except Exception as e:  # noqa: BLE001
            last_err = e
    if not created:
        raise RuntimeError(f"CREATE VECTOR INDEX gagal: {last_err}")
    run(cluster, f"BUILD INDEX ON {BUCKET}(idx_len, idx_bucket, idx_vec)")
    wait_online(cluster, ["idx_len", "idx_bucket", "idx_vec"])
    return time.perf_counter() - t0


# ---------- muat data ----------
def bulk_insert(coll, docs, emb):
    t0 = time.perf_counter()
    for s in range(0, len(docs), BATCH):
        vecs = emb[s:s + BATCH].tolist()
        batch = {}
        for j, d in enumerate(docs[s:s + BATCH]):
            batch[f"{PREFIX}{s + j}"] = {
                "id": d["id"], "title": d["title"], "text": d["text"],
                "text_length": d["text_length"],
                "length_bucket": d["length_bucket"],
                "embedding": vecs[j]}
        res = coll.upsert_multi(batch)
        if not res.all_ok:
            first = next(iter(res.exceptions.values()))
            raise RuntimeError(f"upsert_multi gagal: {first}")
    return time.perf_counter() - t0


# ---------- statistik memori dan penyimpanan ----------
def index_stats():
    """Statistik indexer (best effort; kosong kalau tidak terbaca)."""
    try:
        out = subprocess.run(
            ["docker", "exec", "-e", f"CBAUTH={USER}:{PASSWORD}", CONTAINER,
             "sh", "-c",
             'curl -s -u "$CBAUTH" http://localhost:9102/api/v1/stats'],
            capture_output=True, text=True, timeout=60)
        stats = json.loads(out.stdout)
    except Exception as e:  # noqa: BLE001
        return f"error: {e}"
    wanted = ("memory_used", "data_size", "disk_size", "items_count",
              "raw_data_size", "avg_item_size")
    keep = {}
    ind = stats.get("indexer", {})
    for k in ("memory_quota", "memory_total_storage", "memory_used"):
        if k in ind:
            keep[f"indexer_{k}"] = ind[k]
    for key, val in stats.items():
        parts = key.split(":")
        if (len(parts) in (2, 4) and parts[0] == BUCKET
                and not parts[1].startswith("_system")
                and parts[-1].startswith("idx_")
                and isinstance(val, dict)):
            for s in wanted:
                if s in val:
                    keep[f"{parts[-1]}_{s}"] = val[s]
    return keep


def memory_stats():
    info = rest(f"/pools/default/buckets/{BUCKET}")
    b = info["basicStats"]
    uuid = info.get("uuid")
    return {
        "docker_mem_usage": bc.docker_mem(CONTAINER),
        "bucket_mem_used": b.get("memUsed"),
        "bucket_data_used": b.get("dataUsed"),
        "bucket_disk_used": b.get("diskUsed"),
        "bucket_item_count": b.get("itemCount"),
        "data_dir_bytes": bc.docker_du(CONTAINER, DATA_PATH),
        "kv_dir_bytes": bc.docker_du(CONTAINER, f"{DATA_PATH}/{uuid}"),
        "index_dir_bytes": bc.docker_du(CONTAINER, f"{DATA_PATH}/@2i"),
        "index_stats": index_stats(),
    }


# ---------- operasi uji ----------
def test_read(coll, n, count, rng):
    keys = rng.integers(0, n, count).tolist()
    lat, wall = bc.timed(
        lambda i: coll.get(f"{PREFIX}{i}").content_as[dict], keys)
    return bc.lat_stats(lat, wall), lat


def test_filter(cluster, count, prepared):
    items = [bc.THRESHOLDS[j % len(bc.THRESHOLDS)] for j in range(count)]
    stmt = (f"SELECT title, text_length FROM {BUCKET} "
            "WHERE text_length >= $th LIMIT 100")
    lat, wall = bc.timed(
        lambda th: run(cluster, stmt, {"th": th}, prepared), items)
    return bc.lat_stats(lat, wall), lat


def test_aggregate(cluster, count, prepared):
    stmt = ("SELECT length_bucket, COUNT(*) AS n, AVG(text_length) AS avg_len "
            f"FROM {BUCKET} WHERE length_bucket IS NOT MISSING "
            "GROUP BY length_bucket")
    lat, wall = bc.timed(lambda _: run(cluster, stmt, None, prepared),
                         range(count))
    return bc.lat_stats(lat, wall), lat


def test_knn(cluster, queries, gt, nprobes, prepared):
    stmt = (f"SELECT META().id AS id FROM {BUCKET} "
            "ORDER BY APPROX_VECTOR_DISTANCE(embedding, $qv, "
            f'"COSINE", {nprobes}) LIMIT {bc.K}')
    found, lat = [], []
    t0 = time.perf_counter()
    for i in range(len(queries)):
        s = time.perf_counter()
        rows = run(cluster, stmt, {"qv": queries[i].tolist()}, prepared)
        lat.append(time.perf_counter() - s)
        found.append([int(r["id"][len(PREFIX):]) for r in rows])
    wall = time.perf_counter() - t0
    recalls = [bc.recall_at_k(found[i], gt[i]) for i in range(len(queries))]
    stats = bc.lat_stats(lat, wall)
    stats["recall_at_10"] = float(np.mean(recalls))
    return stats, lat


def test_update(coll, n, count, rng, meta):
    idx = rng.integers(0, n, count).tolist()
    new_len = rng.integers(100, 5000, count).tolist()

    def do(pair):
        i, length = pair
        coll.mutate_in(f"{PREFIX}{i}", [
            SD.upsert("text_length", length),
            SD.upsert("length_bucket", bc.bucket_of(length, meta))])

    lat, wall = bc.timed(do, list(zip(idx, new_len)))
    return bc.lat_stats(lat, wall), lat


# ---------- satu pengulangan penuh ----------
def run_once(rep, args, cluster, coll, docs, emb, queries, gt, meta, nprobes):
    print(f"\n=== Run {rep}/{args.reps} (n={len(docs)}) ===")
    reset(cluster)
    out = {"database": "couchbase", "run": rep, "n": len(docs),
           "couchbase_version": rest("/pools").get("implementationVersion"),
           "vector_index": VECTOR_INDEX,
           "memory_before_load": {
               "docker_mem_usage": bc.docker_mem(CONTAINER)}}

    print("bulk insert...")
    t_ins = bulk_insert(coll, docs, emb)
    print(f"  insert {t_ins:.1f}s; membangun indeks (skalar + vektor)...")
    t_index = build_indexes(cluster)
    out["bulk_insert_s"] = t_ins
    out["index_build_s"] = t_index
    out["bulk_insert_plus_index_s"] = t_ins + t_index
    out["insert_docs_per_s"] = len(docs) / (t_ins + t_index)
    print(f"  insert {t_ins:.1f}s, indeks {t_index:.1f}s, "
          f"total {t_ins + t_index:.1f}s")
    time.sleep(5)
    out["memory_after_load"] = memory_stats()

    rng = np.random.default_rng(1000 + rep)
    raw = {}
    out["read_by_key"], raw["read"] = test_read(
        coll, len(docs), args.reads, rng)
    print("  read:", out["read_by_key"])
    out["filter"], raw["filter"] = test_filter(
        cluster, args.filter_runs, args.prepared)
    print("  filter:", out["filter"])
    out["aggregate"], raw["aggregate"] = test_aggregate(
        cluster, args.agg_runs, args.prepared)
    print("  aggregate:", out["aggregate"])
    out["knn"] = {}
    for npb in nprobes:
        stats, lat = test_knn(cluster, queries[:args.queries],
                              gt[:args.queries], npb, args.prepared)
        out["knn"][f"nprobes_{npb}"] = stats
        raw[f"knn_nprobes{npb}"] = lat
        print(f"  knn nprobes={npb}: recall={stats['recall_at_10']:.4f} "
              f"p95={stats['p95_ms']:.2f}ms")
    out["update"], raw["update"] = test_update(
        coll, len(docs), args.updates, rng, meta)
    print("  update:", out["update"])

    name = f"couchbase_{args.tag}_run{rep}"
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
    p.add_argument("--nprobes", default=",".join(map(str, DEFAULT_NPROBES)),
                   help="daftar nprobes dipisah koma, mis. 1,5,20")
    p.add_argument("--prepared", action="store_true",
                   help="pakai prepared statement (default: ad hoc)")
    args = p.parse_args()
    nprobes = [int(x) for x in args.nprobes.split(",")]

    cluster = connect()
    coll = cluster.bucket(BUCKET).default_collection()
    docs, emb, queries, meta = bc.load_data(args.n)
    print("menghitung/memuat ground truth...")
    gt = bc.ground_truth(emb, queries[:args.queries])
    for rep in range(1, args.reps + 1):
        run_once(rep, args, cluster, coll, docs, emb, queries, gt, meta,
                 nprobes)


if __name__ == "__main__":
    main()