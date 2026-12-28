"""W3.4: biaya prima biasa vs prima aman (Tabel V.4-V.5, Gambar V.2-V.3, L.1-L.2)."""
import random

from common import RESULTS, plt, save_figure, seed_for

import pandas as pd

from src.generators import gen_random, gen_safe

K_VALUES = [64, 96, 128, 256]
B, T, REPS = 100, 10, 10
ORDER = ["Prima biasa", "Prima aman"]
COLORS = ["steelblue", "darkorange"]


def bar_chart(summary, column, ylabel, title, filename, log=False):
    table = summary.pivot(index="k", columns="generator", values=column)[ORDER]
    table.plot(kind="bar", figsize=(9, 5), color=COLORS, logy=log)
    plt.xlabel("Ukuran Bit (k)")
    plt.ylabel(ylabel)
    plt.title(title)
    plt.xticks(rotation=0)
    plt.grid(axis="y", alpha=0.3)
    plt.legend(title="Generator")
    save_figure(filename)


def main():
    rows = []
    for k in K_VALUES:
        for rep in range(REPS):
            seed = seed_for(k, rep)
            for name, generator in zip(ORDER, [gen_random, gen_safe]):
                _, stats = generator(k, B, T, random.Random(seed))
                rows.append({"k": k, "generator": name, "rep": rep + 1,
                             "seed": seed, **stats})

    raw = pd.DataFrame(rows)
    summary = raw.groupby(["k", "generator"], sort=False).agg(
        mean_time=("time", "mean"), median_time=("time", "median"),
        sd_time=("time", "std"), mean_candidates=("candidates", "mean"),
        mean_rejected=("trial_rejected", "mean"), mean_mr=("MR_calls", "mean"),
    ).reset_index()
    times = summary.pivot(index="k", columns="generator", values="mean_time")
    ratio = times["Prima aman"] / times["Prima biasa"]

    raw.to_csv(RESULTS / "w34_raw.csv", index=False)
    summary.to_csv(RESULTS / "w34_summary.csv", index=False)
    ratio.rename("ratio_safe_over_normal").to_csv(RESULTS / "w34_ratio.csv")
    print(summary.round(6).to_string(index=False))
    print("\nRasio waktu aman/biasa:")
    print(ratio.round(2).to_string())

    bar_chart(summary, "mean_time", "Rata-rata Waktu (detik)",
              "Perbandingan Waktu Pembangkitan Prima Biasa dan Prima Aman",
              "fig_V2_w34_time.png")
    bar_chart(summary, "mean_candidates", "Rata-rata Jumlah Kandidat (Skala Log)",
              "Perbandingan Jumlah Percobaan Kandidat",
              "fig_V3_w34_candidates.png", log=True)
    bar_chart(summary, "mean_mr", "Rata-rata Pemanggilan Miller-Rabin",
              "Perbandingan Jumlah Pemanggilan Miller-Rabin",
              "fig_L1_w34_mr_calls.png")

    plt.figure(figsize=(9, 5))
    plt.plot(ratio.index, ratio.values, marker="o", color="darkorange", lw=2)
    plt.axhline(1, color="gray", ls="--", label="Rasio = 1")
    plt.xlabel("Ukuran Bit (k)")
    plt.ylabel("Rasio Waktu")
    plt.title("Rasio Waktu Pembangkitan Prima Aman terhadap Prima Biasa")
    plt.xticks(K_VALUES)
    plt.grid(alpha=0.3)
    plt.legend()
    save_figure("fig_L2_w34_ratio.png")


if __name__ == "__main__":
    main()
