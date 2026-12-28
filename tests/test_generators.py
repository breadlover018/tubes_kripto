import json
import random
from math import isqrt
from pathlib import Path

import pytest

from src.generators import gen_random, gen_safe, incremental_prime_gen

REF = json.loads((Path(__file__).parents[1] / "data" / "reference.json").read_text())


def is_prime_naive(n):
    """Kontrol independen: trial division sampai akar n."""
    return n >= 2 and all(n % i for i in range(2, isqrt(n) + 1))


@pytest.mark.parametrize("generator", [gen_random, incremental_prime_gen])
@pytest.mark.parametrize("k", [8, 12, 16, 24])
def test_prime_generators(generator, k):
    for seed in range(20):
        p, stats = generator(k, 100, 10, random.Random(seed))
        assert is_prime_naive(p)
        assert p.bit_length() == k
        if generator is gen_random:
            assert p >> (k - 2) == 3
        assert stats["candidates"] == stats["trial_rejected"] + stats["MR_calls"]
        assert generator(k, 100, 10, random.Random(seed))[0] == p  # reproducible


@pytest.mark.parametrize("k", [6, 8, 12, 16])
def test_safe_prime_generator(k):
    p, stats = gen_safe(k, 100, 10, random.Random(42))
    q = (p - 1) // 2
    assert p == 2 * q + 1
    assert is_prime_naive(p) and is_prime_naive(q)
    assert p.bit_length() == k and q.bit_length() == k - 1
    assert p >> (k - 2) == 3
    assert stats["MR_calls"] >= 2
    assert 0 <= stats["trial_rejected"] < stats["candidates"]
    if p < 400:
        assert p in REF["safe_primes_below_400"]
    assert gen_safe(k, 100, 10, random.Random(42))[0] == p


@pytest.mark.parametrize("args", [(2, 100, 10), (16, 1, 10), (16, 100, 0)])
def test_invalid_parameters(args):
    for generator in (gen_random, incremental_prime_gen, gen_safe):
        with pytest.raises(ValueError):
            generator(*args, random.Random(0))
