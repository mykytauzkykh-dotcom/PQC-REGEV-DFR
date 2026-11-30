"""Run experiments E1-E10 and write write-once raw data to data/raw/.

Usage:  python3 -m experiments.run E1 [E2 ...]   |   python3 -m experiments.run all
Educational and research implementation. Not intended for production cryptographic use.
"""
from __future__ import annotations

import math
import sys
import time
import tracemalloc
from fractions import Fraction

import numpy as np

from src import analytical_bounds as ab
from src import exact_probability as ep
from src import lattice_geometry as lg
from src import lwe
from src import monte_carlo as mc
from src import noise_distributions as nd
from src import ntt as nttm
from src import polynomial_arithmetic as pa
from src import rare_event as rare
from src.modular_arithmetic import is_prime
from experiments.common import Timer, rng_for, write_raw

CAP = 20_000_000      # protocol v1.0 A3
PILOT = 10_000
FORCE = "--force" in sys.argv


def log10_of(x) -> float:
    if isinstance(x, Fraction):
        if x == 0:
            return float("-inf")
        return math.log10(x.numerator) - math.log10(x.denominator)
    return math.log10(x) if x > 0 else float("-inf")


def exact_or_float(e: nd.Distribution, m: int, q: int):
    """(value as Fraction or float, abs error bound, method label)."""
    if e.exact and m <= 512:
        return ep.dfr_exact(e, m, q), 0.0, "exact_rational"
    v, err = ep.dfr_float(e, m, q)
    return v, float(err), "float64_bounded"


def mc_plan(p: float) -> int:
    if p <= 0:
        return 0
    need = math.ceil(400 / p)
    return need if need <= CAP else 0


def run_mc(e, m, q, p, exp, *keys):
    pk = mc.mc_key_averaged(e, m, q, PILOT, rng_for(exp, *keys, 0))
    N = mc_plan(float(p))
    k = mc.mc_key_averaged(e, m, q, N, rng_for(exp, *keys, 1)) if N else None
    return pk, N, k


def dist_label(e):
    if e.name == "cbd":
        return f"CBD({e.params['eta']})"
    if e.name == "uniform":
        return f"U({e.params['a']})"
    if e.name == "dgauss":
        return f"DG({e.params['sigma']:.6g})"
    return f"RG({e.params['s']:.6g})"


def row_for(exp, e, m, q, val, err, method, extra=None):
    r = {"experiment": exp, "dist": e.name, "label": dist_label(e), "var_e": float(e.variance()),
         "kurt_e": float(e.kurtosis()), "B": e.bound, "m": m, "q": q, "M_star": lwe.perfect_correctness_bound(q),
         "dfr": float(val), "log10_dfr": log10_of(val), "abs_err_bound": err, "dfr_method": method}
    if isinstance(val, Fraction):
        r["dfr_exact_num_digits"] = len(str(val.numerator))
    else:
        r["dfr_exact_num_digits"] = ""
    if extra:
        r.update(extra)
    return r


# ----------------------------------------------------------------------------- E1
def E1():
    rows, q, m = [], 257, 256
    for eta in range(1, 9):
        for kind in ("cbd", "dgauss"):
            e = nd.cbd(eta) if kind == "cbd" else nd.discrete_gaussian(nd.solve_width_for_variance("dgauss", eta / 2))
            val, err, meth = exact_or_float(e, m, q)
            pk, N, k = run_mc(e, m, q, val, "E1", eta, kind == "dgauss")
            rows.append(row_for("E1", e, m, q, val, err, meth,
                                {"pilot_N": PILOT, "pilot_fail": pk, "mc_N": N, "mc_fail": "" if k is None else k}))
            print("E1", dist_label(e), f"{float(val):.4e}", pk, N, k, flush=True)
    write_raw("E1_noise_vs_dfr", rows, {"experiment": "E1", "fixed": {"q": q, "m": m},
                                        "description": "DFR vs noise level, CBD(eta) and variance-matched discrete Gaussian"}, FORCE)


