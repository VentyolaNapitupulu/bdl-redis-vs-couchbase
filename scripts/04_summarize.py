"""Ringkas hasil benchmark: rata-rata dan simpangan baku (sampel, ddof=1) dari
semua pengulangan, untuk Redis dan Couchbase.

Masukan : results/{redis,couchbase}_full_run*.json
Keluaran: results/summary.csv, results/summary.md, results/figures/*.png
Jalankan dari folder utama proyek:  python scripts\\04_summarize.py
"""
from collections.abc import Callable
import glob
import json
import math
import re
import sys
from pathlib import Path
from typing import Any

import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt  # noqa: E402
import numpy as np  # noqa: E402
import pandas as pd  # noqa: E402

ROOT = Path(__file__).resolve().parent.parent
RES = ROOT / "results"
FIG = RES / "figures"
FIG.mkdir(parents=True, exist_ok=True)

DBS = ["redis", "couchbase"]
COLORS = {"redis": "#257de0", "couchbase": "#f47230"}
INK, GRID = "#191919", "#e7e7e7"
MB = 1024 ** 2
STD_EPS = 1e-12


def flatten(d: dict[str, Any], prefix: str = "") -> dict[str, float]:
    """Ratakan JSON bersarang menjadi {'knn.ef_50.p95_ms': angka, ...}."""
    out: dict[str, float] = {}
    for k, v in d.items():
        key = f"{prefix}{k}"
        if isinstance(v, dict):
            out.update(flatten(v, key + "."))
        elif isinstance(v, (int, float)) and not isinstance(v, bool):
            out[key] = float(v)
    return out


def load_runs(db: str) -> list[dict[str, float]]:
    """Muat dan ratakan seluruh file JSON pengulangan untuk satu database."""
    files = sorted(glob.glob(str(RES / f"{db}_full_run*.json")))
    runs: list[dict[str, float]] = []
    for f in files:
        try:
            with open(f, encoding="utf-8") as fh:
                payload = json.load(fh)
        except (OSError, json.JSONDecodeError) as exc:
            raise RuntimeError(f"Gagal membaca file input '{f}': {exc}") from exc
        if not isinstance(payload, dict):
            raise ValueError(
                f"Format JSON tidak valid di '{f}': objek JSON diharapkan.")
        runs.append(flatten(payload))
    return runs


def fmt_num(val: float, sig: int = 4) -> str:
    """Format angka agar mudah dibaca tanpa notasi ilmiah."""
    if np.isnan(val):
        return "-"
    if abs(val) < STD_EPS:
        return "0"
    mag = math.floor(math.log10(abs(val)))
    decimals = sig - 1 - mag
    rounded = round(val, decimals)
    if abs(rounded) < STD_EPS:
        return "0"
    if abs(rounded) >= 1000:
        if abs(val) >= 10000 or decimals <= 0:
            return f"{val:,.0f}"
        return f"{rounded:,.{decimals}f}".rstrip("0").rstrip(".")
    if decimals <= 0:
        return f"{rounded:.0f}"
    return f"{rounded:.{decimals}f}".rstrip("0").rstrip(".")


def fmt_mean_std(mean: float, std: float, scale: float = 1.0) -> str:
    """Format pasangan 'mean ± std' dengan batas nol untuk std < 1e-12."""
    if np.isnan(mean):
        return "-"
    s_val = 0.0 if (np.isnan(std) or abs(std) < STD_EPS) else std * scale
    return f"{fmt_num(mean * scale, 4)} ± {fmt_num(s_val, 3)}"


def style_ax(ax: plt.Axes) -> None:
    """Terapkan gaya visual yang konsisten pada sumbu grafik."""
    ax.spines[["top", "right"]].set_visible(False)
    ax.spines[["left", "bottom"]].set_color("#c2c2c2")
    ax.grid(axis="y", color=GRID, linewidth=1)
    ax.set_axisbelow(True)
    ax.tick_params(colors="#666666")


