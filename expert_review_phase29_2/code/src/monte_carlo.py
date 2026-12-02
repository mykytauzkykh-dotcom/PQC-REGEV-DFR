"""Direct Monte Carlo estimation of the DFR.  Research PRNG (PCG64), NOT cryptographically secure.

Three estimators with different estimands (Protocol Sec. 2):
  * mc_key_averaged : fresh error vector e AND fresh r for every trial (i.i.d. trials) -> DFR_avg
  * mc_fixed_key    : one fixed e, fresh r for every trial (i.i.d. given e)            -> DFR(e)
  * mc_end_to_end   : full Regev keygen/encrypt/decrypt, one encryption per key          -> DFR_avg
                      (independent implementation path used for cross-checking)

Educational and research implementation. Not intended for production cryptographic use.
"""
from __future__ import annotations

import numpy as np

from .exact_probability import failure_weights_mod_q
from .lwe import RegevScheme, decode_array
from .noise_distributions import Distribution


def _fail_from_S(S: np.ndarray, mu: np.ndarray, q: int) -> np.ndarray:
    d = (S + mu * (q // 2)) % q
    return (decode_array(d, q) != mu)


def mc_key_averaged(e: Distribution, m: int, q: int, N: int, rng: np.random.Generator, chunk: int = 20000) -> int:
    """Number of failures in N i.i.d. trials (random message bit, fresh e and r each trial)."""
    fails, done = 0, 0
    while done < N:
        k = min(chunk, N - done)
        E = e.sample((k, m), rng).astype(np.int64)
        R = rng.integers(0, 2, size=(k, m), dtype=np.int8)
        S = (E * R).sum(axis=1)
        mu = rng.integers(0, 2, size=k, dtype=np.int64)
        fails += int(_fail_from_S(S, mu, q).sum())
        done += k
    return fails


def mc_fixed_key(e_vec: np.ndarray, q: int, N: int, rng: np.random.Generator, chunk: int = 20000) -> int:
    e_vec = np.asarray(e_vec, dtype=np.int64)
    m = e_vec.shape[0]
    fails, done = 0, 0
    while done < N:
        k = min(chunk, N - done)
        R = rng.integers(0, 2, size=(k, m), dtype=np.int64)
        S = R @ e_vec
        mu = rng.integers(0, 2, size=k, dtype=np.int64)
        fails += int(_fail_from_S(S, mu, q).sum())
        done += k
    return fails


def mc_end_to_end(n: int, m: int, q: int, e: Distribution, N: int, rng: np.random.Generator) -> int:
    """One full keygen + one encryption + decryption per trial."""
    sch = RegevScheme(n, m, q, e)
    fails = 0
    for _ in range(N):
        keys = sch.keygen(rng)
        mu = rng.integers(0, 2, size=1)
        u, v, _ = sch.encrypt(keys, mu, rng)
        fails += int(sch.decrypt(keys, u, v)[0] != mu[0])
    return fails
