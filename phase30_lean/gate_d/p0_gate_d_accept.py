"""Phase 30.24 Gate D acceptance runner (A24-02). TEST ONLY. Integers / Fractions only.

Usage:
  python3 -I p0_gate_d_accept.py --mode acceptance --root <repo root> --out <dir> --manifest-sha256 <hex>
  python3 -I p0_gate_d_accept.py --mode negative-control --root <repo root> --out <dir>
Exit codes: 0 = acceptance PASS (only possible in --mode acceptance); 1 = a check failed; 3 = negative-control mode finished
without failure (never counts as acceptance); 2 = usage error.
Acceptance mode:
  * refuses to run if GATE_D_NEGATIVE_CONTROL_SKIP_HASH (the Phase 30.23 switch) or any GATE_D_* variable is set;
  * the manifest phase30_lean/acceptance/ACCEPTANCE_MANIFEST.sha256 must have the SHA-256 given on the command line
    (published out of band), and every Gate D input listed below must appear in it with exactly its SHA-256: the archive,
    both Phase 30.21 tables, the Phase 30.22 summary JSON and output CSV, and the mathematical functions file
    p0_gate_d_strict.py. No hash is taken from a data file of the tree.
Code loading (Phase 30.25, A24-R1): p0_gate_d_strict.py is read ONCE as bytes; in acceptance mode those bytes are hashed
against the manifest, and the SAME bytes are compiled with compile() and executed in a dedicated module namespace. No
importlib loader is used, so a __pycache__/*.pyc file (stale or planted) can never be executed. Every other input is also
read once; its hash is checked on those bytes and it is parsed from the same bytes (no second read).
Checks (both modes): 56 unique archive keys; identical key sets, no duplicates in all three tables; valid exact bounds;
method G == method C == both 30.21 tables, inside the archived bounds, 0 <= num <= den = W^m > 0; EVERY field of the
30.22 output table except `seconds_methodG` recomputed and compared as text; every field of the 30.22 summary JSON except
`seconds` recomputed and compared; 1215 small-domain cases; 1000 reachable-residue oracle cases (seed 3023).
"""
import argparse, csv, hashlib, io, json, os, sys, time, types
from fractions import Fraction as F

GATE_INPUTS = ['expert_review_phase29_1/data/PERKEY_P0_CERTIFIED.csv', 'phase30_closure/P0_EXACT_56_CLAUDE.csv',
               'phase30_closure/third_party/P0_EXACT_56.csv', 'phase30_lean/gate_d/out/GATE_D_SUMMARY.json',
               'phase30_lean/gate_d/out/P0_EXACT_56_PHASE30_22.csv', 'phase30_lean/gate_d/p0_gate_d_strict.py']
MANIFEST = 'phase30_lean/acceptance/ACCEPTANCE_MANIFEST.sha256'


class GateFailure(Exception):
    pass


def need(c, msg):
    if not c:
        raise GateFailure(msg)


def sha(p):
    return hashlib.sha256(open(p, 'rb').read()).hexdigest()


def read_once(path):
    with open(path, 'rb') as fh:
        return fh.read()


