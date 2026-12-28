"""W3.5: Pollard p-1 pada modulus RSA (Tabel V.6-V.7, L.1, Gambar V.4)."""
import random
import time

from common import RESULTS, plt, save_figure

import pandas as pd

from src.pollard import is_powersmooth, pollard_pm1
from src.rsa import rsa_keygen

K_VALUES = [32, 48, 64, 80, 96]
BOUNDS = [10**3, 10**4, 10**5]
KEYS = 100
KINDS = ["Prima biasa", "Prima aman"]


def attack(kind, k, i, bounds):
    seed = f"w35-{kind}-{k}-{i}"
    key = rsa_keygen(k, random.Random(seed), safe=(kind == "Prima aman"))
    for B in bounds:
        start = time.perf_counter()
        factor, status = pollard_pm1(key["n"], B)
        elapsed = time.perf_counter() - start
        if factor is not None:
            assert 1 < factor < key["n"] and key["n"] % factor == 0
        smooth = is_powersmooth(key["p"] - 1, B) or is_powersmooth(key["q"] - 1, B)
        yield {"kind": kind, "k": k, "B": B, "seed": seed, "n": str(key["n"]),
               "factor": "" if factor is None else str(factor),
               "success": int(factor is not None), "status": status,
               "smooth": int(smooth), "time": elapsed}


def run(k_values, bounds):
    rows = []
    for kind in KINDS:
        for k in k_values:
            for i in range(KEYS):
                rows.extend(attack(kind, k, i, bounds))
            print(f"{kind:12s} k = {k:2d} selesai", flush=True)
    return pd.DataFrame(rows)


def main():
    main_df = run(K_VALUES, BOUNDS)
    success = main_df.pivot_table(index=["k", "kind"], columns="B",
                                  values="success", aggfunc="mean") * 100
    times = main_df.pivot_table(index=["k", "kind"], columns="B", values="time")
    main_df.to_csv(RESULTS / "w35_raw.csv", index=False)
    success.to_csv(RESULTS / "w35_success_percent.csv")
    times.to_csv(RESULTS / "w35_mean_time.csv")
    print("\nKeberhasilan (%):")
    print(success.round(1).to_string())
    print("Hasil yang berbeda dari kontrol kemulusan:",
          int((main_df["success"] != main_df["smooth"]).sum()))

    plt.figure(figsize=(9, 5))
    for B in BOUNDS:
        for kind, style in zip(KINDS, ["o-", "x--"]):
            data = main_df[(main_df["B"] == B) & (main_df["kind"] == kind)]
            rate = data.groupby("k")["success"].mean() * 100
            plt.plot(rate.index, rate.values, style, label=f"{kind}, B={B}")
    plt.xlabel("Ukuran bit per prima (k)")
    plt.ylabel("Modulus terfaktor (%)")
    plt.title("Keberhasilan Pollard p-1: Prima Biasa vs Prima Aman")
    plt.xticks(K_VALUES)
    plt.grid(alpha=0.3)
    plt.legend()
    save_figure("fig_V4_w35_pollard.png")

    # Tambahan: B = 10^6 pada kunci 64 bit yang sama
    extra = run([64], [10**6])
    extra.to_csv(RESULTS / "w35_extra_64bit_B1e6.csv", index=False)
    print(extra.groupby("kind").agg(
        keys=("success", "size"), successes=("success", "sum"),
        smooth=("smooth", "sum"), mean_time=("time", "mean")).round(4).to_string())


if __name__ == "__main__":
    main()
