"""Phase 30.21 addendum: same computation as certify_independent.py, but the CSV stores the RAW exact values
(exact DFR numerator/denominator; Arb endpoints as exact dyadic mantissa/exponent and as exact fractions; archived endpoints as
float.hex and exact fractions) and the comparison verdicts are recomputed from those exact strings. Writes
CERTIFICATE_COMPARISON_RAW.csv and CERTIFICATE_COMPARISON_RAW_SUMMARY.json (the closure files are kept unchanged).

Original description: Phase 30 closure (C02, C05): independent recomputation of the 180 Phase 29.2 recertification configurations.

* 100 exact-rational rows: exact integer computation by Kronecker substitution (gmpy2 big integers), the literal
  decoder (phase30/bl_exact.fail_weight); the exact DFR is compared with the archived outward binary64 endpoints.
* 80 interval rows: rigorous ball arithmetic with Arb (python-flint): Gaussian weights/erfc as Arb balls, rigorous
  truncation tail bounds, cyclic (mod q) polynomial powering, enclosure [lo, hi] of the DFR of the law on all of Z.
  The enclosure is compared with the archived interval [stored_lower, stored_upper].

Independent of src/certified.py and src/rigorous_interval.py (no import). The only repository input is
phase30_closure/interval_params.json (width parameters recovered from the raw data by the original selection rule).
The 595 obsolete records of earlier phases are not read.

Usage: python3 phase30_closure/certify_independent.py  -> phase30_closure/CERTIFICATE_COMPARISON.csv (+ .json summary)
"""
import csv, json, math, os, sys, time
from fractions import Fraction as F
from math import comb
import gmpy2
from gmpy2 import mpz
import flint
from flint import arb, arb_poly, ctx

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(HERE)
sys.path.insert(0, os.path.join(ROOT, 'phase30'))
from bl_exact import fail_weight  # literal decoder (Phase 30), not the certification code

ARCH = os.path.join(ROOT, 'phase29_2', 'recert', 'CERTIFIED_DFR_RESULTS.json')


# ------------------------------------------------------------------ exact laws (integer weights, common denominator)
def exact_weights(label):
    import re
    n = int(re.search(r'\d+', label)[0])
    if label.startswith('CBD'):
        return n, [comb(2 * n, i) for i in range(2 * n + 1)]
    if label.startswith('U'):
        return n, [1] * (2 * n + 1)
    raise ValueError(label)


def exact_dfr(label, m, q):
    """Exact DFR as a Fraction. Per-term law of X = r e with r ~ Bernoulli(1/2): weights 2w offset, plus D at 0."""
    B, w = exact_weights(label)
    D = sum(w)
    x = [v for v in w]            # weight of r=1, e=k  (index k+B)
    x[B] += D                     # r=0 contributes D at value 0 (common denominator 2D)
    den = 2 * D
    bits = m * den.bit_length() + 2
    P = mpz(0)
    for v in reversed(x):
        P = (P << bits) + v
    Pm = P ** m
    mask = (mpz(1) << bits) - 1
    num = mpz(0)
    for j in range(2 * B * m + 1):
        c = (Pm >> (j * bits)) & mask
        if c:
            twof = 2 * fail_weight(q, j - B * m)      # 2 f(s) in {0, 1, 2}
            assert twof.denominator == 1
            num += c * int(twof)
    return F(int(num), 2 * int(mpz(den) ** m))        # DFR = sum f(s) c_s / den^m


# ------------------------------------------------------------------ Arb route for Gaussian laws
def A(fr):
    """Exact Fraction -> Arb ball (numerator and denominator are exact integers)."""
    fr = F(fr)
    return arb(fr.numerator) / fr.denominator


def cyc_mul(a, b, q):
    c = (arb_poly(a) * arb_poly(b)).coeffs()
    out = [arb(0)] * q
    for i, v in enumerate(c):
        out[i % q] += v
    return out


def cyc_pow(a, m, q):
    res = None
    base = a
    while m:
        if m & 1:
            res = base if res is None else cyc_mul(res, base, q)
        m >>= 1
        if m:
            base = cyc_mul(base, base, q)
    return res


