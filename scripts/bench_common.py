"""Fungsi bersama untuk skrip benchmark Redis dan Couchbase."""
import json
import subprocess
import time
from pathlib import Path

import numpy as np

ROOT = Path(__file__).resolve().parent.parent
DATA = ROOT / "data"
RESULTS = ROOT / "results"
RAW = RESULTS / "raw"
RAW.mkdir(parents=True, exist_ok=True)

K = 10                              # top-k pencarian vektor
THRESHOLDS = [295, 686, 1000, 2000]  # ambang query filter (text_length)


def load_data(n):
    """Muat n dokumen pertama dari korpus, embedding, query, dan metadata."""
    emb = np.load(DATA / "embeddings_100k.npy")[:n]
    queries = np.load(DATA / "queries_1000.npy")
    docs = []
    with open(DATA / "docs_100k.jsonl", encoding="utf-8") as f:
        for i, line in enumerate(f):
            if i >= n:
                break
            docs.append(json.loads(line))
    meta = json.loads((DATA / "dataset_meta.json").read_text())
    return docs, emb, queries, meta


def ground_truth(emb, queries):
    """Tetangga terdekat eksak (brute force). Vektor ternormalisasi, jadi
    cosine = dot product. Hasil disimpan agar tidak dihitung ulang."""
    path = DATA / f"gt_n{len(emb)}_q{len(queries)}.npy"
    if path.exists():
        return np.load(path)
    gt = np.empty((len(queries), K), dtype=np.int32)
    for s in range(0, len(queries), 100):
        sims = queries[s:s + 100] @ emb.T
        top = np.argpartition(-sims, K, axis=1)[:, :K]
        order = np.argsort(-np.take_along_axis(sims, top, axis=1), axis=1)
        gt[s:s + 100] = np.take_along_axis(top, order, axis=1)
    np.save(path, gt)
    return gt


def recall_at_k(returned_ids, truth_row):
    return len(set(returned_ids) & set(int(x) for x in truth_row)) / K


def bucket_of(length, meta):
    if length < meta["length_q1"]:
        return "short"
    return "medium" if length < meta["length_q2"] else "long"


def timed(fn, items):
    """Jalankan fn(item) berurutan; kembalikan (latensi_detik, waktu_total)."""
    lat = []
    t0 = time.perf_counter()
    for it in items:
        s = time.perf_counter()
        fn(it)
        lat.append(time.perf_counter() - s)
    return lat, time.perf_counter() - t0


def lat_stats(lat, wall):
    a = np.asarray(lat) * 1000.0
    return {
        "count": int(len(a)),
        "mean_ms": float(a.mean()),
        "p50_ms": float(np.percentile(a, 50)),
        "p95_ms": float(np.percentile(a, 95)),
        "p99_ms": float(np.percentile(a, 99)),
        "throughput_ops": float(len(a) / wall),
    }


def docker_mem(container):
    try:
        out = subprocess.run(
            ["docker", "stats", "--no-stream", "--format", "{{.MemUsage}}",
             container], capture_output=True, text=True, timeout=60)
        return out.stdout.strip()
    except Exception as e:  # noqa: BLE001
        return f"error: {e}"


def docker_du(container, path):
    """Ukuran folder data (byte) di dalam container."""
    try:
        out = subprocess.run(
            ["docker", "exec", container, "du", "-sb", path],
            capture_output=True, text=True, timeout=120)
        return int(out.stdout.split()[0])
    except Exception:  # noqa: BLE001
        return None


def save_json(path, obj):
    Path(path).write_text(json.dumps(obj, indent=2, default=str),
                          encoding="utf-8")