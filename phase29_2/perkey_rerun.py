"""P29-02: rigorous bounds on P0 = P(DFR(e) = 0) for the 56 Phase-21 per-key configurations.

Mathematical algorithm (exact): DFR(e) depends only on n = histogram of |e_i| and T = sum e_i (Lemma 7).
  * class weight  P(n) = m!/prod n_k! * prod pi_k^{n_k}           -> exact integers over D^m (no lgamma/log/exp, no dropping)
  * zero test     DFR(e) = 0  <=>  no (T + D)/2, D in Dset(n), is a failing residue  -> exact integer bitsets
                  (failing residues from the second reference implementation REFERENCE_V2/ref2.py, not from src/)
  * P(T | n)      sign-count / 2^C: computed in float64 with np.convolve; rigorous relative error bound eps (IEEE-754
                  double, round to nearest, no underflow; each output of np.convolve is a sum, in some order, of the
                  exact products of its inputs).  For laws with one non-zero class (B_eff = 1) P(T | n) is exact.
Output: PERKEY_P0_CERTIFIED.csv, phase29_1/perkey_certify_summary.json."""
import json, math, sys, time
from fractions import Fraction as F
sys.path.insert(0, '.'); sys.path.insert(0, 'REFERENCE_V2'); sys.path.insert(0, 'phase21')
import numpy as np, pandas as pd
import ref2
from src import noise_distributions as nd
from src.noise_distributions import Distribution
import perkey_lib as PK
U = F(1, 2 ** 53)
def gamma(n): return n * U / (1 - n * U)

def fail_residues(q):
    """residues s mod q with f(s) > 0, from ref2's decoder (definition-level)."""
    h = q // 2
    return {s for s in range(q) if ref2.dec(s % q, q, ties=1) != 0 or ref2.dec((s + h) % q, q, ties=1) != 1}

def compositions(m, parts):
    if parts == 1: yield (m,); return
    for i in range(m + 1):
        for rest in compositions(m - i, parts - 1): yield (i,) + rest

