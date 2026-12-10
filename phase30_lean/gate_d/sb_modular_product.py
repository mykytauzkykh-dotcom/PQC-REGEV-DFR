#!/usr/bin/env python3
"""Phase 30.29 exact tests (TEST ONLY, not a proof): SB3(i) modular one-bit Regev vs integer noise/decoder,
SB2 finite product space (normalisation, factorisation, failure expectation), F04c finite bound and positivity,
Markov over the key law, L2 normalisation, T5 setting (levels/residues).

Independent re-implementation in Python with integers/fractions; no Lean output is read.
Each mutation must be DETECTED (some check fails); the unmutated run must pass all checks.
Usage: python3 -I -B sb_modular_product.py [seed]   exit 0 iff baseline passes and every mutation is detected.
"""
import itertools, random, sys
from fractions import Fraction as F

def h(q): return q // 2
def L(q): return (q - 2) // 4 + 1
def Lm(q): return L(q) + 1 if q % 4 == 1 else L(q)
def a2p(q): return 2 if q % 4 == 2 else 1
def a2m(q): return 1 if q % 4 == 0 else (0 if q % 4 == 1 else 2)
def cyc(q, x): return min(x % q, q - x % q)
def dec(q, d, M): return 0 if cyc(q, d) < cyc(q, d - M.get('h', h)(q)) else 1
def f2(q, s): return (1 if dec(q, s, {}) != 0 else 0) + (1 if dec(q, s + h(q), {}) != 1 else 0)

def dot(x, y): return sum(a * b for a, b in zip(x, y))

def modular_dec(q, A, s, e, r, mu, M):
    n = len(s)
    b = [((dot(a, s) + (0 if M.get('drop_e') else ei)) % q) for a, ei in zip(A, e)]
    u = [sum(A[i][j] for i in range(len(A)) if r[i]) % q for j in range(n)]
    v = (sum(b[i] for i in range(len(A)) if r[i]) + mu * M.get('h', h)(q)) % q
    res = (v + dot(u, s)) % q if M.get('plus') else (v - dot(u, s)) % q
    return dec(q, res, M)

def weight(a, b, r, M):
    w = 1
    for x in r: w *= a if x else (b if M.get('bad_weight') else b - a)
    return w

def DFRnum(q, a, b, e, M):
    tot = 0
    for r in itertools.product([0, 1], repeat=len(e)):
        S = sum(x for x, t in zip(e, r) if t)
        tot += weight(a, b, r, M) * f2(q, S)
    return tot

def keys(d, m):
    out = [(1, ())]
    for _ in range(m):
        out = [(w * pw, (x,) + k) for (w, k) in out for (pw, x) in d]
    return out

