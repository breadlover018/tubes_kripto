"""Generator prima: acak (W3.1), inkremental (W3.2), dan prima aman (W3.4).

Semua generator mengembalikan (prima, stats) dengan kunci stats:
time, candidates, trial_rejected, MR_calls.
"""
import random
import time

from .arithmetic import small_primes
from .primality import miller_rabin


def _check(k, B, t, k_min):
    if k < k_min:
        raise ValueError(f"k minimal {k_min}.")
    if B < 2:
        raise ValueError("B minimal 2.")
    if t < 1:
        raise ValueError("t minimal 1.")


def _stats(start, candidates, rejected, mr_calls):
    return {
        "time": time.perf_counter() - start,
        "candidates": candidates,
        "trial_rejected": rejected,
        "MR_calls": mr_calls,
    }


def _random_odd(bits, rng):
    """Bilangan ganjil sepanjang `bits` bit dengan dua bit teratas bernilai 1."""
    n = rng.getrandbits(bits)
    return n | (1 << (bits - 1)) | (1 << (bits - 2)) | 1


def gen_random(k, B, t, rng):
    """W3.1: kandidat acak, trial division prima < B, lalu Miller-Rabin."""
    _check(k, B, t, 3)
    primes = small_primes(B)
    candidates = rejected = mr_calls = 0
    start = time.perf_counter()

    while True:
        n = _random_odd(k, rng)
        candidates += 1

        passed = True
        for p in primes:
            if n == p:
                break
            if n % p == 0:
                passed = False
                break
        if not passed:
            rejected += 1
            continue

        mr_calls += 1
        if miller_rabin(n, t, rng):
            return n, _stats(start, candidates, rejected, mr_calls)


def incremental_prime_gen(k, B, t, rng=None):
    """W3.2: n0 acak, sisa n0 mod p disimpan lalu digeser +2 tanpa membagi ulang."""
    _check(k, B, t, 3)
    if rng is None:
        rng = random.Random()
    primes = small_primes(B)[1:]  # tanpa 2: semua kandidat ganjil
    candidates = rejected = mr_calls = 0
    start = time.perf_counter()

    while True:
        n0 = _random_odd(k, rng)
        remainders = {p: n0 % p for p in primes}
        candidate = n0

        while candidate < (1 << k):
            candidates += 1
            if any(r == 0 and candidate != p for p, r in remainders.items()):
                rejected += 1
            else:
                mr_calls += 1
                if miller_rabin(candidate, t, rng):
                    return candidate, _stats(start, candidates, rejected, mr_calls)

            candidate += 2
            for p in primes:
                r = remainders[p] + 2
                remainders[p] = r - p if r >= p else r


def gen_safe(k, B, t, rng, max_attempts=2_000_000):
    """W3.4: prima aman p = 2q + 1 sepanjang k bit, dengan q juga prima."""
    _check(k, B, t, 6)
    primes = small_primes(B)
    candidates = rejected = mr_calls = 0
    start = time.perf_counter()

    for _ in range(max_attempts):
        q = _random_odd(k - 1, rng)
        p = 2 * q + 1
        candidates += 1

        # Saring q dan p sekaligus
        passed = True
        for r in primes:
            if (q != r and q % r == 0) or (p != r and p % r == 0):
                passed = False
                break
        if not passed:
            rejected += 1
            continue

        mr_calls += 1
        if not miller_rabin(q, t, rng):
            continue
        mr_calls += 1
        if not miller_rabin(p, t, rng):
            continue

        return p, _stats(start, candidates, rejected, mr_calls)

    raise RuntimeError("Batas percobaan tercapai.")
