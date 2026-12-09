"""Phase 30.25 verified launcher for the Gate D acceptance run (A24-R1).  TEST ONLY.

Trust root: the Python interpreter, its standard library and numpy, and THIS file, whose SHA-256 is published out of band
together with the manifest anchor (it is also listed in the manifest). Run it as a script (a script is always compiled from
its source file; Python never loads a script from a .pyc):

    python3 -I launch_gate_d.py --root <repo root> --out <dir> --manifest-sha256 <anchor>

It reads the manifest once and checks its SHA-256 against the anchor; reads the runner p0_gate_d_accept.py once and checks
those bytes against the manifest entry; then compiles and executes exactly those bytes as __main__ with the arguments
`--mode acceptance --root R --out O --manifest-sha256 ANCHOR`. The runner in turn loads p0_gate_d_strict.py from verified
bytes (no importlib), so no cached bytecode anywhere in the tree is ever executed. Exit code = the runner's exit code.
"""
import hashlib, os, sys

RUNNER = 'phase30_lean/gate_d/p0_gate_d_accept.py'
MANIFEST = 'phase30_lean/acceptance/ACCEPTANCE_MANIFEST.sha256'


def die(msg):
    print('LAUNCHER FAIL:', msg)
    sys.exit(1)


def main():
    args = sys.argv[1:]
    if len(args) != 6 or args[0::2] != ['--root', '--out', '--manifest-sha256']:
        die('usage: launch_gate_d.py --root R --out O --manifest-sha256 H')
    root, out, anchor = args[1], args[3], args[5]
    if not sys.flags.isolated:
        die('run with python3 -I (isolated mode: no user site, no PYTHON* variables, script dir not trusted)')
    if any(k.startswith('GATE_D_') for k in os.environ):
        die('GATE_D_* environment switches are not allowed in acceptance')
    with open(os.path.join(root, MANIFEST), 'rb') as fh:
        mbytes = fh.read()
    if hashlib.sha256(mbytes).hexdigest() != anchor:
        die('manifest does not match the anchor')
    listed = dict(reversed(line.split('  ', 1)) for line in mbytes.decode('utf-8').splitlines())
    if RUNNER not in listed:
        die('runner not pinned in the manifest')
    with open(os.path.join(root, RUNNER), 'rb') as fh:
        rbytes = fh.read()
    if hashlib.sha256(rbytes).hexdigest() != listed[RUNNER]:
        die('runner bytes differ from the manifest')
    code = compile(rbytes, os.path.join(root, RUNNER), 'exec', dont_inherit=True)
    sys.argv = [os.path.join(root, RUNNER), '--mode', 'acceptance', '--root', root, '--out', out, '--manifest-sha256', anchor]
    print(f'launcher: manifest {anchor} OK; runner sha256 {listed[RUNNER]} OK; executing verified bytes')
    exec(code, {'__name__': '__main__', '__file__': sys.argv[0], '__builtins__': __builtins__})


if __name__ == '__main__':
    main()
