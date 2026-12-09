"""Phase 30.25 stale timestamp-cache negative control (A24-R1).  TEST ONLY, benign.

Usage: python3 -I cache_control.py <old 30.24 tree> <old anchor> <new tree> <new anchor> <out tsv>
For each tree, a disposable copy of the Gate D files is made; next to the AUTHENTIC p0_gate_d_strict.py (unchanged, its
SHA-256 still equals the manifest entry) a timestamp-based .pyc is planted whose header carries the authentic source's mtime
and size but whose code is the authentic code plus one line printing CACHE_PROBE_EXECUTED. Expected:
  old 30.24 runner (importlib)            -> marker printed (cached code executed), exit 0   [finding reproduced]
  old runner with python -I -B            -> marker printed (-B does not stop cache reads)
  new runner, acceptance (direct)         -> no marker, exit 0
  new runner via verified launcher        -> no marker, exit 0
  new runner, negative-control mode       -> no marker, exit 3
Exit 0 only if every case behaves as expected.
"""
import hashlib, importlib.util, marshal, os, shutil, subprocess, sys, tempfile

OLD, OLD_ANCHOR, NEW, NEW_ANCHOR, OUTF = sys.argv[1:6]
FILES = ['expert_review_phase29_1/data/PERKEY_P0_CERTIFIED.csv', 'phase30_closure/P0_EXACT_56_CLAUDE.csv',
         'phase30_closure/third_party/P0_EXACT_56.csv', 'phase30_lean/gate_d/out/GATE_D_SUMMARY.json',
         'phase30_lean/gate_d/out/P0_EXACT_56_PHASE30_22.csv', 'phase30_lean/gate_d/p0_gate_d_strict.py',
         'phase30_lean/gate_d/p0_gate_d_accept.py', 'phase30_lean/acceptance/ACCEPTANCE_MANIFEST.sha256']
STRICT = 'phase30_lean/gate_d/p0_gate_d_strict.py'
MARK = 'CACHE_PROBE_EXECUTED'


def sha(b):
    return hashlib.sha256(b).hexdigest()


def plant(src_tree, with_launcher):
    t = tempfile.mkdtemp(prefix='cachectl_')
    files = FILES + (['phase30_lean/gate_d/launch_gate_d.py'] if with_launcher else [])
    for rel in files:
        os.makedirs(os.path.dirname(os.path.join(t, rel)), exist_ok=True)
        shutil.copy2(os.path.join(src_tree, rel), os.path.join(t, rel))
    src = os.path.join(t, STRICT)
    data = open(src, 'rb').read()
    st = os.stat(src)
    marker_code = compile(data + b"\nprint('" + MARK.encode() + b"')\n", src, 'exec', dont_inherit=True)
    header = importlib.util.MAGIC_NUMBER + (0).to_bytes(4, 'little') \
        + (int(st.st_mtime) & 0xFFFFFFFF).to_bytes(4, 'little') + (st.st_size & 0xFFFFFFFF).to_bytes(4, 'little')
    pyc = importlib.util.cache_from_source(src)
    os.makedirs(os.path.dirname(pyc), exist_ok=True)
    open(pyc, 'wb').write(header + marshal.dumps(marker_code))
    return t, sha(data), pyc


def run(cmd):
    r = subprocess.run(cmd, capture_output=True, text=True)
    out = r.stdout + r.stderr
    return r.returncode, MARK in out, out


rows = []


def rec(name, exp_exit, exp_marker, got, src_sha, manifest_sha):
    code, marker, out = got
    ok = (code == exp_exit) and (marker == exp_marker)
    rows.append((name, str(exp_exit), str(exp_marker), str(code), str(marker), 'OK' if ok else 'UNEXPECTED',
                 src_sha, manifest_sha, out.strip().splitlines()[-1][:160] if out.strip() else ''))


def manifest_entry(t):
    for line in open(os.path.join(t, 'phase30_lean/acceptance/ACCEPTANCE_MANIFEST.sha256')):
        h, p = line.rstrip('\n').split('  ', 1)
        if p == STRICT:
            return h


py = sys.executable
# old 30.24 runner
t, s, pyc = plant(OLD, False)
rec('old 30.24 runner, acceptance, python -I', 0, True,
    run([py, '-I', os.path.join(t, 'phase30_lean/gate_d/p0_gate_d_accept.py'), '--mode', 'acceptance', '--root', t,
         '--out', os.path.join(t, 'o1'), '--manifest-sha256', OLD_ANCHOR]), s, manifest_entry(t))
t, s, pyc = plant(OLD, False)
rec('old 30.24 runner, acceptance, python -I -B', 0, True,
    run([py, '-I', '-B', os.path.join(t, 'phase30_lean/gate_d/p0_gate_d_accept.py'), '--mode', 'acceptance', '--root', t,
         '--out', os.path.join(t, 'o1'), '--manifest-sha256', OLD_ANCHOR]), s, manifest_entry(t))
# new runner
t, s, pyc = plant(NEW, True)
rec('new runner, acceptance, python -I', 0, False,
    run([py, '-I', os.path.join(t, 'phase30_lean/gate_d/p0_gate_d_accept.py'), '--mode', 'acceptance', '--root', t,
         '--out', os.path.join(t, 'o2'), '--manifest-sha256', NEW_ANCHOR]), s, manifest_entry(t))
t, s, pyc = plant(NEW, True)
rec('new runner via verified launcher, python -I', 0, False,
    run([py, '-I', os.path.join(t, 'phase30_lean/gate_d/launch_gate_d.py'), '--root', t, '--out', os.path.join(t, 'o3'),
         '--manifest-sha256', NEW_ANCHOR]), s, manifest_entry(t))
t, s, pyc = plant(NEW, True)
rec('new runner, negative-control mode', 3, False,
    run([py, '-I', os.path.join(t, 'phase30_lean/gate_d/p0_gate_d_accept.py'), '--mode', 'negative-control', '--root', t,
         '--out', os.path.join(t, 'o4')]), s, manifest_entry(t))
t, s, pyc = plant(NEW, True)
rec('verified launcher without -I (refused)', 1, False,
    run([py, os.path.join(t, 'phase30_lean/gate_d/launch_gate_d.py'), '--root', t, '--out', os.path.join(t, 'o5'),
         '--manifest-sha256', NEW_ANCHOR]), s, manifest_entry(t))

with open(OUTF, 'w') as f:
    f.write('case\texpected_exit\texpected_marker\tobserved_exit\tobserved_marker\tverdict\tsource_sha256\tmanifest_entry\tlast_line\n')
    for r in rows: f.write('\t'.join(r) + '\n')
for r in rows: print('\t'.join(r[:6]), '| src==manifest:', r[6] == r[7])
bad = [r for r in rows if r[5] != 'OK' or r[6] != r[7]]
print('CACHE CONTROL:', 'all as expected' if not bad else f'{len(bad)} UNEXPECTED')
sys.exit(1 if bad else 0)
