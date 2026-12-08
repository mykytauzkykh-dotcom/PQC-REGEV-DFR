"""Phase 30.22 Gate D — TEST ONLY numerical verification of exact P0 (integers / Fractions only, no floats in comparisons).

Usage: python3 p0_gate_d.py <repo root> <out dir>
Inputs (provenance recorded with SHA-256 in the output JSON):
  expert_review_phase29_1/data/PERKEY_P0_CERTIFIED.csv   archived 56 rows with exact rational bounds P0_lo/hi_exact_repr
  phase30_closure/P0_EXACT_56_CLAUDE.csv                 Phase 30.21 exact values (Claude)
  phase30_closure/third_party/P0_EXACT_56.csv             Phase 30.21 exact values (ChatGPT)
Laws (integer weights, common denominator W): CBD(eta): C(2eta, eta+k), W = 4^eta; U(B): 1 each, W = 2B+1;
sparse{-2,0,2}: 1 each, W = 3 (as in phase30_closure/addendum_30_21.py, law()).
Method G: the Lean-formalised object, Σ_{u<L, v<L-} [X^u Y^v] G^m with G = Σ w X^{u(x)} Y^{v(x)}, by a truncated 2-D DP
          (numpy object arrays of Python ints).
Method C: the binomial form of Corollary 7 (rev. 3), with 1-D truncated powers; written independently of Method G.
Small domains: direct enumeration of all keys and all selector masks with the literal decoder.
"""
import csv, hashlib, json, os, sys, time
from fractions import Fraction as F
from itertools import product
from math import comb
import numpy as np

ROOT, OUT = sys.argv[1], sys.argv[2]
os.makedirs(OUT, exist_ok=True)


def sha(p):
    return hashlib.sha256(open(p, 'rb').read()).hexdigest()


# ---------------------------------------------------------------- literal model (independent of the Lean sources)
def cyc(q, x):
    r = x % q
    return min(r, q - r)