def plot_grouped_bars(
    ax: plt.Axes,
    labels: list[str],
    metric_keys: list[str],
    get_fn: Callable[[str, str], tuple[float, float]],
    present: list[str],
    ylabel: str,
    title: str,
    scale: float = 1.0,
) -> None:
    """Gambar grafik batang berkelompok (mean ± std) beserta label angka."""
    w = 0.35
    x = np.arange(len(metric_keys))
    max_top = 0.0
    for i, db in enumerate(present):
        vals = [get_fn(db, k) for k in metric_keys]
        means = [0.0 if np.isnan(v[0]) else v[0] * scale for v in vals]
        errs = [0.0 if (np.isnan(v[1]) or abs(v[1]) < STD_EPS)
                else v[1] * scale for v in vals]
        pos = x + (i - (len(present) - 1) / 2) * w
        ax.bar(pos, means, w, yerr=errs, color=COLORS[db], label=db,
               capsize=3, error_kw={"ecolor": INK, "elinewidth": 1})
        for px, m, e, (raw_m, _) in zip(pos, means, errs, vals):
            if np.isnan(raw_m):
                continue
            top = m + e
            max_top = max(max_top, top)
            ax.annotate(fmt_num(m, 3), (px, top),
                        textcoords="offset points", xytext=(0, 4),
                        ha="center", va="bottom", fontsize=8, color=INK)
    ax.set_xticks(x)
    ax.set_xticklabels(labels)
    ax.set_ylabel(ylabel)
    ax.set_title(title)
    if max_top > 0:
        ax.set_ylim(0, max_top * 1.16)
    ax.legend(frameon=False)
    style_ax(ax)


def build_summary_md(
    summary: pd.DataFrame,
    present: list[str],
    get_fn: Callable[[str, str], tuple[float, float]],
) -> str:
    """Bangun tabel Markdown ringkasan metrik dan bagian memori/disk (MB)."""
    lines = ["| Metrik | " + " | ".join(f"{d} (mean ± std)" for d in present)
             + " |", "|---|" + "---|" * len(present)]
    for metrik in sorted(summary.metrik.unique()):
        cells = [fmt_mean_std(*get_fn(d, metrik)) for d in present]
        lines.append(f"| {metrik} | " + " | ".join(cells) + " |")

    mem_rows = [
        ("memory_before_load", "Memori sebelum muat data (bytes -> MB)", 1 / MB),
        ("memory_after_load.used_memory", "Redis used_memory (MB)", 1 / MB),
        ("memory_after_load.used_memory_rss", "Redis used_memory_rss (MB)", 1 / MB),
        ("memory_after_load.aof_current_size", "Redis AOF size (MB)", 1 / MB),
        ("memory_after_load.ft_total_index_memory_mb",
         "Redis total index memory (MB)", 1.0),
        ("memory_after_load.ft_vector_index_mb",
         "Redis vector index memory (MB)", 1.0),
        ("memory_after_load.bucket_mem_used",
         "Couchbase bucket_mem_used (MB)", 1 / MB),
        ("memory_after_load.bucket_data_used",
         "Couchbase bucket_data_used (MB)", 1 / MB),
        ("memory_after_load.bucket_disk_used",
         "Couchbase bucket_disk_used (MB)", 1 / MB),
        ("memory_after_load.index_stats.indexer_memory_used",
         "Couchbase indexer_memory_used (MB)", 1 / MB),
        ("memory_after_load.index_stats.idx_vec_memory_used",
         "Couchbase idx_vec_memory_used (MB)", 1 / MB),
        ("memory_after_load.index_stats.idx_vec_disk_size",
         "Couchbase idx_vec_disk_size (MB)", 1 / MB),
        ("memory_after_load.kv_dir_bytes",
         "Couchbase kv_dir_bytes di disk (MB)", 1 / MB),
        ("memory_after_load.index_dir_bytes",
         "Couchbase index_dir_bytes di disk (MB)", 1 / MB),
        ("memory_after_load.data_dir_bytes",
         "Total ukuran direktori data di disk (MB)", 1 / MB),
    ]
    lines.extend([
        "",
        "## Ringkasan Memori & Ukuran Disk (MB)",
        "",
        "| Metrik | " + " | ".join(f"{d} (mean ± std MB)" for d in present) + " |",
        "|---|" + "---|" * len(present),
    ])
    for key, label, scale in mem_rows:
        cells = [fmt_mean_std(*get_fn(d, key), scale=scale) for d in present]
        if any(c != "-" for c in cells):
            lines.append(f"| {label} | " + " | ".join(cells) + " |")
    return "\n".join(lines) + "\n"