def exec_verified(data, path, modname):
    """Compile and execute exactly `data` (already hashed by the caller) in a fresh module namespace."""
    mod = types.ModuleType(modname)
    mod.__file__ = path
    code = compile(data, path, 'exec', dont_inherit=True)
    exec(code, mod.__dict__)
    return mod


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument('--mode', required=True, choices=['acceptance', 'negative-control'])
    ap.add_argument('--root', required=True); ap.add_argument('--out', required=True)
    ap.add_argument('--manifest-sha256')
    a = ap.parse_args()
    R = a.root
    rep = {'mode': a.mode}
    DATA = {}
    if a.mode == 'acceptance':
        bad_env = sorted(k for k in os.environ if k.startswith('GATE_D_'))
        need(not bad_env, f'acceptance mode refuses environment switches {bad_env}')
        need(a.manifest_sha256 is not None, 'acceptance mode needs --manifest-sha256 (published out of band)')
        mbytes = read_once(os.path.join(R, MANIFEST))
        mh = hashlib.sha256(mbytes).hexdigest()
        need(mh == a.manifest_sha256, f'manifest sha256 {mh} != expected {a.manifest_sha256}')
        listed = {}
        for line in mbytes.decode('utf-8').splitlines():
            hx, path = line.split('  ', 1)
            need(path not in listed, f'duplicate manifest entry {path}'); listed[path] = hx
        for rel in GATE_INPUTS:
            need(rel in listed, f'Gate D input not pinned in manifest: {rel}')
            DATA[rel] = read_once(os.path.join(R, rel))
            need(hashlib.sha256(DATA[rel]).hexdigest() == listed[rel], f'provenance: {rel} differs from the manifest')
        rep['manifest_sha256'] = a.manifest_sha256
        rep['inputs_sha256'] = {rel: listed[rel] for rel in GATE_INPUTS}
    elif a.manifest_sha256 is not None:
        raise GateFailure('negative-control mode does not take a manifest hash')
    else:
        for rel in GATE_INPUTS:
            DATA[rel] = read_once(os.path.join(R, rel))
    strict_rel = 'phase30_lean/gate_d/p0_gate_d_strict.py'
    g = exec_verified(DATA[strict_rel], os.path.join(R, strict_rel), 'p0_gate_d_strict__verified_bytes')
    rep['strict_module_loaded_from'] = 'exact verified bytes via compile()/exec (no importlib, no .pyc)'
    t0 = time.time()

    def rows(rel):
        rr = list(csv.DictReader(io.StringIO(DATA[rel].decode('utf-8'), newline='')))
        ks = [(r['law'], int(r['m']), int(r['q'])) for r in rr]
        need(len(ks) == len(set(ks)), 'duplicate key in ' + rel)
        return dict(zip(ks, rr)), ks
    arch, akeys = rows(GATE_INPUTS[0])
    need(len(akeys) == 56, f'archive rows {len(akeys)} != 56')
    c21, _ = rows(GATE_INPUTS[1]); tp, _ = rows(GATE_INPUTS[2]); o22, _ = rows(GATE_INPUTS[4])
    for name, t in (('30.21 Claude', c21), ('third party', tp), ('30.22 output', o22)):
        need(set(t) == set(akeys), f'key set of {name} table differs from the archive')

    def frac(s, what):
        s = s.strip()
        if '/' in s:
            n, d = s.split('/'); need(int(d) > 0, what + ': non-positive denominator'); return F(int(n), int(d))
        return F(int(s))
    cnt = dict(methodG_equals_methodC=0, equals_phase30_21_claude=0, equals_phase30_21_thirdparty=0,
               inside_archived_exact_bounds=0, num_le_den=0, mB_gt_h_rows=0)
    fields22 = None
    for k in akeys:
        r = arch[k]; law, m, q = k
        atoms = g.law_atoms(law); W = sum(w for w, _ in atoms); B = max(abs(x) for w, x in atoms if w)
        lo, hi = frac(r['P0_lo_exact_repr'], f'{k} lo'), frac(r['P0_hi_exact_repr'], f'{k} hi')
        need(0 <= lo <= hi <= 1, f'{k}: invalid archived bounds')
        G = g.p0num_G(q, atoms, m); C = g.p0num_C(q, atoms, m); den = W ** m
        need(den > 0 and 0 <= G <= den, f'{k}: numerator/denominator'); need(G == C, f'{k}: G != C')
        P0 = F(G, den)
        need(F(c21[k]['p0_exact']) == P0, f'{k}: differs from Phase 30.21 Claude table')
        need(F(tp[k]['p0_exact']) == P0, f'{k}: differs from third-party table')
        need(lo <= P0 <= hi, f'{k}: outside archived bounds')
        expect = dict(law=law, m=str(m), q=str(q), archived_rho=r['rho'], L=str(g.L_of(q)), L_minus=str(g.Lm_of(q)),
                      W=str(W), B=str(B), scope='mB<=h' if m * B <= q // 2 else 'mB>h', B_le_h=str(B <= q // 2),
                      p0num=str(G), p0den=str(den), p0_reduced=f'{P0.numerator}/{P0.denominator}',
                      methodG_equals_methodC='True', num_le_den='True', equals_phase30_21_claude='True',
                      equals_phase30_21_thirdparty='True', inside_archived_exact_bounds='True')
        prev = o22[k]
        fields22 = [f for f in prev if f != 'seconds_methodG']
        need(set(fields22) == set(expect), f'30.22 table columns {sorted(fields22)} != {sorted(expect)}')
        for f in fields22:
            need(prev[f] == expect[f], f'{k}: 30.22 table field {f} = {prev[f]!r} != recomputed {expect[f]!r}')
        for c in cnt:
            if c == 'mB_gt_h_rows': cnt[c] += expect['scope'] == 'mB>h'
            else: cnt[c] += 1
    s22 = json.loads(DATA[GATE_INPUTS[3]].decode('utf-8'))
    expect22 = dict(rows=56, **cnt, small_domain_cases=1215, small_domain_mismatches=0, small_domain_examples=[],
                    status='TEST ONLY',
                    input_sha256={os.path.join(R if a.mode == 'negative-control' else '/home/claude/p30lean/repo', p): None
                                  for p in GATE_INPUTS[:3]})
    for f in s22:
        if f in ('seconds',): continue
        if f == 'input_sha256':
            got = {os.path.relpath(p, '/home/claude/p30lean/repo') if p.startswith('/') else p: h for p, h in s22[f].items()}
            for rel in GATE_INPUTS[:3]:
                need(rel in got, f'30.22 summary lacks input hash for {rel}')
                need(got[rel] == hashlib.sha256(DATA[rel]).hexdigest(), f'30.22 summary hash for {rel} != file')
            continue
        need(f in expect22, f'unexpected 30.22 summary field {f}')
        need(s22[f] == expect22[f], f'30.22 summary field {f} = {s22[f]!r} != recomputed {expect22[f]!r}')
    rep['phase30_22_fields_compared'] = {'table': fields22, 'summary': [f for f in s22 if f != 'seconds']}
    # small domains and oracle (same definitions as the 30.23 strict runner)
    laws = {'CBD(1)': g.law_atoms('CBD(1)'), 'CBD(2)': g.law_atoms('CBD(2)'), 'U(1)': g.law_atoms('U(1)'),
            'U(2)': g.law_atoms('U(2)'), 'sparse': g.law_atoms('sparse'), 'dup+zero': [(2, 1), (3, 1), (0, 5), (1, 0), (4, -1)],
            'wide': [(1, -9), (2, 7), (1, 13), (3, 0), (1, -4)], 'ties': [(1, 2), (1, -2), (1, 3), (1, -3), (1, 0)],
            'asym': [(5, 1), (1, -3), (2, 0)]}
    n = 0
    for name, atoms in laws.items():
        for q in range(4, 13):
            for m in range(0, 5):
                if len(atoms) ** m * 2 ** m > 400000: continue
                G, C = g.p0num_G(q, atoms, m), g.p0num_C(q, atoms, m)
                for aa, bb in ((1, 2), (1, 3), (2, 5)):
                    need(g.p0num_direct(q, atoms, m, aa, bb) == G == C, f'small domain {name} q={q} m={m}'); n += 1
    need(n == 1215, f'small-domain count {n}')
    from random import Random
    rng = Random(3023); no = 0
    for _ in range(1000):
        q = rng.randrange(4, 21); m = rng.randrange(0, 13); na = rng.randrange(1, 6)
        atoms = [(rng.choice([0, 1, 1, 2, 3, 5]), rng.randrange(-3 * q, 3 * q + 1)) for _ in range(na)]
        if rng.random() < 0.3: atoms.append(atoms[0])
        if all(w == 0 for w, _ in atoms): atoms.append((1, 0))
        need(g.p0num_G(q, atoms, m) == g.p0num_C(q, atoms, m) == g.p0num_oracle(q, atoms, m), f'oracle q={q} m={m}'); no += 1
    rep.update(rows=56, mB_gt_h_rows=cnt['mB_gt_h_rows'], small_domain_cases=n, oracle_cases=no,
               seconds=round(time.time() - t0, 1))
    os.makedirs(a.out, exist_ok=True)
    if a.mode == 'acceptance':
        rep['status'] = 'TEST ONLY: PASS (acceptance mode)'
        json.dump(rep, open(os.path.join(a.out, 'GATE_D_ACCEPT_SUMMARY.json'), 'w'), indent=1)
        print(json.dumps(rep, indent=1)); return 0
    rep['status'] = 'NEGATIVE-CONTROL MODE: completed without failure; this is NOT an acceptance result'
    print(json.dumps(rep, indent=1)); return 3


if __name__ == '__main__':
    try:
        sys.exit(main())
    except GateFailure as e:
        print('GATE D FAIL:', e); sys.exit(1)