def run(seed, M):
    rnd = random.Random(seed)
    fails = []
    # SB3(i): modular scheme vs integer noise identity and decoder, both bits, fixed full key
    for _ in range(400):
        q = rnd.randint(4, 23); n = rnd.randint(1, 3); m = rnd.randint(1, 5); B = rnd.randint(1, 3)
        A = [[rnd.randint(-30, 30) for _ in range(n)] for _ in range(m)]
        s = [rnd.randint(-5, 5) for _ in range(n)]
        e = [rnd.randint(-B, B) for _ in range(m)]
        r = [rnd.randint(0, 1) for _ in range(m)]
        S = sum(x for x, t in zip(e, r) if t)
        d0 = modular_dec(q, A, s, e, r, 0, M); d1 = modular_dec(q, A, s, e, r, 1, M)
        if d0 != dec(q, S, {}) or d1 != dec(q, h(q) + S, {}): fails.append(('decMod_eq', q, A, s, e, r))
        if (d0 != 0) + (d1 != 1) != f2(q, S): fails.append(('failMod_f2', q, e, r))
        if not M.get('skip_dfr') and m <= 4:
            a, bb = 1, rnd.randint(2, 4)
            lhs = sum(weight(a, bb, rr, M) * ((modular_dec(q, A, s, e, rr, 0, M) != 0) + (modular_dec(q, A, s, e, rr, 1, M) != 1))
                      for rr in itertools.product([0, 1], repeat=m))
            if lhs != DFRnum(q, a, bb, e, {}): fails.append(('DFRnum_modular', q, e))
    # SB2: product space over keys x masks x bit
    for _ in range(40):
        q = rnd.randint(4, 14); m = rnd.randint(1, 4); bb = rnd.randint(2, 4); a = rnd.randint(1, bb - 1)
        d = [(rnd.randint(1, 3), x) for x in range(-1, 2)]
        W = sum(w for w, _ in d)
        K = keys(d, m); masks = list(itertools.product([0, 1], repeat=m))
        bitw = [1, 2] if M.get('biased_bit') else [1, 1]
        def EXP(Fn): return sum(w * weight(a, bb, r, M) * (bitw[0] * Fn(k, r, 0) + bitw[1] * Fn(k, r, 1)) for w, k in K for r in masks)
        if EXP(lambda k, r, mu: 1) != 2 * bb ** m * W ** m: fails.append(('EXP_one', m))
        G = lambda k: 1 + sum(map(abs, k)); H = lambda r: 1 + sum(r); Mu = lambda mu: 2 + mu
        rhs = sum(w * G(k) for w, k in K) * sum(weight(a, bb, r, M) * H(r) for r in masks) * (Mu(0) + Mu(1))
        if EXP(lambda k, r, mu: G(k) * H(r) * Mu(mu)) != rhs: fails.append(('EXP_factor', m))
        fbit = lambda k, r, mu: 1 if dec(q, sum(x for x, t in zip(k, r) if t) + mu * h(q), {}) != mu else 0
        if EXP(fbit) != sum(w * DFRnum(q, a, bb, k, {}) for w, k in K): fails.append(('EXP_fail', q))
        # F04c finite form (atoms in [-1,1]; mB <= h needed)
        if m <= h(q):
            J = sum(w * weight(a, bb, r, {}) for w, k in K for r in masks if sum(x for x, t in zip(k, r) if t) == L(q))
            avg = F(sum(w * DFRnum(q, a, bb, k, {}) for w, k in K), 2 * bb ** m * W ** m)
            coef = F(1) if M.get('f04c_full') else F(1, 2)
            if avg < coef * F(J, bb ** m * W ** m): fails.append(('F04c_bound', q, m))
            if L(q) <= m and J == 0: fails.append(('F04c_pos', q, m))
        # Markov
        for T in range(0, 3 * bb ** m):
            cnt = sum(w for w, k in K if DFRnum(q, a, bb, k, {}) >= T)
            lhs = (T + (1 if M.get('markov_shift') else 0)) * cnt
            if lhs > sum(w * DFRnum(q, a, bb, k, {}) for w, k in K): fails.append(('markov', q, T)); break
        # L2 normalisation (complement)
        P = lambda S: S == L(q)
        Jp = sum(w * weight(a, bb, r, M) for w, k in K for r in masks if P(sum(x for x, t in zip(k, r) if t)))
        Jn = sum(w * weight(a, bb, r, M) for w, k in K for r in masks if not P(sum(x for x, t in zip(k, r) if t)))
        if Jp + Jn != bb ** m * W ** m: fails.append(('jmass_add_compl', m))
    # Regev rho = 1/2: every mask weight 1
    if any(weight(1, 2, r, M) != 1 for r in itertools.product([0, 1], repeat=4)): fails.append(('weight_half',))
    # T5 setting: residues with level L and the inequalities
    lvl = (lambda q: (q - 1) // 4 + 1) if M.get('bad_level') else L
    for Lv in range(1, 40):
        qs = [q for q in range(4, 4 * Lv + 10) if lvl(q) == Lv]
        if qs != [q for q in (4 * Lv - 2, 4 * Lv - 1, 4 * Lv, 4 * Lv + 1) if q >= 4]: fails.append(('T5_residues', Lv, qs))
        for q in qs:
            for D in range(0, Lv + 2):
                mB = Lv + D
                if not (h(q) - mB >= mB - 2 * D - 1): fails.append(('T5_ineq', q, D))
                if D <= Lv - 1 and not mB <= h(q): fails.append(('T5_mBh', q, D))
                if D < Lv and not mB < Lv + Lm(q): fails.append(('T5_disj', q, D))
    return fails

MUTATIONS = {
    'drop noise from b': {'drop_e': True},
    'v + <u,s> instead of minus': {'plus': True},
    'wrong h = ceil(q/2)': {'h': lambda q: (q + 1) // 2},
    'selector weight b instead of b-a': {'bad_weight': True},
    'biased message bit': {'biased_bit': True},
    'F04c coefficient 1 instead of 1/2': {'f04c_full': True},
    'Markov with T+1': {'markov_shift': True},
    'level from (q-1)/4': {'bad_level': True},
}

if __name__ == '__main__':
    seed = int(sys.argv[1]) if len(sys.argv) > 1 else 2029
    base = run(seed, {})
    print(f'baseline failures: {len(base)}')
    for f in base[:5]: print('  ', f)
    ok = not base
    for name, M in MUTATIONS.items():
        fl = run(seed, M)
        det = bool(fl)
        print(f'MUTATION {name}: {"DETECTED" if det else "NOT DETECTED"} ({len(fl)} failing checks; first: {fl[0][0] if fl else "-"})')
        ok = ok and det
    print('RESULT', 'PASS' if ok else 'FAIL')
    sys.exit(0 if ok else 1)
