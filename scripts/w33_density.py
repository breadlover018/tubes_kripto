"""W3.3: kepadatan prima vs Teorema Bilangan Prima (Tabel V.3, Gambar V.1)."""
import math
import random
import statistics

from common import RESULTS, plt, save_figure, seed_for

import pandas as pd

from src.generators import gen_random, incremental_prime_gen

BIT_SIZES = [128, 256, 512, 1024]
B, T, TRIALS = 100, 10, 15
# (mode, generator, offset seed)
GENERATORS = [("random", gen_random, 0), ("incremental", incremental_prime_gen, 777)]


def pnt_prediction(k):
    """Ekspektasi jumlah kandidat ganjil k-bit: k ln 2 / 2."""
    return k * math.log(2) / 2


def main():
    raw, summary = [], []
    for mode, generator, offset in GENERATORS:
        for k in BIT_SIZES:
            rows = []
            for rep in range(TRIALS):
                seed = seed_for(k, rep, offset)
                _, stats = generator(k, B, T, random.Random(seed))
                rows.append({"mode": mode, "k": k, "B": B, "t": T, "seed": seed, **stats})
            raw += rows

            cand = [r["candidates"] for r in rows]
            mr = [r["MR_calls"] for r in rows]
            pred = pnt_prediction(k)
            summary.append({
                "mode": mode, "k": k, "pnt": pred,
                "mean_candidates": statistics.mean(cand),
                "sd_candidates": statistics.stdev(cand),
                "diff_percent": (statistics.mean(cand) - pred) / pred * 100,
                "mean_rejected": statistics.mean(r["trial_rejected"] for r in rows),
                "mean_mr": statistics.mean(mr),
                "sd_mr": statistics.stdev(mr),
                "mean_time": statistics.mean(r["time"] for r in rows),
            })

    df = pd.DataFrame(summary)
    pd.DataFrame(raw).to_csv(RESULTS / "w33_raw.csv", index=False)
    df.to_csv(RESULTS / "w33_summary.csv", index=False)
    print(df.round(4).to_string(index=False))

    rand = df[df["mode"] == "random"]
    inc = df[df["mode"] == "incremental"]
    _, axes = plt.subplots(1, 2, figsize=(13, 5))
    axes[0].plot(BIT_SIZES, [pnt_prediction(k) for k in BIT_SIZES], "k--", lw=2,
                 label="Prediksi PNT ($k\\ln 2 / 2$)")
    for data, marker, label in [(rand, "o", "Mode Acak (W3.1)"),
                                (inc, "s", "Mode Inkremental (W3.2)")]:
        axes[0].errorbar(data["k"], data["mean_candidates"], yerr=data["sd_candidates"],
                         marker=marker, capsize=4, lw=2, label=label)
        axes[1].plot(data["k"], data["mean_mr"], marker=marker, lw=2,
                     label="MR Calls: " + label)
    axes[0].set_title(f"Rata-rata Jumlah Kandidat vs Prediksi PNT (B={B})")
    axes[0].set_ylabel("Rata-rata kandidat per prima")
    axes[1].set_title(f"Rata-rata Pemanggilan Miller-Rabin per Prima (B={B})")
    axes[1].set_ylabel("Rata-rata pemanggilan Miller-Rabin")
    for ax in axes:
        ax.set_xlabel("Ukuran bit prima ($k$)")
        ax.set_xticks(BIT_SIZES)
        ax.grid(alpha=0.3)
        ax.legend()
    save_figure("fig_V1_w33_pnt.png")


if __name__ == "__main__":
    main()
