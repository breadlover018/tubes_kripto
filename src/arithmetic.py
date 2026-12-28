"""Aritmetika dasar: eksponensiasi modular, Euclid diperluas, invers, saringan."""


def modpow(base: int, exp: int, mod: int) -> int:
    """Eksponensiasi modular cepat (square-and-multiply): base^exp mod mod."""
    if mod == 1:
        return 0
    result = 1
    base %= mod
    while exp > 0:
        if exp & 1:
            result = (result * base) % mod
        exp >>= 1
        base = (base * base) % mod
    return result


def egcd(a: int, b: int):
    """Extended Euclidean Algorithm: (g, x, y) dengan a*x + b*y = g."""
    old_r, r = a, b
    old_s, s = 1, 0
    old_t, t = 0, 1
    while r != 0:
        q = old_r // r
        old_r, r = r, old_r - q * r
        old_s, s = s, old_s - q * s
        old_t, t = t, old_t - q * t
    return old_r, old_s, old_t


def modinv(a: int, m: int) -> int:
    """Invers modular dari a modulo m."""
    g, x, _ = egcd(a, m)
    if g != 1:
        raise ValueError(f"Invers modular tidak ada untuk {a} mod {m} (gcd={g})")
    return x % m


def small_primes(B: int) -> list:
    """Daftar prima < B menggunakan Saringan Eratosthenes."""
    if B <= 2:
        return []
    is_prime = [True] * B
    is_prime[0] = is_prime[1] = False
    for p in range(2, int(B ** 0.5) + 1):
        if is_prime[p]:
            for multiple in range(p * p, B, p):
                is_prime[multiple] = False
    return [p for p, prime in enumerate(is_prime) if prime]
