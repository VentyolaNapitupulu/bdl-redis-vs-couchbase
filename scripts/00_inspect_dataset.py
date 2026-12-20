import gzip
import json
import urllib.request

URL = ("https://huggingface.co/datasets/Supabase/"
       "wikipedia-en-embeddings/resolve/main/wiki_minilm.ndjson.gz")

with urllib.request.urlopen(URL, timeout=60) as resp:
    with gzip.GzipFile(fileobj=resp) as f:
        for n in range(3):
            row = json.loads(f.readline())
            print(f"--- baris {n + 1} ---")
            for key, value in row.items():
                if isinstance(value, list):
                    print(f"{key}: list, panjang {len(value)}")
                else:
                    print(f"{key}: {str(value)[:80]!r}")