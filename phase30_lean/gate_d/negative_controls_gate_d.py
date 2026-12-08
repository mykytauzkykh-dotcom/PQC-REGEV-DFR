"""Phase 30.24 Gate D negative controls (A24-02). TEST ONLY.
Usage: python3 -I negative_controls_gate_d.py <repo root> <published manifest sha256> <out tsv>
Each control copies the Gate D inputs and runner files into a disposable directory, applies one modification and runs
(a) the Phase 30.23 strict runner p0_gate_d_strict.py (old) and/or (b) the Phase 30.24 runner p0_gate_d_accept.py (new).
Exit 0 only if every observed exit code equals the expected one.
"""
import hashlib, json, os, shutil, subprocess, sys, tempfile

R, PUB, OUTF = sys.argv[1], sys.argv[2], sys.argv[3]
FILES = ['expert_review_phase29_1/data/PERKEY_P0_CERTIFIED.csv', 'phase30_closure/P0_EXACT_56_CLAUDE.csv',
         'phase30_closure/third_party/P0_EXACT_56.csv', 'phase30_lean/gate_d/out/GATE_D_SUMMARY.json',
         'phase30_lean/gate_d/out/P0_EXACT_56_PHASE30_22.csv', 'phase30_lean/gate_d/p0_gate_d_strict.py',
         'phase30_lean/gate_d/p0_gate_d_accept.py', 'phase30_lean/acceptance/ACCEPTANCE_MANIFEST.sha256']
C21, TP, S22, O22 = FILES[1], FILES[2], FILES[3], FILES[4]
MAN = FILES[7]


def sha(p):
    return hashlib.sha256(open(p, 'rb').read()).hexdigest()


def copy():
    t = tempfile.mkdtemp(prefix='gdnc_')
    for rel in FILES:
        os.makedirs(os.path.dirname(os.path.join(t, rel)), exist_ok=True); shutil.copy(os.path.join(R, rel), os.path.join(t, rel))
    return t


def edit(t, rel, fn):
    p = os.path.join(t, rel); s = open(p).read(); s2 = fn(s); assert s2 != s, rel; open(p, 'w').write(s2)


def resummary(t):
    """Coordinated edit: make the 30.22 summary carry the new hashes of the edited inputs (the 30.23 pin source)."""
    p = os.path.join(t, S22); j = json.load(open(p))
    j['input_sha256'] = {k: sha(os.path.join(t, os.path.relpath(k, '/home/claude/p30lean/repo'))) for k in j['input_sha256']}
    json.dump(j, open(p, 'w'), indent=1)


def remanifest(t):
    """Coordinated edit: rewrite the manifest lines of the edited files (the attacker cannot change the published hash)."""
    p = os.path.join(t, MAN); out = []
    for line in open(p):
        hx, path = line.rstrip('\n').split('  ', 1)
        full = os.path.join(t, path)
        out.append(f'{sha(full) if os.path.exists(full) else hx}  {path}')
    open(p, 'w').write('\n'.join(out) + '\n')


def run_old(t, env_extra=None):
    env = dict(os.environ); env.update(env_extra or {})
    r = subprocess.run([sys.executable, '-I', os.path.join(t, 'phase30_lean/gate_d/p0_gate_d_strict.py'), t, os.path.join(t, 'o_old')],
                       capture_output=True, text=True, env=env)
    return r.returncode, (r.stdout + r.stderr).strip().splitlines()[-1:] if (r.stdout + r.stderr).strip() else []


def run_new(t, mode, mhash=None, env_extra=None):
    env = dict(os.environ); env.update(env_extra or {})
    cmd = [sys.executable, '-I', os.path.join(t, 'phase30_lean/gate_d/p0_gate_d_accept.py'), '--mode', mode, '--root', t,
           '--out', os.path.join(t, 'o_new')]
    if mhash is not None: cmd += ['--manifest-sha256', mhash]
    r = subprocess.run(cmd, capture_output=True, text=True, env=env)
    lines = [l for l in (r.stdout + r.stderr).splitlines() if 'GATE D FAIL' in l or '"status"' in l]
    return r.returncode, lines[-1:]


ws = lambda s: s.replace('\n', '\r\n', 1)                       # value-preserving byte change (one CRLF)
flip = lambda s: s.replace(',True,', ',False,', 1)                # flips the first Boolean field (B_le_h of row 1; not compared in 30.23)
tamper = lambda s: s.replace('170139622874651539924708015720648276003', '170139622874651539924708015720648276004', 1)
results = []


