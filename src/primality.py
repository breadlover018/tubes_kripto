"""Uji primalitas Miller-Rabin."""
import random

from .arithmetic import modpow


def miller_rabin(n: int, t: int = 20, rng: random.Random = None) -> bool:
    """Uji primalitas Miller-Rabin dengan t putaran (probabilistik)."""
    if rng is None:
        rng = random.Random()
    if n < 2:
        return False
    if n in (2, 3):
        return True
    if n % 2 == 0:
        return False

    # Tulis n - 1 = 2^s * d dengan d ganjil
    d = n - 1
    s = 0
    while d % 2 == 0:
        d //= 2
        s += 1

    for _ in range(t):
        a = rng.randrange(2, n - 1)
        x = modpow(a, d, n)
        if x == 1 or x == n - 1:
            continue
        for _ in range(s - 1):
            x = modpow(x, 2, n)
            if x == n - 1:
                break
        else:
            return False  # pasti komposit
    return True  # kemungkinan besar prima