def certify(e, m, q, check_float_mask=True):
    pi = PK.class_probs(e); active = [k for k in range(len(pi)) if pi[k] > 0]
    D = math.lcm(*[x.denominator for x in pi]); num = {k: pi[k].numerator * (D // pi[k].denominator) for k in active}
    bad = fail_residues(q)
    nonzero_classes = [k for k in active if k > 0]
    exact_signs = len(nonzero_classes) <= 1
    SCALE = 1200                                      # A accumulates W_n * s_n * 2^SCALE as an exact integer
    A = 0; A_tot = 0; eps_max = F(0); n_comp = 0; mask_mismatch = 0; fm = math.factorial(m)
    Aexact = 0                                        # exact numerator (only if exact_signs): sum W_n * zero_sign_count * 2^(m - C)
    f_float = np.array([float(x) for x in __import__('src.exact_probability', fromlist=['x']).failure_weights_mod_q(q)])
    for comp in compositions(m, len(active)):
        n = dict(zip(active, comp)); n_comp += 1
        Wn = fm
        for k, c in n.items():
            Wn //= math.factorial(c)
        # multinomial must be computed as m!/prod c! exactly: integer division chain is exact because each step divides
        for k, c in n.items(): Wn *= num[k] ** c
        L = sum(k * c for k, c in n.items()); C = sum(c for k, c in n.items() if k > 0)
        # Dset as bitset over [-L, L] with offset L
        ds = 1 << L                                    # {0}
        for k, c in n.items():
            if k == 0 or c == 0: continue
            new = 0
            for j in range(c + 1):                     # add k(c - 2j)
                sh = k * (c - 2 * j)
                new |= (ds << sh) if sh >= 0 else (ds >> -sh)
            ds = new
        # BadEven over v in [-2L, 2L] (offset 2L): v even and (v/2 mod q) failing
        badbits = 0
        for v in range(-2 * L, 2 * L + 1, 2):
            if (v // 2) % q in bad: badbits |= 1 << (v + 2 * L)
        # T nonzero  <=>  exists D in Dset: T + D in BadEven   (T, D in [-L, L])
        nz = 0; dd = ds; Dvals = []
        while dd:
            low = dd & -dd; Dvals.append(low.bit_length() - 1 - L); dd ^= low
        for Dv in Dvals:                               # T in BadEven - D, mapped to offset L
            sh = 2 * L + Dv - L                        # bit (v + 2L) -> bit (v - D + L)
            nz |= (badbits >> sh) if sh >= 0 else (badbits << -sh)
        zero_bits = ds & ~nz
        zeroT = [t for t in Dvals if (zero_bits >> (t + L)) & 1]
        # float sign law (as Phase 21) and rigorous error bound
        W = np.array([1.0]); eps = F(0); lenW = 1
        for k, c in n.items():
            if k == 0 or c == 0: continue
            b = np.array([math.comb(c, j) for j in range(c + 1)], float) / 2.0 ** c
            bs = np.zeros(2 * k * c + 1); bs[::2 * k] = b
            terms = min(lenW, c + 1)
            eps = (1 + eps) * (1 + U) * (1 + gamma(terms + 1)) - 1
            W = np.convolve(W, bs); lenW = len(W)
        # W index i <-> T = i - L
        if check_float_mask:
            idx = np.arange(-2 * L, 2 * L + 1)
            fv = np.where(idx % 2 == 0, f_float[(idx // 2) % q], 0.0)
            g = np.correlate(fv, W, mode='valid')
            fmask = set(int(i - L) for i in np.nonzero((g == 0) & (W > 0))[0])
            if fmask != set(zeroT): mask_mismatch += 1
        sz = float(W[[t + L for t in zeroT]].sum()) if zeroT else 0.0
        stot = float(W.sum())
        eps = (1 + eps) * (1 + gamma(max(len(zeroT), 1))) - 1
        eps_tot = (1 + eps) * (1 + gamma(lenW)) - 1
        eps_max = max(eps_max, eps_tot)
        a, b2 = sz.as_integer_ratio(); A += Wn * a * (1 << SCALE) // b2       # b2 power of 2 <= 2^1074: exact
        a, b2 = stot.as_integer_ratio(); A_tot += Wn * a * (1 << SCALE) // b2
        if exact_signs:
            k = nonzero_classes[0] if nonzero_classes else None
            if k is None: cnt = 1 if zeroT else 0; C = 0
            else:
                c = n[k]; cnt = sum(math.comb(c, j) for j in range(c + 1) if (k * (c - 2 * j)) in set(zeroT))
            Aexact += Wn * cnt * (1 << (m - C))
    den = F(D ** m) * (1 << SCALE)
    Pf = F(A) / den; Pt = F(A_tot) / den
    lo = Pf / (1 + eps_max); hi = min(F(1), Pf / (1 - eps_max))
    out = {"P0_lo": lo, "P0_hi": hi, "total_mass_lo": Pt / (1 + eps_max), "total_mass_hi": Pt / (1 - eps_max), "eps": eps_max,
           "compositions": n_comp, "float_mask_mismatches": mask_mismatch, "exact": None}
    if exact_signs: out["exact"] = F(Aexact, D ** m * 2 ** m)
    return out

def dyadic(x, bits, up):
    s = x * (1 << bits); v = s.numerator // s.denominator
    if up and v * s.denominator != s.numerator: v += 1
    return F(v, 1 << bits)

def log10F(x):
    if x == 0: return -math.inf
    return (math.log10(x.numerator) if x.numerator < 10**300 else len(str(x.numerator)) - 1 + math.log10(int(str(x.numerator)[:17]) / 1e16)) - \
           (math.log10(x.denominator) if x.denominator < 10**300 else len(str(x.denominator)) - 1 + math.log10(int(str(x.denominator)[:17]) / 1e16))

if __name__ == "__main__":
    sparse = Distribution("sparse{-2,0,2}", -2, (1, 0, 1, 0, 1), 3, params={"support": "{-2,0,2}"})
    laws = {"CBD(1)": nd.cbd(1), "CBD(2)": nd.cbd(2), "CBD(3)": nd.cbd(3), "U(1)": nd.uniform(1), "U(2)": nd.uniform(2), "sparse{-2,0,2}": sparse}
    pk = pd.read_csv('PER_KEY_EXACT_DISTRIBUTIONS.csv', float_precision='round_trip')
    rows = []; T0 = time.time()
    for r in pk.itertuples():
        t = time.time(); c = certify(laws[r.law], int(r.m), int(r.q))
        x = {"law": r.law, "m": int(r.m), "q": int(r.q), "rho": r.rho, "phase21_median": r.median,
             "P0_lo": float(dyadic(c["P0_lo"], 80, False)), "P0_hi": float(dyadic(c["P0_hi"], 80, True)),
             "P0_lo_exact_repr": str(dyadic(c["P0_lo"], 120, False)), "P0_hi_exact_repr": str(dyadic(c["P0_hi"], 120, True)),
             "rel_width_bound_eps": float(c["eps"]), "total_mass_contains_1": bool(c["total_mass_lo"] <= 1 <= c["total_mass_hi"]),
             "compositions": c["compositions"], "float_zero_mask_mismatches": c["float_mask_mismatches"],
             "P0_exact_available": c["exact"] is not None,
             "P0_exact_inside_bounds": (bool(c["P0_lo"] <= c["exact"] <= c["P0_hi"]) if c["exact"] is not None else None)}
        lo, hi = c["P0_lo"], c["P0_hi"]
        x["median_zero_certified"] = bool(lo >= F(1, 2)); x["median_positive_certified"] = bool(hi < F(1, 2))
        for K in (100, 1000, 10000):
            L = dyadic(lo, 200, False) ** K; H = dyadic(hi, 200, True) ** K
            x[f"K{K}_P_mean_zero_lo"] = float(L) if L > F(1, 10**300) else 0.0
            x[f"K{K}_P_mean_zero_hi"] = float(H) if H > F(1, 10**300) else 0.0
            x[f"K{K}_ge_0.99_certified"] = bool(L >= F(99, 100)); x[f"K{K}_lt_0.99_certified"] = bool(H < F(99, 100))
        x["seconds"] = round(time.time() - t, 1); rows.append(x); print(x["law"], x["m"], x["q"], x["P0_lo"], x["P0_hi"], x["float_zero_mask_mismatches"], x["seconds"], flush=True)
        pd.DataFrame(rows).to_csv('phase29_2/perkey_rerun.csv', index=False)
    X = pd.DataFrame(rows)
    S = {"configs": len(X), "median_zero_certified": int(X.median_zero_certified.sum()), "median_positive_certified": int(X.median_positive_certified.sum()),
         "median_undecided": int((~X.median_zero_certified & ~X.median_positive_certified).sum()),
         "phase21_median_zero": int((X.phase21_median == 0).sum()),
         "agreement_with_phase21_median": int(((X.phase21_median == 0) == X.median_zero_certified).sum()),
         "K1000_ge_0.99_certified": int(X["K1000_ge_0.99_certified"].sum()), "K1000_lt_0.99_certified": int(X["K1000_lt_0.99_certified"].sum()),
         "K1000_undecided": int((~X["K1000_ge_0.99_certified"] & ~X["K1000_lt_0.99_certified"]).sum()),
         "float_zero_mask_mismatches_total": int(X.float_zero_mask_mismatches.sum()),
         "exact_available": int(X.P0_exact_available.sum()), "exact_inside_bounds": int(X.P0_exact_inside_bounds.fillna(False).sum()),
         "all_total_mass_brackets_contain_1": bool(X.total_mass_contains_1.all()), "max_eps": float(X.rel_width_bound_eps.max()),
         "seconds": round(time.time() - T0, 1)}
    json.dump(S, open('phase29_2/perkey_rerun_summary.json', 'w'), indent=1); print(json.dumps(S, indent=1))
