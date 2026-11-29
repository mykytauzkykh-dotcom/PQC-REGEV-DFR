"""Phase 0 feasibility pilot: timing only. NOT a research experiment.
Educational and research implementation. Not intended for production cryptographic use."""
import time, json, platform, sys
from fractions import Fraction
import numpy as np

out = {"python": sys.version, "numpy": np.__version__, "platform": platform.platform()}
rng = np.random.default_rng(20261129)  # research PRNG, NOT cryptographically secure

# 1) Monte Carlo throughput: Regev-style accumulated noise e^T r, CBD(eta) errors, key-averaged
def cbd(eta, size):
    return rng.binomial(2*eta, 0.5, size=size) - eta
for m in (64, 256, 1024):
    N = 200_000
    t = time.perf_counter()
    done = 0
    while done < N:
        k = min(20_000, N - done)
        e = cbd(2, (k, m)); r = rng.integers(0, 2, (k, m), dtype=np.int8)
        s = (e * r).sum(axis=1); done += k
    dt = time.perf_counter() - t
    out[f"mc_trials_per_sec_m{m}"] = N/dt

# 2) Full end-to-end toy Regev encryption throughput (fixed key, q=4093, n=32, m=256)
n, m, q = 32, 256, 4093
A = rng.integers(0, q, (m, n)); s = rng.integers(0, q, n); e = cbd(2, m); b = (A @ s + e) % q
N = 50_000; t = time.perf_counter(); fails = 0
for _ in range(N // 1000):
    R = rng.integers(0, 2, (1000, m)); mu = rng.integers(0, 2, 1000)
    u = (R @ A) % q; v = (R @ b + mu * (q // 2)) % q
    d = (v - u @ s) % q
    mu_hat = ((d > q // 4) & (d < 3 * q // 4)).astype(int)  # exact rounding region defined in Phase 3
    fails += int((mu_hat != mu).sum())
out["toy_regev_encdec_per_sec"] = N / (time.perf_counter() - t)

# 3) Exact distribution of sum_{i<=m} r_i e_i (key-averaged) via integer convolution
def exact_counts(eta, m):
    # single term r*e: weight 2^(2eta+1) common denominator, integer counts
    base = {}
    from math import comb
    for k in range(2*eta+1):
        base[k-eta] = base.get(k-eta, 0) + comb(2*eta, k)      # r=1
    base[0] = base.get(0, 0) + 2**(2*eta)                       # r=0
    lo = -eta; vec = [base.get(x, 0) for x in range(-eta, eta+1)]
    dist = [1]; dlo = 0
    for _ in range(m):
        new = [0]*(len(dist)+len(vec)-1)
        for i, a in enumerate(dist):
            if a:
                for j, c in enumerate(vec):
                    new[i+j] += a*c
        dist = new; dlo += lo
    return dlo, dist, (2**(2*eta+1))**m
for mm in (64, 256, 512):
    t = time.perf_counter(); lo, dist, den = exact_counts(2, mm)
    out[f"exact_conv_seconds_m{mm}"] = time.perf_counter() - t
    out[f"exact_conv_support_m{mm}"] = len(dist)
# sanity: exact tail at threshold for m=256, q=4093 (|x| >= q/4 region approximated here, refined in Phase 3)
lo, dist, den = exact_counts(2, 256)
tail = sum(c for i, c in enumerate(dist) if abs(lo+i) > 4093//4)
out["exact_tail_m256_q4093_float"] = float(Fraction(tail, den))

# 4) NTT vs schoolbook, negacyclic, n=256, q=7681 (has 512th roots of unity); pure Python
q2, N2 = 7681, 256
def find_psi(q, n):
    for g in range(2, q):
        psi = pow(g, (q-1)//(2*n), q)
        if pow(psi, n, q) == q-1: return psi
psi = find_psi(q2, N2)
def schoolbook(a, b):
    c = [0]*N2
    for i in range(N2):
        for j in range(N2):
            k = i+j
            if k < N2: c[k] = (c[k] + a[i]*b[j]) % q2
            else: c[k-N2] = (c[k-N2] - a[i]*b[j]) % q2
    return c
def ntt(a, w):
    a = a[:]; n = len(a); j = 0
    for i in range(1, n):
        bit = n >> 1
        while j & bit: j ^= bit; bit >>= 1
        j |= bit
        if i < j: a[i], a[j] = a[j], a[i]
    L = 2
    while L <= n:
        wl = pow(w, n//L, q2)
        for st in range(0, n, L):
            x = 1
            for k in range(L//2):
                u = a[st+k]; v = a[st+k+L//2]*x % q2
                a[st+k] = (u+v) % q2; a[st+k+L//2] = (u-v) % q2; x = x*wl % q2
        L <<= 1
    return a
def negacyclic_ntt_mul(a, b):
    omega = psi*psi % q2; pw = [pow(psi, i, q2) for i in range(N2)]
    A_ = ntt([a[i]*pw[i] % q2 for i in range(N2)], omega); B_ = ntt([b[i]*pw[i] % q2 for i in range(N2)], omega)
    C = ntt([x*y % q2 for x, y in zip(A_, B_)], pow(omega, q2-2, q2))
    ninv = pow(N2, q2-2, q2); pinv = pow(psi, q2-2, q2)
    return [C[i]*ninv % q2 * pow(pinv, i, q2) % q2 for i in range(N2)]
a = [int(x) for x in rng.integers(0, q2, N2)]; b2 = [int(x) for x in rng.integers(0, q2, N2)]
t = time.perf_counter(); c1 = schoolbook(a, b2); out["schoolbook_n256_seconds"] = time.perf_counter()-t
t = time.perf_counter(); c2 = negacyclic_ntt_mul(a, b2); out["ntt_n256_seconds"] = time.perf_counter()-t
out["ntt_matches_schoolbook"] = c1 == c2
print(json.dumps(out, indent=2))
json.dump(out, open("pilot_benchmark_results.json", "w"), indent=2)
