"""Phase 30.23 Gate D — strict (fail-closed) TEST ONLY runner for exact P0. Integers / Fractions only.

Usage: python3 -I p0_gate_d_strict.py <repo root> <out dir>
Exit code 0 only if every check below passes; any failure raises and exits 1.
  * the three input files have exactly the pinned SHA-256 values (provenance);
  * the archive has 56 rows with unique keys (law, m, q); both comparison tables have exactly the same key set, no
    duplicates; every archived bound parses as a fraction with positive denominator and 0 <= lo <= hi <= 1;
  * method G (truncated 2-D DP of G^m, the Lean-formalised object) == method C (printed Cor. 7 binomial form), the value
    equals both Phase 30.21 tables, lies inside the archived exact bounds, 0 <= num <= den, den = W^m > 0;
  * all fields (except timing) equal the Phase 30.22 output table P0_EXACT_56_PHASE30_22.csv;
  * 1215 small-domain cases: direct enumeration of keys and selector masks with the literal decoder == G == C;
  * 1000 seeded random cases: Claude's reachable-residue oracle (no thresholds, no coefficients, no binomials) == G == C.
The archived column `rho` is NOT the Bernoulli selector probability: it is the archival load/grid ratio of the Phase 21
tables (m*B/rho grid; values may exceed 1). It is carried over unchanged as `archived_rho_load_grid_ratio`; P0 does not
depend on the selector probability (Lean: P0_selector_indep).
"""
import csv, hashlib, json, os, sys, time
from fractions import Fraction as F
from itertools import product
from math import comb
from random import Random
import numpy as np

PINNED = {
    'expert_review_phase29_1/data/PERKEY_P0_CERTIFIED.csv': '7131eeed908a652531d4f1af365a9680d31061ae3c6653bfbf42699bcc457f74',
    'phase30_closure/P0_EXACT_56_CLAUDE.csv': None,      # filled from the 30.22 summary below (internal provenance)
    'phase30_closure/third_party/P0_EXACT_56.csv': 'aa6958dee53f9fa51ebc172521b4516eac3392ef9f239e2ef30a7be4d2005a13',
}


class GateFailure(Exception):
    pass


def need(cond, msg):
    if not cond:
        raise GateFailure(msg)


def sha(p):
    return hashlib.sha256(open(p, 'rb').read()).hexdigest()


# ------------------------------------------------------------- literal model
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


def law_atoms(name):
    if name.startswith('CBD('):
        eta = int(name[4:-1]); return [(comb(2 * eta, eta + k), k) for k in range(-eta, eta + 1)]
    if name.startswith('U('):
        B = int(name[2:-1]); return [(1, k) for k in range(-B, B + 1)]
    if name.startswith('sparse'):
        return [(1, -2), (1, 0), (1, 2)]
    raise GateFailure('unknown law ' + name)


# ------------------------------------------------------------- method G (2-D truncated DP)
def p0num_G(q, atoms, m):
    A, B = L_of(q), Lm_of(q)
    inc = {}
    for w, x in atoms:
        c = cent(q, x); key = (max(c, 0), max(-c, 0)); inc[key] = inc.get(key, 0) + w
    st = np.zeros((A, B), dtype=object); st[:, :] = 0; st[0, 0] = 1
    for _ in range(m):
        new = np.zeros((A, B), dtype=object); new[:, :] = 0
        for (u, v), w in inc.items():
            if w and u < A and v < B:
                new[u:, v:] += w * st[:A - u, :B - v]
        st = new
    return int(st.sum())


# ------------------------------------------------------------- method C (printed Cor. 7)
def p0num_C(q, atoms, m):
    w0, Ap, Cn = 0, {}, {}
    for w, x in atoms:
        c = cent(q, x)
        if c == 0: w0 += w
        elif c > 0: Ap[c] = Ap.get(c, 0) + w
        else: Cn[-c] = Cn.get(-c, 0) + w

    def sums(poly, thr):
        out, cur = [], [0] * thr; cur[0] = 1; out.append(sum(cur))
        for _ in range(m):
            nxt = [0] * thr
            for s, c in enumerate(cur):
                if c:
                    for k, w in poly.items():
                        if s + k < thr: nxt[s + k] += c * w
            cur = nxt; out.append(sum(cur))
        return out
    a, b = sums(Ap, L_of(q)), sums(Cn, Lm_of(q))
    return sum(comb(m, i) * comb(m - i, j) * a[i] * b[j] * w0 ** (m - i - j) for i in range(m + 1) for j in range(m + 1 - i))


