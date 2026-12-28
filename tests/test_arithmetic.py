import json
import random
from pathlib import Path

import pytest

from src.arithmetic import egcd, modinv, modpow, small_primes
from src.primality import miller_rabin

REF = json.loads((Path(__file__).parents[1] / "data" / "reference.json").read_text())


def test_modpow_matches_builtin_pow():
    assert modpow(2, 10, 1000) == 24
    assert modpow(5, 3, 1) == 0
    rng = random.Random(1)
    for _ in range(200):
        b, e, m = rng.getrandbits(64), rng.getrandbits(32), rng.getrandbits(64) + 2
        assert modpow(b, e, m) == pow(b, e, m)


def test_egcd_bezout_identity():
    assert egcd(240, 46)[0] == 2
    rng = random.Random(2)
    for _ in range(200):
        a, b = rng.getrandbits(80), rng.getrandbits(80)
        g, x, y = egcd(a, b)
        assert a * x + b * y == g
        assert a % g == 0 and b % g == 0


def test_modinv():
    for a, m in [(3, 11), (17, 3120), (65537, 10**18 + 9)]:
        assert a * modinv(a, m) % m == 1
    with pytest.raises(ValueError):
        modinv(6, 9)


def test_small_primes_against_reference():
    assert small_primes(100) == REF["primes_below_100"]
    for limit, count in REF["prime_counting"]:
        assert len(small_primes(limit)) == count


def test_miller_rabin_against_reference():
    rng = random.Random(42)
    for p in REF["primes_below_100"] + REF["large_primes"]:
        assert miller_rabin(p, 20, rng), p
    for c in REF["composites"] + REF["carmichael_numbers"]:
        assert not miller_rabin(c, 20, rng), c
