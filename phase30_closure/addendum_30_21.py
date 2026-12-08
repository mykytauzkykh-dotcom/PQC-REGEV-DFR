"""Phase 30.21 addendum (Claude, independent of ChatGPT's verify_modular_t1_p0.py).

A. Theorem T1-M: for arbitrary integer keys (not reduced, |e_i| possibly > q), DFR(e) > 0 (literal decoder, all subsets, rho in (0,1))
   iff U >= L or V >= L_-, with U, V computed from the centred representatives (c = +h for e = h mod q, q even).
   Also: for |e_i| <= B <= h the unreduced criterion (Sigma+, Sigma-) agrees for every m (no m*B <= h).
B. Exact P0 = Pr[DFR(e) = 0] for all 56 rows of the archived PERKEY_P0_CERTIFIED.csv (read from the Phase 29.1 zip), by Corollary P0,
   compared with the archived EXACT rational bounds (P0_lo_exact_repr, P0_hi_exact_repr) and with ChatGPT's P0_EXACT_56.csv.
Writes phase30_closure/ADDENDUM_30_21_RESULTS.json and P0_EXACT_56_CLAUDE.csv. Usage:
    python3 addendum_30_21.py <MATHCRYPT_PQC_RESEARCH_PHASE29.1 zip> <ChatGPT P0_EXACT_56.csv>
"""
import csv, io, json, os, random, re, sys, zipfile
from fractions import Fraction as F
from itertools import product, combinations
from math import comb

HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, os.path.join(os.path.dirname(HERE), 'phase30'))
import bl_exact as X, bl_theorems as T


def centred(x, q):
    h = q // 2
    c = x % q
    if c > h:
        c -= q
    if q % 2 == 0 and c == -h:
        c = h
    return c


def positive_dfr(e, q):
    """True iff some subset sum s has f(s) > 0 (literal decoder); rho in (0,1) makes every subset have positive probability."""
    sums = {0}
    for x in e:
        sums |= {s + x for s in sums}
    return any(X.fail_weight(q, s) > 0 for s in sums)


def crit_T1M(e, q):
    c = [centred(x, q) for x in e]
    U = sum(v for v in c if v > 0); V = sum(-v for v in c if v < 0)
    return U >= T.L_of(q) or V >= T.L_minus(q)


def crit_raw(e, q):
    return sum(v for v in e if v > 0) >= T.L_of(q) or sum(-v for v in e if v < 0) >= T.L_minus(q)


