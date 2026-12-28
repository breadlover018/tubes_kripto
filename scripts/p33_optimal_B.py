"""P3.3: optimasi ambang trial division B.

Uji utama: waktu pencarian (Tabel V.8, L.2, Gambar V.5, L.3-L.5).
Uji tambahan: waktu total termasuk saringan sampai 1024 bit (Tabel V.9, Gambar L.6).
"""
import random
import statistics
import time

from common import RESULTS, plt, save_figure, seed_for

import pandas as pd

from src.generators import gen_random

B_VALUES = [10, 50, 100, 500, 1000, 5000]
T = 10
K_MAIN = [32, 64, 128, 256]
K_EXTRA = [32, 64, 128, 256, 512, 1024]


def measure(k, B, reps):
    rows = []
    for rep in range(reps):
        seed = seed_for(k, rep)
        rng = random.Random(seed)
        start = time.perf_counter()
        _, stats = gen_random(k, B, T, rng)
        total = time.perf_counter() - start  # termasuk pembentukan saringan
        rows.append({"k": k, "B": B, "rep": rep + 1, "seed": seed,
                     "total_time": total, **stats})
    return rows


def summarise(rows):
    return pd.DataFrame(rows).groupby(["k", "B"], sort=False).agg(
        median_time=("time", "median"), mean_time=("time", "mean"),
        sd_time=("time", "std"), median_total=("total_time", "median"),
        mean_total=("total_time", "mean"),
        mean_candidates=("candidates", "mean"),
        mean_rejected=("trial_rejected", "mean"), mean_mr=("MR_calls", "mean"),
        reps=("rep", "size"),
    ).reset_index()


def best_per_k(summary, column):
    return summary.loc[summary.groupby("k")[column].idxmin()]


def line_chart(summary, column, ylabel, title, filename, best=None):
    plt.figure(figsize=(10, 6))
    for k, data in summary.groupby("k"):
        plt.plot(data["B"], data[column], marker="o", lw=2, label=f"k = {k}")
    if best is not None:
        for _, row in best.iterrows():
            plt.scatter(row["B"], row[column], marker="*", s=180, zorder=5)
    plt.xscale("log")
    plt.xlabel("Ambang B (skala log)")
    plt.ylabel(ylabel)
    plt.title(title)
    plt.grid(alpha=0.3)
    plt.legend()
    save_figure(filename)


def main():
    # Uji utama
    rows = [r for k in K_MAIN for B in B_VALUES for r in measure(k, B, 10)]
    summary = summarise(rows)
    best = best_per_k(summary, "median_time")
    pd.DataFrame(rows).to_csv(RESULTS / "p33_raw.csv", index=False)
    summary.to_csv(RESULTS / "p33_summary.csv", index=False)
    best.to_csv(RESULTS / "p33_optimal_B.csv", index=False)
    print("B optimal (median waktu pencarian):")
    print(best[["k", "B", "median_time", "mean_time", "mean_mr"]].to_string(index=False))

    line_chart(summary, "median_time", "Median Waktu Komputasi (detik)",
               "Median Waktu Pembangkitan Prima terhadap B",
               "fig_V5_p33_median_time.png", best)
    line_chart(summary, "mean_time", "Rata-rata Waktu Komputasi (detik)",
               "Rata-rata Waktu Pembangkitan Prima terhadap B",
               "fig_L3_p33_mean_time.png")
    line_chart(summary, "mean_mr", "Rata-rata Jumlah Miller-Rabin Calls",
               "Pengaruh B terhadap Jumlah Pengujian Miller-Rabin",
               "fig_L4_p33_mr_calls.png")
    line_chart(summary, "mean_rejected", "Rata-rata Kandidat Ditolak",
               "Jumlah Kandidat yang Ditolak oleh Trial Division",
               "fig_L5_p33_rejected.png")

    # Uji tambahan
    rows = [r for k in K_EXTRA for B in B_VALUES
            for r in measure(k, B, 10 if k <= 256 else 5)]
    summary = summarise(rows)
    best = best_per_k(summary, "median_total")
    pd.DataFrame(rows).to_csv(RESULTS / "p33_extra_raw.csv", index=False)
    summary.to_csv(RESULTS / "p33_extra_summary.csv", index=False)
    print("\nB optimal (median waktu total):")
    print(best[["k", "B", "median_total", "mean_total", "mean_mr", "reps"]]
          .to_string(index=False))

    plt.figure(figsize=(10, 6))
    for k, data in summary.groupby("k"):
        plt.plot(data["B"], data["median_total"], marker="o", label=f"{k} bit")
    plt.xscale("log")
    plt.yscale("log")
    plt.xlabel("Ambang B (log)")
    plt.ylabel("Median waktu total (detik, log)")
    plt.title("Optimasi B termasuk pembentukan saringan (uji tambahan)")
    plt.grid(alpha=0.3)
    plt.legend(ncol=2)
    save_figure("fig_L6_p33_total_time.png")


if __name__ == "__main__":
    main()