# ----------------------------------------------------------------------------- E2
def E2():
    rows, q, e = [], 257, nd.cbd(2)
    ms = [8, 16, 24, 28, 30, 31, 32, 33, 34, 36, 40, 48, 64, 96, 128, 192, 256, 384, 512]
    for m in ms:
        val, err, meth = exact_or_float(e, m, q)
        pk, N, k = run_mc(e, m, q, val, "E2", m, 0)
        rows.append(row_for("E2", e, m, q, val, err, meth, {"grid": "m", "n": "", "pilot_N": PILOT, "pilot_fail": pk,
                                                            "mc_N": N, "mc_fail": "" if k is None else k}))
        print("E2 m", m, f"{float(val):.3e}", flush=True)
    for n in (8, 16, 32, 64, 128, 256):
        m = math.ceil(1.1 * (n + 1) * math.log2(q))
        val, err, meth = exact_or_float(e, m, q)
        pk, N, k = run_mc(e, m, q, val, "E2", m, n)
        rows.append(row_for("E2", e, m, q, val, err, meth, {"grid": "n", "n": n, "pilot_N": PILOT, "pilot_fail": pk,
                                                            "mc_N": N, "mc_fail": "" if k is None else k}))
        print("E2 n", n, m, f"{float(val):.3e}", flush=True)
    write_raw("E2_dimension_threshold", rows, {"experiment": "E2", "fixed": {"q": q, "chi": "CBD(2)"},
              "description": "DFR vs m (threshold crossing) and vs n with m=ceil(1.1(n+1)log2 q)"}, FORCE)


# ----------------------------------------------------------------------------- E3
QS = [97, 127, 193, 257, 389, 521, 769, 1031, 1543, 2053, 3079, 4093]


def E3():
    assert all(is_prime(x) for x in QS)
    rows, m = [], 256
    e = nd.cbd(4)
    for q in QS:                               # E3a: fixed absolute noise
        val, err, meth = exact_or_float(e, m, q)
        pk, N, k = run_mc(e, m, q, val, "E3", q, 0)
        rows.append(row_for("E3", e, m, q, val, err, meth, {"regime": "a_fixed_absolute_noise", "sdS_over_q": math.sqrt(m * 1.0) / q,
                                                            "pilot_N": PILOT, "pilot_fail": pk, "mc_N": N, "mc_fail": "" if k is None else k}))
        print("E3a", q, f"{float(val):.3e}", flush=True)
    write_raw("E3a_modulus_fixed_noise", rows, {"experiment": "E3a", "fixed": {"m": m, "chi": "CBD(4)"},
              "description": "DFR vs q with fixed absolute noise"}, FORCE)
    rows, c = [], 0.08
    for q in QS[3:]:                           # E3b: fixed sd(S)/q
        var_e = 2 * (c * q) ** 2 / m
        e = nd.discrete_gaussian(nd.solve_width_for_variance("dgauss", var_e))
        val, err = ep.dfr_float_fft(e, m, q)
        chk = ep.dfr_float(e, m, q)[0] if q <= 1031 else ""
        pk, N, k = run_mc(e, m, q, val, "E3", q, 1)
        rows.append(row_for("E3", e, m, q, val, err, "float64_fft_heuristic",
                            {"regime": "b_fixed_relative_noise", "sdS_over_q": c, "direct_path_check": chk,
                             "pilot_N": PILOT, "pilot_fail": pk, "mc_N": N, "mc_fail": "" if k is None else k}))
        print("E3b", q, f"{val:.4e}", chk, flush=True)
    write_raw("E3b_modulus_fixed_ratio", rows, {"experiment": "E3b", "fixed": {"m": m, "sdS_over_q": c, "chi": "discrete Gaussian"},
              "description": "DFR vs q with sd(S)/q fixed"}, FORCE)


# ----------------------------------------------------------------------------- E4
E4_GRID = {2: ([2], [4], [89, 113, 139, 167, 199, 241, 283, 331, 379, 409]),
           4: ([3], [8], [97, 131, 167, 199, 241, 283, 337, 397, 467, 571]),
           10: ([5], [20], [157, 199, 251, 313, 389, 467, 557, 661, 769, 907])}


