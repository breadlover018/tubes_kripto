"""W3.5: pembangkitan kunci RSA."""
from .arithmetic import egcd, modinv
from .generators import gen_random, gen_safe

RSA_E = 65537


def rsa_keygen(k, rng, safe=False, B=100, t=20, e=RSA_E):
    """Kunci RSA dengan k bit per prima (modulus 2k bit).

    safe=True memakai prima aman. Generator acak `random.Random` hanya untuk
    eksperimen yang dapat diulang, bukan untuk kunci sungguhan.
    """
    generator = gen_safe if safe else gen_random
    attempts = 0
    while True:
        attempts += 1
        p, _ = generator(k, B, t, rng)
        q, _ = generator(k, B, t, rng)
        if p == q:
            continue
        phi = (p - 1) * (q - 1)
        if egcd(e, phi)[0] != 1:
            continue
        return {"n": p * q, "e": e, "d": modinv(e, phi),
                "p": p, "q": q, "phi": phi, "attempts": attempts}
