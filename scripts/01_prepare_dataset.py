import gzip
import json
import time
import urllib.request
from pathlib import Path

import numpy as np

URL = ("https://huggingface.co/datasets/Supabase/"
       "wikipedia-en-embeddings/resolve/main/wiki_minilm.ndjson.gz")
TOTAL = 224_482   # jumlah baris menurut README dataset
N = 100_000       # ukuran korpus
Q = 1_000         # jumlah query uji (tidak ada di korpus)
DIM = 384
SEED = 42
EMB_KEY = "all-MiniLM-L6-v2"
DATA = Path(__file__).resolve().parent.parent / "data"
DATA.mkdir(exist_ok=True)
LOCAL = DATA / "wiki_minilm.ndjson.gz"

rng = np.random.default_rng(SEED)
perm = rng.permutation(TOTAL)
corpus_pos = {int(j): k for k, j in enumerate(sorted(perm[:N]))}
query_pos = {int(j): k for k, j in enumerate(sorted(perm[N:N + Q]))}


def parse_body(body):
    """Pisahkan 'Title: X Content: Y' menjadi (judul, isi)."""
    if body.startswith("Title: ") and " Content: " in body:
        title, text = body[len("Title: "):].split(" Content: ", 1)
        return title.strip(), text.strip()
    return "", body.strip()


def fetch():
    ids, titles, texts = [None] * N, [None] * N, [None] * N
    q_ids, q_titles = [None] * Q, [None] * Q
    emb = np.empty((N, DIM), dtype=np.float32)
    qemb = np.empty((Q, DIM), dtype=np.float32)
    count = 0
    with open(LOCAL, "rb") as raw:
        with gzip.GzipFile(fileobj=raw) as f:
            for i, line in enumerate(f):
                count = i + 1
                if i in corpus_pos:
                    row = json.loads(line)
                    k = corpus_pos[i]
                    assert len(row[EMB_KEY]) == DIM
                    emb[k] = row[EMB_KEY]
                    titles[k], texts[k] = parse_body(row["body"])
                    ids[k] = str(row["id"])
                elif i in query_pos:
                    row = json.loads(line)
                    k = query_pos[i]
                    assert len(row[EMB_KEY]) == DIM
                    qemb[k] = row[EMB_KEY]
                    q_ids[k] = str(row["id"])
                    q_titles[k] = parse_body(row["body"])[0]
                if count % 25_000 == 0:
                    print(f"  {count:,} baris dibaca")
    if count != TOTAL:
        raise RuntimeError(f"jumlah baris {count} != {TOTAL}; "
                           "seleksi tidak valid, cek dataset")
    return ids, titles, texts, emb, q_ids, q_titles, qemb


for attempt in range(1, 4):
    try:
        print(f"Percobaan {attempt}: membaca seluruh file (655 MB)...")
        ids, titles, texts, emb, q_ids, q_titles, qemb = fetch()
        break
    except Exception as e:
        print(f"Gagal: {e!r}")
        if attempt == 3:
            raise
        time.sleep(5)

lengths = np.array([len(t) for t in texts])
q1, q2 = np.percentile(lengths, [33.3, 66.6])


def bucket(n):
    return "short" if n < q1 else ("medium" if n < q2 else "long")


with open(DATA / "docs_100k.jsonl", "w", encoding="utf-8") as out:
    for i in range(N):
        out.write(json.dumps({
            "id": ids[i],
            "title": titles[i],
            "text": texts[i],
            "text_length": int(lengths[i]),
            "length_bucket": bucket(int(lengths[i])),
        }, ensure_ascii=False) + "\n")

with open(DATA / "queries_1000.jsonl", "w", encoding="utf-8") as out:
    for i in range(Q):
        out.write(json.dumps({"id": q_ids[i], "title": q_titles[i]},
                             ensure_ascii=False) + "\n")

np.save(DATA / "embeddings_100k.npy", emb)
np.save(DATA / "queries_1000.npy", qemb)

norms = np.linalg.norm(emb, axis=1)
meta = {
    "source": URL, "total_rows": TOTAL, "corpus_rows": N,
    "query_rows": Q, "dim": DIM, "seed": SEED,
    "sampling": "random permutation (numpy default_rng), corpus and queries disjoint",
    "length_q1": float(q1), "length_q2": float(q2),
    "mean_norm": float(norms.mean()),
    "min_norm": float(norms.min()), "max_norm": float(norms.max()),
}
(DATA / "dataset_meta.json").write_text(json.dumps(meta, indent=2))

print("Selesai.")
print(f"Korpus: {N:,}  Query: {Q:,}  Dimensi: {DIM}")
print(f"Panjang teks: median {np.median(lengths):.0f}, "
      f"rata-rata {lengths.mean():.0f}, p95 {np.percentile(lengths, 95):.0f}")
print(f"Batas bucket: short < {q1:.0f} <= medium < {q2:.0f} <= long")
print(f"Norma vektor: rata-rata {norms.mean():.4f} "
      f"(min {norms.min():.4f}, maks {norms.max():.4f})")