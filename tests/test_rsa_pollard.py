import json
import random
from pathlib import Path

import pytest

from src.arithmetic import egcd, modpow
from src.pollard import is_powersmooth, pollard_pm1
from src.primality import miller_rabin
from src.rsa import rsa_keygen

REF = json.loads((Path(__file__).parents[1] / "data" / "reference.json").read_text())


@pytest.mark.parametrize("safe", [False, True])
@pytest.mark.parametrize("k", [32, 64])
def test_rsa_keygen(k, safe):
    key = rsa_keygen(k, random.Random(1), safe=safe)
    assert key["p"] != key["q"]
    assert key["n"] == key["p"] * key["q"]
    assert key["n"].bit_length() == 2 * k
    assert egcd(key["e"], key["phi"])[0] == 1
    assert key["e"] * key["d"] % key["phi"] == 1
    assert modpow(modpow(42, key["e"], key["n"]), key["d"], key["n"]) == 42
    if safe:
        for p in (key["p"], key["q"]):
            assert miller_rabin((p - 1) // 2, 20, random.Random(0))


def test_pollard_stinson_example():
    ex = REF["pollard_stinson"]
    assert ex["factor"] * ex["cofactor"] == ex["n"]
    assert pollard_pm1(ex["n"], ex["B"]) == (ex["factor"], "sukses")


def test_pollard_success_and_failure():
    # 1201 - 1 = 2^4 * 3 * 5^2 (mulus), 1000000007 - 1 = 2 * 500000003
    assert pollard_pm1(1201 * 1000000007, 100) == (1201, "sukses")
    assert pollard_pm1(1000000007 * 1000000087, 100) == (None, "gagal (gcd=1)")
    factor, status = pollard_pm1(1201 * 2801, 100)  # kedua faktor mulus
    assert factor in (1201, 2801) or (factor is None and status == "gagal (gcd=n)")


def test_is_powersmooth():
    assert is_powersmooth(1200, 25)
    assert not is_powersmooth(1200, 16)
    assert not is_powersmooth(2 * 500000003, 100)