def rec(name, runner, expected, got):
    obs, msg = got
    ok = (obs == expected) if isinstance(expected, int) else (obs != 0)
    results.append((name, runner, str(expected), str(obs), 'OK' if ok else 'UNEXPECTED', ' '.join(msg)[:300]))


# baseline
t = copy(); rec('G0 unmodified', 'new acceptance', 0, run_new(t, 'acceptance', PUB))
t = copy(); rec('G0 unmodified', 'old strict (30.23)', 0, run_old(t))
t = copy(); rec('G0b unmodified', 'new negative-control mode', 3, run_new(t, 'negative-control'))
# A24-02 coordinated edits that the 30.23 runner accepts
t = copy(); edit(t, C21, ws); resummary(t)
rec('G1 coordinated: 30.21 table bytes changed + 30.22 summary hash updated', 'old strict (30.23)', 0, run_old(t))
rec('G1 coordinated: same', 'new acceptance', 'nonzero', run_new(t, 'acceptance', PUB))
t = copy(); edit(t, O22, flip)
rec('G2 30.22 table: non-compared field flipped', 'old strict (30.23)', 0, run_old(t))
rec('G2 same', 'new acceptance', 'nonzero', run_new(t, 'acceptance', PUB))
rec('G2 same', 'new negative-control mode (field check alone)', 1, run_new(t, 'negative-control'))
t = copy(); edit(t, C21, ws)
rec('G3 30.21 table bytes changed + env GATE_D_NEGATIVE_CONTROL_SKIP_HASH=1', 'old strict (30.23)', 0,
    run_old(t, {'GATE_D_NEGATIVE_CONTROL_SKIP_HASH': '1'}))
rec('G3 same env switch', 'new acceptance', 'nonzero', run_new(t, 'acceptance', PUB, {'GATE_D_NEGATIVE_CONTROL_SKIP_HASH': '1'}))
t = copy(); rec('G4 env switch on unmodified inputs', 'new acceptance', 'nonzero',
                run_new(t, 'acceptance', PUB, {'GATE_D_NEGATIVE_CONTROL_SKIP_HASH': '1'}))
t = copy(); rec('G5 no manifest hash', 'new acceptance', 'nonzero', run_new(t, 'acceptance', None))
t = copy(); rec('G5b wrong manifest hash', 'new acceptance', 'nonzero', run_new(t, 'acceptance', '0' * 64))
t = copy(); edit(t, TP, tamper); remanifest(t)
rec('G6 coordinated: third-party value + manifest line updated, published hash kept', 'new acceptance', 'nonzero',
    run_new(t, 'acceptance', PUB))
rec('G6b same, attacker also replaces the published hash: still caught by the value check', 'new acceptance', 'nonzero',
    run_new(t, 'acceptance', sha(os.path.join(t, MAN))))
t = copy(); edit(t, FILES[0], lambda s: s.split('\n', 2)[0] + '\n' + s.split('\n', 2)[1] + '\n' + s.split('\n', 2)[1] + '\n' + s.split('\n', 3)[3])
rec('G7 duplicate archive key', 'new negative-control mode', 1, run_new(t, 'negative-control'))
t = copy(); edit(t, FILES[0], lambda s: s.replace('1329215803708234782817449301238498927/1329227995784915872903807060280344576', '3/2', 1))
rec('G8 invalid archived bound', 'new negative-control mode', 1, run_new(t, 'negative-control'))
t = copy(); edit(t, TP, lambda s: '\n'.join(l for i, l in enumerate(s.split('\n')) if i != 5))
rec('G9 missing key in third-party table', 'new negative-control mode', 1, run_new(t, 'negative-control'))
t = copy(); edit(t, S22, lambda s: s.replace('"rows": 56', '"rows": 55', 1))
rec('G10 30.22 summary field changed', 'new negative-control mode', 1, run_new(t, 'negative-control'))
t = copy(); rec('G11 negative-control mode given a manifest hash', 'new negative-control mode', 1, run_new(t, 'negative-control', PUB))

with open(OUTF, 'w') as f:
    f.write('control\trunner\texpected_exit\tobserved_exit\tverdict\tmessage\n')
    for r in results: f.write('\t'.join(r) + '\n')
for r in results: print('\t'.join(r))
bad = [r for r in results if r[4] != 'OK']
print('GATE D NEGATIVE CONTROLS:', 'all as expected' if not bad else f'{len(bad)} UNEXPECTED')
sys.exit(1 if bad else 0)