def dec(q, d):
    return 0 if cyc(q, d) < cyc(q, d - q // 2) else 1


def f2(q, s):
    return (dec(q, s) != 0) + (dec(q, s + q // 2) != 1)


def L_of(q):
    return (q - 2) // 4 + 1


def Lm_of(q):
    return L_of(q) + (1 if q % 4 == 1 else 0)


def cent(q, x):
    r = x % q
    return r if r <= q // 2 else r - q


def uv(q, x):
    c = cent(q, x)
    return max(c, 0), max(-c, 0)


# ---------------------------------------------------------------- laws
def law_atoms(name):
    if name.startswith('CBD('):
        eta = int(name[4:-1]); return [(comb(2 * eta, eta + k), k) for k in range(-eta, eta + 1)]
    if name.startswith('U('):
        B = int(name[2:-1]); return [(1, k) for k in range(-B, B + 1)]
    if name.startswith('sparse'):
        return [(1, -2), (1, 0), (1, 2)]
    raise ValueError(name)


# ---------------------------------------------------------------- Method G: truncated 2-D DP of G^m
def p0num_G(q, atoms, m):
    A, B = L_of(q), Lm_of(q)
    inc = {}
    for w, x in atoms:
        u, v = uv(q, x)
        inc[(u, v)] = inc.get((u, v), 0) + w
    st = np.zeros((A, B), dtype=object); st[:, :] = 0; st[0, 0] = 1
    for _ in range(m):
        new = np.zeros((A, B), dtype=object); new[:, :] = 0
        for (u, v), w in inc.items():
            if w == 0 or u >= A or v >= B:
                continue                     # transitions leaving the rectangle never come back (u, v >= 0)
            new[u:, v:] += w * st[:A - u, :B - v]
        st = new
    return int(st.sum())


# ---------------------------------------------------------------- Method C: Corollary 7 binomial form
def trunc_power_sums(poly, thr, m):
    """[sum_{k<thr} [z^k] P(z)^i for i = 0..m] with P given as {exponent>0: weight}."""
    out, cur = [], [0] * thr
    cur[0] = 1; out.append(sum(cur))
    for _ in range(m):
        nxt = [0] * thr
        for s, c in enumerate(cur):
            if c:
                for k, w in poly.items():
                    if s + k < thr:
                        nxt[s + k] += c * w
        cur = nxt; out.append(sum(cur))
    return out


def p0num_C(q, atoms, m):
    w0, Apos, Cneg = 0, {}, {}
    for w, x in atoms:
        c = cent(q, x)
        if c == 0: w0 += w
        elif c > 0: Apos[c] = Apos.get(c, 0) + w
        else: Cneg[-c] = Cneg.get(-c, 0) + w
    a = trunc_power_sums(Apos, L_of(q), m)
    b = trunc_power_sums(Cneg, Lm_of(q), m)
    return sum(comb(m, i) * comb(m - i, j) * a[i] * b[j] * w0 ** (m - i - j)
               for i in range(m + 1) for j in range(m + 1 - i))


# ---------------------------------------------------------------- direct enumeration (small domains)
def dfrnum(q, e, a, b):
    tot = 0
    for msk in product((0, 1), repeat=len(e)):
        w = 1
        for t in msk:
            w *= a if t else (b - a)
        tot += w * f2(q, sum(x for x, t in zip(e, msk) if t))
    return tot


def p0num_direct(q, atoms, m, a, b):
    tot = 0
    for combo in product(atoms, repeat=m):
        w = 1
        for wi, _ in combo:
            w *= wi
        if w and dfrnum(q, [x for _, x in combo], a, b) == 0:
            tot += w
        elif w == 0:
            pass                              # zero-weight keys contribute 0 either way
    return tot


def small_domain():
    laws = {'CBD(1)': law_atoms('CBD(1)'), 'CBD(2)': law_atoms('CBD(2)'), 'U(1)': law_atoms('U(1)'), 'U(2)': law_atoms('U(2)'),
            'sparse': law_atoms('sparse'),
            'dup+zero': [(2, 1), (3, 1), (0, 5), (1, 0), (4, -1)],
            'wide': [(1, -9), (2, 7), (1, 13), (3, 0), (1, -4)],
            'ties': [(1, 2), (1, -2), (1, 3), (1, -3), (1, 0)],
            'asym': [(5, 1), (1, -3), (2, 0)]}
    n = bad = 0; examples = []
    for name, atoms in laws.items():
        for q in range(4, 13):
            for m in range(0, 5):
                if len(atoms) ** m * 2 ** m > 400000:
                    continue
                g, c = p0num_G(q, atoms, m), p0num_C(q, atoms, m)
                W = sum(w for w, _ in atoms)
                for a, b in ((1, 2), (1, 3), (2, 5)):
                    dct = p0num_direct(q, atoms, m, a, b)
                    n += 1
                    ok = dct == g == c and 0 <= dct <= W ** m
                    if not ok:
                        bad += 1; examples.append((name, q, m, a, b, dct, g, c))
    return n, bad, examples


# ---------------------------------------------------------------- the 56 archived rows
def rows56():
    p_arch = os.path.join(ROOT, 'expert_review_phase29_1/data/PERKEY_P0_CERTIFIED.csv')
    p_c21 = os.path.join(ROOT, 'phase30_closure/P0_EXACT_56_CLAUDE.csv')
    p_tp = os.path.join(ROOT, 'phase30_closure/third_party/P0_EXACT_56.csv')
    arch = list(csv.DictReader(open(p_arch)))
    c21 = {(r['law'], int(r['m']), int(r['q'])): r for r in csv.DictReader(open(p_c21))}
    tp = {(r['law'], int(r['m']), int(r['q'])): r for r in csv.DictReader(open(p_tp))}
    out = []
    for r in arch:
        law, m, q = r['law'], int(r['m']), int(r['q'])
        atoms = law_atoms(law); W = sum(w for w, _ in atoms); B = max(abs(x) for w, x in atoms if w)
        t0 = time.time(); g = p0num_G(q, atoms, m); tg = time.time() - t0
        c = p0num_C(q, atoms, m)
        P0 = F(g, W ** m)
        lo, hi = F(r['P0_lo_exact_repr'].strip()), F(r['P0_hi_exact_repr'].strip())
        k = (law, m, q)
        out.append(dict(law=law, m=m, q=q, archived_rho=r['rho'], L=L_of(q), L_minus=Lm_of(q), W=W, B=B,
                        scope='mB<=h' if m * B <= q // 2 else 'mB>h', B_le_h=B <= q // 2,
                        p0num=g, p0den=W ** m, p0_reduced=f"{P0.numerator}/{P0.denominator}",
                        methodG_equals_methodC=(g == c), num_le_den=(0 <= g <= W ** m),
                        equals_phase30_21_claude=(F(c21[k]['p0_exact']) == P0) if k in c21 else None,
                        equals_phase30_21_thirdparty=(F(tp[k]['p0_exact']) == P0) if k in tp else None,
                        inside_archived_exact_bounds=(lo <= P0 <= hi), seconds_methodG=round(tg, 2)))
    prov = {p: sha(p) for p in (p_arch, p_c21, p_tp)}
    return out, prov


if __name__ == '__main__':
    t = time.time()
    n, bad, ex = small_domain()
    print('small domains (direct keys x masks vs G-DP vs Cor.7):', n, 'cases,', bad, 'mismatches', ex[:3])
    out, prov = rows56()
    with open(os.path.join(OUT, 'P0_EXACT_56_PHASE30_22.csv'), 'w', newline='') as fh:
        wr = csv.DictWriter(fh, fieldnames=list(out[0])); wr.writeheader(); wr.writerows(out)
    summ = dict(rows=len(out),
                methodG_equals_methodC=sum(o['methodG_equals_methodC'] for o in out),
                equals_phase30_21_claude=sum(o['equals_phase30_21_claude'] is True for o in out),
                equals_phase30_21_thirdparty=sum(o['equals_phase30_21_thirdparty'] is True for o in out),
                inside_archived_exact_bounds=sum(o['inside_archived_exact_bounds'] for o in out),
                num_le_den=sum(o['num_le_den'] for o in out),
                mB_gt_h_rows=sum(o['scope'] == 'mB>h' for o in out),
                small_domain_cases=n, small_domain_mismatches=bad, small_domain_examples=[list(map(str, e)) for e in ex[:5]],
                input_sha256=prov, seconds=round(time.time() - t, 1), status='TEST ONLY')
    json.dump(summ, open(os.path.join(OUT, 'GATE_D_SUMMARY.json'), 'w'), indent=1)
    print(json.dumps({k: v for k, v in summ.items() if k != 'input_sha256'}, indent=1))
