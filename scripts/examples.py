"""Contoh keluaran program (lampiran D laporan)."""
import random

import common  # noqa: F401  (menambahkan root repo ke sys.path)

from src.arithmetic import modpow
from src.generators import gen_random, gen_safe
from src.rsa import rsa_keygen


def main():
    p, stats = gen_random(64, 100, 10, random.Random(12345))
    print("W3.1 prima 64 bit :", p, stats)

    p, stats = gen_safe(8, 100, 10, random.Random(42))
    q = (p - 1) // 2
    print(f"W3.4 prima aman   : {p} = 2({q}) + 1, biner {p:b} / {q:b}", stats)

    message = 123456789
    for name, safe in [("biasa", False), ("aman", True)]:
        key = rsa_keygen(64, random.Random(2026), safe=safe)
        cipher = modpow(message, key["e"], key["n"])
        plain = modpow(cipher, key["d"], key["n"])
        print(f"\nW3.5 RSA prima {name}: n = {key['n']} ({key['n'].bit_length()} bit)")
        print("cipher =", cipher, "| dekripsi =", plain)
        assert plain == message


if __name__ == "__main__":
    main()
