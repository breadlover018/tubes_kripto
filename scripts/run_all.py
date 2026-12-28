"""Jalankan seluruh eksperimen dan buat ulang semua grafik di laporan."""
import subprocess
import sys
import time
from pathlib import Path

SCRIPTS = ["examples.py", "w33_density.py", "w34_safe_prime.py",
           "w35_pollard.py", "p33_optimal_B.py"]


def main():
    here = Path(__file__).resolve().parent
    start = time.perf_counter()
    for script in SCRIPTS:
        print(f"\n===== {script} =====", flush=True)
        subprocess.run([sys.executable, str(here / script)], check=True)
    print(f"\nSelesai dalam {time.perf_counter() - start:.0f} detik. Lihat folder results/.")


if __name__ == "__main__":
    main()