def partA(rng):
    n = bad = 0; raw_n = raw_bad = 0; examples = []
    for q in range(4, 25):                       # exhaustive, entries in [-q-2, q+2] (beyond one period), m = 1..3
        rngv = range(-q - 2, q + 3)
        for m in (1, 2, 3):
            if m == 3 and q > 16:
                continue
            for e in product(rngv, repeat=m):
                d = positive_dfr(e, q); n += 1
                if d != crit_T1M(e, q):
                    bad += 1; examples.append(('T1M', q, e))
                if max(abs(x) for x in e) <= q // 2:
                    raw_n += 1
                    if d != crit_raw(e, q):
                        raw_bad += 1; examples.append(('raw', q, e))
    nr = 0
    for _ in range(20000):                       # random, larger m, arbitrary integers
        q = rng.randint(4, 80); m = rng.randint(1, 12)
        if rng.random() < 0.5:
            B = rng.randint(1, q // 2); e = tuple(rng.randint(-B, B) for _ in range(m))
        else:
            e = tuple(rng.randint(-3 * q, 3 * q) for _ in range(m))
        d = positive_dfr(e, q); nr += 1
        if d != crit_T1M(e, q):
            bad += 1; examples.append(('T1M-rand', q, e))
        if max(abs(x) for x in e) <= q // 2:
            raw_n += 1
            if d != crit_raw(e, q):
                raw_bad += 1; examples.append(('raw-rand', q, e))
    # the counterexample to the unreduced statement for B > h
    ce = dict(q=4, e=[4], dfr_positive=positive_dfr((4,), 4), raw_criterion=crit_raw((4,), 4), T1M=crit_T1M((4,), 4))
    return dict(exhaustive_and_random_keys=n + nr, exhaustive=n, random=nr, T1M_mismatches=bad,
                raw_criterion_keys_with_max_abs_le_h=raw_n, raw_mismatches=raw_bad, examples=[list(map(str, x)) for x in examples[:5]],
                counterexample_B_gt_h=ce)


def law(name):
    if name.startswith('CBD'): return X.cbd(int(re.findall(r'\d+', name)[0]))
    if name.startswith('U('): return X.uniform(int(re.findall(r'\d+', name)[0]))
    if name.startswith('sparse'): return {-2: F(1, 3), 0: F(1, 3), 2: F(1, 3)}   # phase29_1/perkey_certify.py l. 120
    raise ValueError(name)


def below_all(cond, m, thr):
    out, v = [], [F(0)] * thr
    v[0] = F(1); out.append(sum(v))
    for _ in range(m):
        w = [F(0)] * thr
        for s, ps in enumerate(v):
            if ps:
                for x, px in cond.items():
                    if s + x < thr:
                        w[s + x] += ps * px
        v = w; out.append(sum(v))
    return out


def P0_corollary(chi, m, q):
    """Corollary P0 with the reduced law (here |e| <= B <= h, so reduction only matters for e = -h, q even: not present)."""
    red = {}
    for v, p in chi.items():
        if p:
            c = centred(v, q); red[c] = red.get(c, 0) + p
    L, Lm = T.L_of(q), T.L_minus(q)
    pp = sum(p for v, p in red.items() if v > 0); pn = sum(p for v, p in red.items() if v < 0); p0 = red.get(0, F(0))
    a = below_all({v: p / pp for v, p in red.items() if v > 0}, m, L) if pp else [F(1)] * (m + 1)
    b = below_all({-v: p / pn for v, p in red.items() if v < 0}, m, Lm) if pn else [F(1)] * (m + 1)
    return sum(F(comb(m, i) * comb(m - i, j)) * pp ** i * pn ** j * p0 ** (m - i - j) * a[i] * b[j]
               for i in range(m + 1) for j in range(m + 1 - i))


def frac(sv):
    sv = sv.strip()
    return F(sv)


def partB(zip_path, gpt_csv):
    with zipfile.ZipFile(zip_path) as z:
        name = [n for n in z.namelist() if n.endswith('PERKEY_P0_CERTIFIED.csv')][0]
        raw = z.read(name)
    import hashlib
    rows = list(csv.DictReader(io.StringIO(raw.decode())))
    gpt = {(r['law'], int(r['m']), int(r['q'])): r for r in csv.DictReader(open(gpt_csv))}
    out = []
    for r in rows:
        chi = law(r['law']); m, q = int(r['m']), int(r['q']); B = X.bound(chi)
        P0 = P0_corollary(chi, m, q)
        lo = frac(r['P0_lo_exact_repr']); hi = frac(r['P0_hi_exact_repr'])
        g = gpt.get((r['law'], m, q))
        scope = 'mB<=h' if m * B <= q // 2 else 'mB>h'
        out.append(dict(law=r['law'], m=m, q=q, scope=scope, B_le_h=B <= q // 2,
                        p0_exact=f"{P0.numerator}/{P0.denominator}", p0_float=float(P0),
                        archived_lower_exact=str(lo), archived_upper_exact=str(hi),
                        inside_exact_bounds=bool(lo <= P0 <= hi),
                        equals_chatgpt=(F(g['p0_exact']) == P0) if g else None))
    with open(os.path.join(HERE, 'P0_EXACT_56_CLAUDE.csv'), 'w', newline='') as fh:
        w = csv.DictWriter(fh, fieldnames=list(out[0])); w.writeheader(); w.writerows(out)
    summ = dict(archive_member=name, member_sha256=hashlib.sha256(raw).hexdigest(), rows=len(out),
                inside=sum(o['inside_exact_bounds'] for o in out),
                mB_le_h=sum(o['scope'] == 'mB<=h' for o in out), mB_gt_h=sum(o['scope'] == 'mB>h' for o in out),
                mB_gt_h_ternary=sum(o['scope'] == 'mB>h' and o['law'] in ('CBD(1)', 'U(1)') for o in out),
                equal_to_chatgpt=sum(bool(o['equals_chatgpt']) for o in out), compared_with_chatgpt=sum(o['equals_chatgpt'] is not None for o in out),
                all_B_le_h=all(o['B_le_h'] for o in out))
    return summ


if __name__ == '__main__':
    rng = random.Random(3021)
    A = partA(rng); print('A', json.dumps(A), flush=True)
    Bres = partB(sys.argv[1], sys.argv[2]); print('B', json.dumps(Bres), flush=True)
    json.dump(dict(T1M=A, P0=Bres), open(os.path.join(HERE, 'ADDENDUM_30_21_RESULTS.json'), 'w'), indent=1)
    ok = A['T1M_mismatches'] == 0 and A['raw_mismatches'] == 0 and Bres['inside'] == Bres['rows'] and Bres['equal_to_chatgpt'] == Bres['rows'] \
        and A['counterexample_B_gt_h']['dfr_positive'] is False and A['counterexample_B_gt_h']['raw_criterion'] is True
    sys.exit(0 if ok else 1)