def main() -> None:
    """Agregasikan JSON benchmark menjadi summary.csv, summary.md, dan grafik."""
    if not RES.exists():
        sys.exit(f"Direktori hasil tidak ditemukan: {RES}")

    rows: list[dict[str, Any]] = []
    for db in DBS:
        try:
            runs = load_runs(db)
        except (RuntimeError, ValueError) as exc:
            sys.exit(str(exc))
        if not runs:
            continue
        df = pd.DataFrame(runs)
        for col in df.columns:
            if col in ("run", "n"):
                continue
            s = df[col].dropna()
            if s.empty:
                continue
            # Hitung rata-rata dan simpangan baku sampel (ddof=1, pembagi N-1)
            # untuk merepresentasikan variasi antar pengulangan benchmark (N=3).
            rows.append({
                "database": db, "metrik": col, "runs": int(len(s)),
                "mean": float(s.mean()),
                "std": float(s.std(ddof=1)) if len(s) > 1 else np.nan})
    summary = pd.DataFrame(rows)
    if summary.empty:
        sys.exit("Tidak ada file results/*_full_run*.json")
    summary.to_csv(RES / "summary.csv", index=False)

    present = [d for d in DBS if d in set(summary.database)]

    def get(db: str, metrik: str) -> tuple[float, float]:
        """Ambil pasangan (mean, std) untuk satu database dan metrik."""
        r = summary[(summary.database == db) & (summary.metrik == metrik)]
        if r.empty:
            return np.nan, np.nan
        return float(r["mean"].iloc[0]), float(r["std"].iloc[0])

    (RES / "summary.md").write_text(
        build_summary_md(summary, present, get), encoding="utf-8")

    # ---- grafik 1: latensi p95 per operasi (tanpa KNN) ----
    ops = sorted({m.rsplit(".p95_ms", 1)[0] for m in summary.metrik
                  if m.endswith(".p95_ms") and not m.startswith("knn.")})
    if ops:
        fig, ax = plt.subplots(figsize=(8, 4.5))
        plot_grouped_bars(
            ax, ops, [f"{o}.p95_ms" for o in ops], get, present,
            "Latensi p95 (ms)",
            "Latensi p95 per operasi (rata-rata ± simpangan baku)")
        fig.tight_layout()
        fig.savefig(FIG / "latensi_p95.png", dpi=200)
        plt.close(fig)

    # ---- grafik 2: recall@10 lawan latensi p95 pencarian vektor ----
    def order(name: str) -> int:
        """Ekstrak nilai parameter numerik (ef / nprobes) untuk pengurutan."""
        m = re.search(r"(\d+)$", name)
        return int(m.group(1)) if m else 0

    fig, ax = plt.subplots(figsize=(6.5, 4.5))
    drew = False
    for db in present:
        keys = sorted({m.split(".")[1] for m in summary.metrik
                       if m.startswith("knn.")
                       and not np.isnan(get(db, m)[0])}, key=order)
        pts = []
        for k in keys:
            lat = get(db, f"knn.{k}.p95_ms")[0]
            rec = get(db, f"knn.{k}.recall_at_10")[0]
            if not (np.isnan(lat) or np.isnan(rec)):
                pts.append((lat, rec, k))
        if pts:
            drew = True
            ax.plot([p[0] for p in pts], [p[1] for p in pts], "-o",
                    color=COLORS[db], label=db, lw=2, ms=8)
            for lat, rec, k in pts:
                ax.annotate(k, (lat, rec), textcoords="offset points",
                            xytext=(6, -12), fontsize=8, color="#666666")
    if drew:
        ax.set_xlabel("Latensi p95 (ms)")
        ax.set_ylabel("Recall@10")
        ax.set_title("Pencarian vektor: recall lawan latensi")
        ax.legend(frameon=False)
        style_ax(ax)
        fig.tight_layout()
        fig.savefig(FIG / "recall_vs_latensi.png", dpi=200)
    plt.close(fig)

    # ---- grafik 3: throughput per operasi ----
    tp_ops = ["read_by_key", "filter", "aggregate", "update"]
    tp_keys = [f"{o}.throughput_ops" for o in tp_ops]
    if any(not np.isnan(get(d, k)[0]) for d in present for k in tp_keys):
        fig, ax = plt.subplots(figsize=(8, 4.5))
        plot_grouped_bars(
            ax, tp_ops, tp_keys, get, present,
            "Throughput (ops/detik)",
            "Throughput per operasi (rata-rata ± simpangan baku)")
        fig.tight_layout()
        fig.savefig(FIG / "throughput_ops.png", dpi=200)
        plt.close(fig)

    # ---- grafik 4: bulk insert & ukuran disk ----
    fig, (ax1, ax2) = plt.subplots(1, 2, figsize=(11, 4.5))
    plot_grouped_bars(
        ax1, ["bulk_insert_s", "bulk_insert_plus_index_s"],
        ["bulk_insert_s", "bulk_insert_plus_index_s"], get, present,
        "Waktu (detik)", "Waktu bulk insert & pembangunan indeks")
    plot_grouped_bars(
        ax2, ["data_dir_bytes"], ["memory_after_load.data_dir_bytes"],
        get, present, "Ukuran disk (MB)",
        "Ukuran direktori data di disk (MB)", scale=1 / MB)
    fig.tight_layout()
    fig.savefig(FIG / "bulk_dan_storage.png", dpi=200)
    plt.close(fig)

    print("Selesai: results/summary.csv, summary.md, figures/")


if __name__ == "__main__":
    main()
