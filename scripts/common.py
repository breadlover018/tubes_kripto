"""Pengaturan bersama untuk skrip eksperimen."""
import sys
from pathlib import Path

import matplotlib

matplotlib.use("Agg")  # simpan grafik ke berkas tanpa membuka jendela
import matplotlib.pyplot as plt  # noqa: E402

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))

RESULTS = ROOT / "results"
FIGURES = RESULTS / "figures"
FIGURES.mkdir(parents=True, exist_ok=True)

BASE_SEED = 12345


def seed_for(k, rep, offset=0):
    """Rumus seed pada laporan (BAB V.3)."""
    return BASE_SEED + 1009 * k + 1000003 * rep + offset


def save_figure(name):
    plt.tight_layout()
    plt.savefig(FIGURES / name, dpi=300, bbox_inches="tight")
    plt.close("all")