# ------------------------------------------------------------- direct enumeration
def dfrnum(q, e, a, b):
    tot = 0
    for msk in product((0, 1), repeat=len(e)):
        w = 1
        for t in msk: w *= a if t else (b - a)
        tot += w * f2(q, sum(x for x, t in zip(e, msk) if t))
    return tot


def p0num_direct(q, atoms, m, a, b):
    tot = 0
    for combo in product(atoms, repeat=m):
        w = 1
        for wi, _ in combo: w *= wi
        if w and dfrnum(q, [x for _, x in combo], a, b) == 0: tot += w
    return tot


# ------------------------------------------------------------- Claude's reachable-residue oracle
def p0num_oracle(q, atoms, m):
    """Weighted sets of reachable subset-sum residues; a key fails iff some reachable residue s has f2(s) > 0
    (every subset has positive selector probability for rho in (0,1)). Failed branches are discarded."""
    bad = frozenset(s for s in range(q) if f2(q, s) > 0)
    states = {frozenset([0]): 1}
    for _ in range(m):
        nxt = {}
        for R, w in states.items():
            for wi, x in atoms:
                if wi == 0: continue
                R2 = frozenset(R | {(r + x) % q for r in R})
                if R2 & bad: continue
                nxt[R2] = nxt.get(R2, 0) + w * wi
        states = nxt
    # the empty selection gives residue 0, f2(0) = 0 for q >= 4
    return sum(states.values())