def gaussian_term_law(kind, width_hex, m, q, target_log10):
    """Return (cyclic law of X mod q as Arb balls, eps_out upper bound as Arb, T)."""
    w = arb(float.fromhex(width_hex))   # exact binary64 value
    # truncation so that m * eps_out <= 10^(target_log10 - 30)
    need = (30 - target_log10) * math.log(10) + math.log(m) + 5
    T = int(math.ceil(float(float.fromhex(width_hex)) * math.sqrt(2 * need))) + 2
    p = {}
    if kind == 'dgauss':
        two_s2 = 2 * w * w
        wk = {k: (-(arb(k * k)) / two_s2).exp() for k in range(0, T + 1)}
        S = wk[0] + 2 * sum((wk[k] for k in range(1, T + 1)), arb(0))
        t = arb(T + 1)
        tail = 2 * (-(t * t) / two_s2).exp() / (1 - (-(t) / (w * w)).exp())   # one-sided geometric bound, times 2
        Z = S.union(S + tail)
        for k in range(-T, T + 1):
            p[k] = wk[abs(k)] / Z
        eps = tail / S                                                              # outside mass <= tail / S
    elif kind == 'rgauss':
        c = w * arb(2).sqrt()
        def tailmass(x):           # P(Y >= x) for Y ~ N(0, s^2), x >= 0
            return (x / c).erfc() / 2
        for k in range(-T, T + 1):
            a = abs(k)
            p[k] = 1 - 2 * tailmass(A(F(1, 2))) if a == 0 else tailmass(arb(a) - A(F(1, 2))) - tailmass(arb(a) + A(F(1, 2)))
        eps = 2 * tailmass(arb(T) + A(F(1, 2)))
    else:
        raise ValueError(kind)
    law = [arb(0)] * q
    for k, v in p.items():
        law[k % q] += v / 2
    law[0] += A(F(1, 2))     # r = 0
    return law, eps, T


def arb_dfr(kind, width_hex, m, q, stored_lower):
    target = math.log10(stored_lower) if stored_lower > 0 else -300
    ctx.prec = max(256, int((30 - target) * 3.33) + 128)
    law, eps, T = gaussian_term_law(kind, width_hex, m, q, target)
    Sm = cyc_pow(law, m, q)
    dfr = arb(0)
    for s in range(q):
        fw = fail_weight(q, s)
        if fw:
            dfr += Sm[s] * A(fw)
    lo = dfr.lower()
    hi = (dfr + m * eps).upper()
    return lo, hi, T, ctx.prec


def arb_dfr_exact_law(label, m, q, stored_lower):
    """Interval-certified exact laws (CBD(2) rows): Arb route with exact rational inputs (no truncation)."""
    target = math.log10(stored_lower) if stored_lower > 0 else -300
    ctx.prec = max(256, int((30 - target) * 3.33) + 128)
    B, w = exact_weights(label)
    D = sum(w)
    law = [arb(0)] * q
    for i, v in enumerate(w):
        law[(i - B) % q] += A(F(v, 2 * D))
    law[0] += A(F(1, 2))
    Sm = cyc_pow(law, m, q)
    dfr = sum((Sm[s] * A(fail_weight(q, s)) for s in range(q) if fail_weight(q, s)), arb(0))
    return dfr.lower(), dfr.upper(), 0, ctx.prec


def frac_of_arb_endpoint(x):
    """Exact Fraction of an Arb endpoint (an exact dyadic number)."""
    man, exp = x.man_exp()
    return F(int(man)) * (F(2) ** int(exp))