def E4():
    rows, m = [], 128
    for var, (aa, ee, qs) in E4_GRID.items():
        dists = [nd.uniform(aa[0]), nd.cbd(ee[0]),
                 nd.discrete_gaussian(nd.solve_width_for_variance("dgauss", var)),
                 nd.rounded_gaussian(nd.solve_width_for_variance("rgauss", var))]
        for e in dists:
            assert abs(float(e.variance()) - var) < 1e-9
        for q in qs:
            assert is_prime(q)
            for e in dists:
                val, err, meth = exact_or_float(e, m, q)
                rows.append(row_for("E4", e, m, q, val, err, meth, {"var_target": var,
                                    "t_over_sd": (q // 4) / math.sqrt(m * var / 2)}))
        print("E4 var", var, "done", flush=True)
    write_raw("E4_distribution_comparison", rows, {"experiment": "E4", "fixed": {"m": m},
              "description": "Equal-variance comparison: uniform, CBD, discrete Gaussian, rounded Gaussian"}, FORCE)


# ----------------------------------------------------------------------------- E5
def _configs_for_E5():
    cfg = []
    for eta in range(1, 9):
        cfg.append(("E1", nd.cbd(eta), 256, 257))
        cfg.append(("E1", nd.discrete_gaussian(nd.solve_width_for_variance("dgauss", eta / 2)), 256, 257))
    for m in [16, 24, 28, 30, 31, 32, 33, 34, 36, 40, 48, 64, 96, 128, 192, 256, 384, 512]:
        cfg.append(("E2", nd.cbd(2), m, 257))
    for q in QS:
        cfg.append(("E3a", nd.cbd(4), 256, q))
    for var, (aa, ee, qs) in E4_GRID.items():
        for q in qs:
            cfg.append(("E4", nd.uniform(aa[0]), 128, q))
            cfg.append(("E4", nd.cbd(ee[0]), 128, q))
            cfg.append(("E4", nd.discrete_gaussian(nd.solve_width_for_variance("dgauss", var)), 128, q))
    return cfg


def E5():
    rows = []
    for src_exp, e, m, q in _configs_for_E5():
        val, err, meth = exact_or_float(e, m, q)
        r = row_for("E5", e, m, q, val, err, meth, {"source": src_exp,
                    "support_bound_mB": m * e.bound, "sdS": math.sqrt(m * float(e.variance()) / 2)})
        for method in ("normal", "normal_cc", "saddlepoint"):
            r[method] = ab.dfr_approx(method, e, m, q)
        for method in ("chernoff", "hoeffding"):
            r[method] = ab.dfr_bound(method, e, m, q)
        rows.append(r)
    print("E5 approximations:", len(rows), flush=True)
    write_raw("E5_exact_vs_approx", rows, {"experiment": "E5", "description": "Exact DFR vs normal, normal_cc, saddlepoint, Chernoff, Hoeffding"}, FORCE)
    # per-key distribution (H4)
    rows, q, m, K = [], 257, 256, 1000
    for eta in range(1, 9):
        rng = rng_for("E5", eta, 7)
        e = nd.cbd(eta)
        for key in range(K):
            ev = e.sample(m, rng)
            rows.append({"eta": eta, "key": key, "norm2_e": int((ev.astype(np.int64) ** 2).sum()),
                         "dfr_key": ep.dfr_fixed_key_float(ev, q)})
        print("E5 per-key eta", eta, flush=True)
    write_raw("E5_per_key", rows, {"experiment": "E5b", "fixed": {"q": q, "m": m, "K": K},
              "description": "Per-key DFR(e) for K random keys, CBD(eta)"}, FORCE)
    # exact cross-check of the per-key float DP and fixed-key MC on a few keys
    rows = []
    for eta in (4, 8):
        rng = rng_for("E5", eta, 8)
        for key in range(5):
            ev = nd.cbd(eta).sample(m, rng)
            exact = ep.dfr_fixed_key_exact(ev, q)
            fl = ep.dfr_fixed_key_float(ev, q)
            N = mc_plan(float(exact)) if float(exact) > 2e-4 else 0
            k = mc.mc_fixed_key(ev, q, N, rng) if N else ""
            rows.append({"eta": eta, "key": key, "dfr_exact": float(exact), "dfr_float": fl,
                         "rel_diff": abs(fl - float(exact)) / float(exact) if exact else 0.0, "mc_N": N, "mc_fail": k})
    write_raw("E5_per_key_checks", rows, {"experiment": "E5c", "description": "Per-key exact vs float DP vs fixed-key MC"}, FORCE)


# ----------------------------------------------------------------------------- E6
E6_CFG = [(2, 256, 257), (3, 256, 257), (4, 256, 257), (2, 192, 257), (2, 384, 257),
          (4, 256, 389), (4, 256, 521), (1, 256, 257)]


def E6():
    rows, R, M = [], 50, 100_000
    for ci, (eta, m, q) in enumerate(E6_CFG):
        e = nd.cbd(eta)
        exact = float(ep.dfr_exact(e, m, q))
        for rep in range(R):
            with Timer() as t:
                r = rare.is_estimate(e, m, q, M, rng_for("E6", ci, rep))
            lo, hi = r.estimate - 1.96 * r.std_error, r.estimate + 1.96 * r.std_error
            rows.append({"config": ci, "eta": eta, "m": m, "q": q, "exact": exact, "rep": rep, "M": M,
                         "theta": r.theta, "estimate": r.estimate, "std_error": r.std_error, "rel_error": r.rel_error,
                         "ess": r.ess, "covers": int(lo <= exact <= hi), "seconds": t.dt,
                         "per_sample_var_IS": r.std_error ** 2 * M, "per_sample_var_direct": exact * (1 - exact)})
        print("E6 cfg", ci, f"exact={exact:.3e}", flush=True)
    write_raw("E6_importance_sampling", rows, {"experiment": "E6", "R": R, "M": M,
              "description": "Mixture exponential-tilting IS vs exact; 50 replicates per configuration"}, FORCE)


# ----------------------------------------------------------------------------- E7
def E7():
    rows = []
    rng = rng_for("E7", 0)
    for name, B in lg.BASES.items():
        for sigma in (0.15, 0.3, 0.45):
            for i in range(300):
                c = rng.integers(-2, 3, 2)
                v = c @ B
                x = v + rng.normal(0, sigma, 2)
                p = lg.nearest_point(B, x)
                b = lg.babai_round(B, x)
                rows.append({"basis": name, "sigma": sigma, "i": i, "vx": v[0], "vy": v[1], "x": x[0], "y": x[1],
                             "nearest_correct": int(np.allclose(p, v)), "babai_correct": int(np.allclose(b, v))})
    write_raw("E7_lattice_geometry", rows, {"experiment": "E7", "description": "2-D illustration (not an exact model of the scheme)"}, FORCE)


# ----------------------------------------------------------------------------- E8
def E8():
    rows = []
    rng = rng_for("E8", 0)
    for n in (16, 32, 64, 128, 256, 512, 1024):
        q = 12289
        a = [int(x) for x in rng.integers(0, q, n)]
        b = [int(x) for x in rng.integers(0, q, n)]
        for method, f in (("schoolbook_negacyclic", lambda: pa.negacyclic_mul_schoolbook(a, b, q)),
                          ("ntt_negacyclic", lambda: nttm.negacyclic_mul_ntt(a, b, q)),
                          ("schoolbook_cyclic", lambda: pa.cyclic_mul_schoolbook(a, b, q)),
                          ("ntt_cyclic", lambda: nttm.cyclic_mul_ntt(a, b, q))):
            times = []
            for _ in range(3):
                t = time.perf_counter(); out = f(); times.append(time.perf_counter() - t)
            tracemalloc.start(); f(); _, peak = tracemalloc.get_traced_memory(); tracemalloc.stop()
            ref = pa.negacyclic_mul_schoolbook(a, b, q) if "negacyclic" in method else pa.cyclic_mul_schoolbook(a, b, q)
            rows.append({"n": n, "q": q, "method": method, "median_s": float(np.median(times)), "peak_bytes": peak,
                         "correct": int(out == ref)})
        print("E8 n", n, flush=True)
    a = [int(x) for x in rng.integers(0, 3329, 256)]
    b = [int(x) for x in rng.integers(0, 3329, 256)]
    for method, f in (("schoolbook_negacyclic", lambda: pa.negacyclic_mul_schoolbook(a, b, 3329)),
                      ("incomplete_ntt_3329", lambda: nttm.incomplete_mul(a, b))):
        times = []
        for _ in range(3):
            t = time.perf_counter(); out = f(); times.append(time.perf_counter() - t)
        tracemalloc.start(); f(); _, peak = tracemalloc.get_traced_memory(); tracemalloc.stop()
        rows.append({"n": 256, "q": 3329, "method": method, "median_s": float(np.median(times)), "peak_bytes": peak,
                     "correct": int(out == pa.negacyclic_mul_schoolbook(a, b, 3329))})
    write_raw("E8_ntt_benchmark", rows, {"experiment": "E8", "note": "pure Python; only ratios/scaling are meaningful"}, FORCE)


# ----------------------------------------------------------------------------- E9
def E9():
    rows = []
    for k, N, eta in ((1, 16, 2), (2, 16, 2), (3, 16, 2), (2, 32, 2), (2, 64, 2), (2, 64, 3)):
        sch = lwe.ToyModuleLWE(N, k, 3329, nd.cbd(eta))
        rng = rng_for("E9", k, N, eta)
        noise, fails, T = [], 0, 200
        for _ in range(T):
            key = sch.keygen(rng)
            bits = rng.integers(0, 2, N)
            u, v, aux = sch.encrypt(key, bits, rng)
            dec = sch.decrypt(key, u, v)
            fails += int((dec != bits).sum())
            w = v.copy()
            for j in range(k):
                w = (w - np.array(pa.negacyclic_mul_schoolbook(list(key["s"][j]), list(u[j]), 3329))) % 3329
            w = (w - bits * (3329 // 2)) % 3329
            noise.extend([x - 3329 if x > 1664 else x for x in w])
        s2 = eta / 2
        rows.append({"k": k, "N": N, "eta": eta, "trials": T, "coeffs": len(noise), "bit_failures": fails,
                     "noise_var_empirical": float(np.var(noise)), "noise_var_predicted": s2 + 2 * k * N * s2 * s2,
                     "max_abs_noise": int(np.max(np.abs(noise))), "decision_margin": 3329 // 4})
        print("E9", k, N, eta, fails, flush=True)
    write_raw("E9_module_lwe_demo", rows, {"experiment": "E9", "note": "educational toy Module-LWE; NOT ML-KEM"}, FORCE)


# ----------------------------------------------------------------------------- E10
def E10():
    rows = []
    q, m = 257, 256
    for eta in (6, 7, 8):                              # (a) independent seeds
        e = nd.cbd(eta); exact = float(ep.dfr_exact(e, m, q))
        for seed in range(3):
            N = mc_plan(exact)
            k = mc.mc_key_averaged(e, m, q, N, rng_for("E10", eta, seed, 100))
            rows.append({"check": "independent_seeds", "config": f"CBD({eta}),m={m},q={q}", "exact": exact,
                         "N": N, "fail": k, "estimate": k / N, "seed_index": seed})
    e = nd.cbd(8); exact = float(ep.dfr_exact(e, m, q))
    for N in (10_000, 100_000, 1_000_000):               # (b) sample sizes
        k = mc.mc_key_averaged(e, m, q, N, rng_for("E10", 8, N % 997, 200))
        rows.append({"check": "sample_size", "config": f"CBD(8),m={m},q={q}", "exact": exact, "N": N, "fail": k,
                     "estimate": k / N, "seed_index": 0})
    N = 20_000                                            # (c) alternative implementation: full scheme
    k = mc.mc_end_to_end(32, m, q, e, N, rng_for("E10", 9, 0, 300))
    rows.append({"check": "end_to_end_numpy_n32", "config": f"CBD(8),n=32,m={m},q={q}", "exact": exact, "N": N,
                 "fail": k, "estimate": k / N, "seed_index": 0})
    from reference.brute_force import regev_pure     # (d) pure-python reference scheme
    e3 = nd.cbd(3); ex3 = float(ep.dfr_exact(e3, 64, 61))
    rng = rng_for("E10", 3, 0, 400)
    fails, N = 0, 4000
    for t in range(N):
        enc, dec, _ = regev_pure(8, 64, 61, lambda r: sum(r.randrange(2) for _ in range(6)) - 3, seed=int(rng.integers(2**62)))
        mu = t % 2
        fails += int(dec(*enc(mu)) != mu)
    rows.append({"check": "pure_python_reference", "config": "CBD(3),n=8,m=64,q=61", "exact": ex3, "N": N,
                 "fail": fails, "estimate": fails / N, "seed_index": 0})
    for qq in (256, 257, 258, 259):                       # (e) boundary / parity
        M = lwe.perfect_correctness_bound(qq)
        for mm in (M // 2, M // 2 + 1):
            ex = ep.dfr_exact(nd.cbd(2), mm, qq)
            rows.append({"check": "threshold_parity", "config": f"CBD(2),m={mm},q={qq},M*={M}", "exact": float(ex),
                         "N": "", "fail": "", "estimate": "", "seed_index": ""})
    write_raw("E10_robustness", rows, {"experiment": "E10", "description": "seeds, sample sizes, alternative implementations, boundary cases"}, FORCE)


ALL = {"E1": E1, "E2": E2, "E3": E3, "E4": E4, "E5": E5, "E6": E6, "E7": E7, "E8": E8, "E9": E9, "E10": E10}

if __name__ == "__main__":
    targets = [a for a in sys.argv[1:] if not a.startswith("--")]
    if targets == ["all"]:
        targets = list(ALL)
    for t in targets:
        t0 = time.time()
        ALL[t]()
        print(f"== {t} finished in {time.time()-t0:.1f} s", flush=True)