def main(ROOT, OUT):
    os.makedirs(OUT, exist_ok=True)
    t0 = time.time()
    rep = {}
    s22 = json.load(open(os.path.join(ROOT, 'phase30_lean/gate_d/out/GATE_D_SUMMARY.json')))
    for k, v in s22['input_sha256'].items():
        if k.endswith('phase30_closure/P0_EXACT_56_CLAUDE.csv'):
            PINNED['phase30_closure/P0_EXACT_56_CLAUDE.csv'] = v
    negctl = os.environ.get('GATE_D_NEGATIVE_CONTROL_SKIP_HASH') == '1'
    for rel, h in PINNED.items():
        need(h is not None, 'no pinned hash for ' + rel)
        got = sha(os.path.join(ROOT, rel))
        if not negctl:
            need(got == h, f'provenance: {rel} sha256 {got} != pinned {h}')
    rep['input_sha256'] = PINNED.copy()

    arch = list(csv.DictReader(open(os.path.join(ROOT, 'expert_review_phase29_1/data/PERKEY_P0_CERTIFIED.csv'))))
    need(len(arch) == 56, f'archive rows {len(arch)} != 56')
    keys = [(r['law'], int(r['m']), int(r['q'])) for r in arch]
    need(len(set(keys)) == 56, 'duplicate archive key')

    def table(rel):
        rows = list(csv.DictReader(open(os.path.join(ROOT, rel))))
        ks = [(r['law'], int(r['m']), int(r['q'])) for r in rows]
        need(len(ks) == len(set(ks)), 'duplicate key in ' + rel)
        need(set(ks) == set(keys), 'key set of ' + rel + ' differs from the archive')
        return {k: r for k, r in zip(ks, rows)}
    c21 = table('phase30_closure/P0_EXACT_56_CLAUDE.csv')
    tp = table('phase30_closure/third_party/P0_EXACT_56.csv')
    o22 = table('phase30_lean/gate_d/out/P0_EXACT_56_PHASE30_22.csv')

    def frac(sv, what):
        sv = sv.strip()
        if '/' in sv:
            n, d = sv.split('/'); need(int(d) > 0, f'{what}: non-positive denominator'); return F(int(n), int(d))
        return F(int(sv))
    out = []
    for r, k in zip(arch, keys):
        law, m, q = k
        atoms = law_atoms(law); W = sum(w for w, _ in atoms); B = max(abs(x) for w, x in atoms if w)
        lo, hi = frac(r['P0_lo_exact_repr'], f'{k} lo'), frac(r['P0_hi_exact_repr'], f'{k} hi')
        need(0 <= lo <= hi <= 1, f'{k}: invalid archived bounds')
        g = p0num_G(q, atoms, m); c = p0num_C(q, atoms, m); den = W ** m
        need(den > 0, f'{k}: denominator'); need(0 <= g <= den, f'{k}: numerator out of range')
        need(g == c, f'{k}: method G != method C')
        P0 = F(g, den)
        need(F(c21[k]['p0_exact']) == P0, f'{k}: differs from Phase 30.21 Claude table')
        need(F(tp[k]['p0_exact']) == P0, f'{k}: differs from third-party table')
        need(lo <= P0 <= hi, f'{k}: outside archived exact bounds')
        prev = o22[k]
        need(int(prev['p0num']) == g and int(prev['p0den']) == den and prev['p0_reduced'] == f'{P0.numerator}/{P0.denominator}',
             f'{k}: differs from the Phase 30.22 output table')
        out.append(dict(law=law, m=m, q=q, archived_rho_load_grid_ratio=r['rho'], L=L_of(q), L_minus=Lm_of(q), W=W, B=B,
                        scope='mB<=h' if m * B <= q // 2 else 'mB>h', p0num=g, p0den=den,
                        p0_reduced=f'{P0.numerator}/{P0.denominator}', archived_lo=str(lo), archived_hi=str(hi),
                        methodG_eq_methodC=True, eq_phase30_21_claude=True, eq_phase30_21_thirdparty=True,
                        inside_archived_bounds=True, eq_phase30_22_table=True))
    rep['rows'] = len(out); rep['mB_gt_h_rows'] = sum(o['scope'] == 'mB>h' for o in out)

    # small domains (same grid as Phase 30.22)
    laws = {'CBD(1)': law_atoms('CBD(1)'), 'CBD(2)': law_atoms('CBD(2)'), 'U(1)': law_atoms('U(1)'), 'U(2)': law_atoms('U(2)'),
            'sparse': law_atoms('sparse'), 'dup+zero': [(2, 1), (3, 1), (0, 5), (1, 0), (4, -1)],
            'wide': [(1, -9), (2, 7), (1, 13), (3, 0), (1, -4)], 'ties': [(1, 2), (1, -2), (1, 3), (1, -3), (1, 0)],
            'asym': [(5, 1), (1, -3), (2, 0)]}
    n_small = 0
    for name, atoms in laws.items():
        for q in range(4, 13):
            for m in range(0, 5):
                if len(atoms) ** m * 2 ** m > 400000: continue
                g, c = p0num_G(q, atoms, m), p0num_C(q, atoms, m)
                W = sum(w for w, _ in atoms)
                for a, b in ((1, 2), (1, 3), (2, 5)):
                    dct = p0num_direct(q, atoms, m, a, b)
                    need(dct == g == c and 0 <= dct <= W ** m, f'small domain mismatch {name} q={q} m={m} rho={a}/{b}')
                    n_small += 1
    need(n_small == 1215, f'small-domain case count {n_small} != 1215')
    rep['small_domain_cases'] = n_small

    # 1000 seeded random cases vs the reachable-residue oracle
    rng = Random(3023)
    n_orc = 0
    for _ in range(1000):
        q = rng.randrange(4, 21); m = rng.randrange(0, 13); natoms = rng.randrange(1, 6)
        atoms = [(rng.choice([0, 1, 1, 2, 3, 5]), rng.randrange(-3 * q, 3 * q + 1)) for _ in range(natoms)]
        if rng.random() < 0.3: atoms.append(atoms[0])                      # duplicate atom
        if all(w == 0 for w, _ in atoms): atoms.append((1, 0))
        g, c, o = p0num_G(q, atoms, m), p0num_C(q, atoms, m), p0num_oracle(q, atoms, m)
        need(g == c == o, f'oracle mismatch q={q} m={m} atoms={atoms}: G={g} C={c} oracle={o}')
        n_orc += 1
    rep['oracle_random_cases'] = n_orc; rep['oracle_seed'] = 3023

    with open(os.path.join(OUT, 'P0_EXACT_56_PHASE30_23.csv'), 'w', newline='') as fh:
        wr = csv.DictWriter(fh, fieldnames=list(out[0])); wr.writeheader(); wr.writerows(out)
    rep['output_sha256'] = sha(os.path.join(OUT, 'P0_EXACT_56_PHASE30_23.csv'))
    rep['seconds'] = round(time.time() - t0, 1)
    rep['status'] = 'NEGATIVE-CONTROL MODE (hash check skipped): NOT AN ACCEPTANCE RUN' if negctl else 'TEST ONLY: PASS'
    json.dump(rep, open(os.path.join(OUT, 'GATE_D_STRICT_SUMMARY.json'), 'w'), indent=1)
    print(json.dumps(rep, indent=1))


if __name__ == '__main__':
    try:
        main(sys.argv[1], sys.argv[2])
    except GateFailure as e:
        print('GATE D FAIL:', e)
        sys.exit(1)
