"""W3.5: serangan Pollard p-1 (tahap 1) dan kontrol kemulusan."""
from functools import lru_cache

from .arithmetic import egcd, modpow, small_primes


@lru_cache(maxsize=None)
def primes_upto(B):
    """Prima <= B (disimpan agar saringan tidak diulang)."""
    return tuple(small_primes(B + 1))


def max_power(r, B):
    """Pangkat terbesar dari r yang tidak melebihi B."""
    re = r
    while re * r <= B:
        re *= r
    return re


def pollard_pm1(n, B, a=2, check_every=64):
    """Kembalikan (faktor, status); faktor = None jika serangan gagal."""
    g = egcd(a, n)[0]
    if 1 < g < n:
        return g, "sukses"

    primes = primes_upto(B)
    x = a % n
    saved_x, saved_i = x, 0  # titik aman jika gcd melompat ke n

    for i, r in enumerate(primes):
        x = modpow(x, max_power(r, B), n)

        if (i + 1) % check_every == 0 or i == len(primes) - 1:
            g = egcd(x - 1, n)[0]
            if g == 1:
                saved_x, saved_i = x, i + 1
                continue
            if g < n:
                return g, "sukses"

            # g == n: ulangi blok terakhir, naikkan pangkat satu per satu
            x = saved_x
            for r2 in primes[saved_i:i + 1]:
                re = 1
                while re * r2 <= B:
                    re *= r2
                    x = modpow(x, r2, n)
                    g = egcd(x - 1, n)[0]
                    if 1 < g < n:
                        return g, "sukses"
                    if g == n:
                        return None, "gagal (gcd=n)"

    return None, "gagal (gcd=1)"


def is_powersmooth(m, B):
    """Apakah semua pangkat prima pembagi m tidak melebihi B?"""
    for r in primes_upto(B):
        re = 1
        while m % r == 0:
            m //= r
            re *= r
            if re > B:
                return False
        if m == 1:
            return True
    return m == 1