def main(limit=None):
    t0 = time.time()
    arch = json.load(open(ARCH))['configurations']
    assert len(arch) == 180
    params = {(r['label'], r['m'], r['q']): r for r in json.load(open(os.path.join(HERE, 'interval_params.json')))}
    rows = []
    for i, r in enumerate(arch[:limit] if limit else arch):
        t = time.time()
        lo_s, hi_s = F(r['cert_lower_float_down']), F(r['cert_upper_float_up'])
        row = dict(label=r['label'], m=r['m'], q=r['q'], archived_status=r['status'],
                   stored_lower=float(lo_s), stored_upper=float(hi_s),
                   stored_lower_hex=float(r['cert_lower_float_down']).hex(), stored_upper_hex=float(r['cert_upper_float_up']).hex(),
                   stored_lower_exact=f"{lo_s.numerator}/{lo_s.denominator}", stored_upper_exact=f"{hi_s.numerator}/{hi_s.denominator}")
        if r['status'] == 'exact_rational':
            x = exact_dfr(r['label'], r['m'], r['q'])
            row.update(method='exact integer (gmpy2 Kronecker)', ind_lower=float(x), ind_upper=float(x),
                       exact_numerator=str(x.numerator), exact_denominator=str(x.denominator),
                       recheck_from_strings=bool(F(row['stored_lower_exact']) <= F(int(str(x.numerator)), int(str(x.denominator))) <= F(row['stored_upper_exact'])),
                       exact_value_bits=f"{x.numerator.bit_length()}/{x.denominator.bit_length()}",
                       contained_in_stored=bool(lo_s <= x <= hi_s), overlap=bool(lo_s <= x <= hi_s), independent_inside_stored=bool(lo_s <= x <= hi_s))
        else:
            p = params[(r['label'], r['m'], r['q'])]
            if p['kind'] in ('dgauss', 'rgauss'):
                lo, hi, T, prec = arb_dfr(p['kind'], p['width_hex'], r['m'], r['q'], r['cert_lower_float_down'])
                row['width_hex'] = p['width_hex']
            else:
                lo, hi, T, prec = arb_dfr_exact_law(r['label'], r['m'], r['q'], r['cert_lower_float_down'])
            L, H = frac_of_arb_endpoint(lo), frac_of_arb_endpoint(hi)
            (ml, el), (mh, eh) = lo.man_exp(), hi.man_exp()
            row.update(arb_lower_man_hex=hex(int(ml)), arb_lower_exp=int(el), arb_upper_man_hex=hex(int(mh)), arb_upper_exp=int(eh),
                       arb_lower_exact=f"{L.numerator}/{L.denominator}", arb_upper_exact=f"{H.numerator}/{H.denominator}")
            Ls = F(int(row['arb_lower_man_hex'], 16)) * F(2) ** row['arb_lower_exp']; Hs = F(int(row['arb_upper_man_hex'], 16)) * F(2) ** row['arb_upper_exp']
            row['recheck_from_strings'] = bool(Ls == L and Hs == H and F(row['stored_lower_exact']) <= Ls and Hs <= F(row['stored_upper_exact']))
            row.update(method=f'Arb ball (python-flint {flint.__version__}), prec={prec}, T={T}',
                       ind_lower=float(L), ind_upper=float(H), overlap=bool(L <= hi_s and lo_s <= H),
                       independent_inside_stored=bool(lo_s <= L and H <= hi_s),
                       stored_inside_independent=bool(L <= lo_s and hi_s <= H),
                       rel_width_independent=float((H - L) / L) if L > 0 else None)
        row['seconds'] = round(time.time() - t, 2)
        rows.append(row)
        print(i, row['label'], row['m'], row['q'], row['archived_status'], row.get('overlap'), row.get('independent_inside_stored'), row['seconds'], flush=True)
    keys = sorted({k for r in rows for k in r})
    with open(os.path.join(HERE, 'CERTIFICATE_COMPARISON_RAW.csv'), 'w', newline='') as fh:
        wr = csv.DictWriter(fh, fieldnames=keys); wr.writeheader(); wr.writerows(rows)
    ex = [r for r in rows if r['archived_status'] == 'exact_rational']
    iv = [r for r in rows if r['archived_status'] != 'exact_rational']
    summ = dict(configurations=len(rows), exact_rows=len(ex), exact_inside_stored=sum(r['contained_in_stored'] for r in ex),
                interval_rows=len(iv), interval_overlap=sum(r['overlap'] for r in iv),
                interval_independent_inside_stored=sum(r['independent_inside_stored'] for r in iv),
                interval_stored_inside_independent=sum(r.get('stored_inside_independent', False) for r in iv),
                recheck_from_strings_all=all(r['recheck_from_strings'] for r in rows),
                max_rel_width_independent=max((r['rel_width_independent'] for r in iv if r['rel_width_independent'] is not None), default=None),
                versions=dict(python=sys.version.split()[0], gmpy2=gmpy2.version(), mpfr=gmpy2.mpfr_version(), flint=flint.__version__),
                seconds=round(time.time() - t0, 1),
                scope='180 Phase 29.2 recertification configurations only; 595 obsolete records excluded; Arb is trusted runtime (not formally verified)')
    json.dump(summ, open(os.path.join(HERE, 'CERTIFICATE_COMPARISON_RAW_SUMMARY.json'), 'w'), indent=1)
    print(json.dumps(summ, indent=1))
    return 0 if (summ['exact_inside_stored'] == len(ex) and summ['interval_overlap'] == len(iv)) else 1


if __name__ == '__main__':
    sys.exit(main(int(sys.argv[1]) if len(sys.argv) > 1 else None))
