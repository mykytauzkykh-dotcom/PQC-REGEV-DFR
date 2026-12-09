"""Independent P0 test oracle: masses of reachable residue sets, no threshold/window formula.
Usage: python PHASE30_22_INDEPENDENT_TESTS.py REPO_ROOT
"""
import csv
import importlib.util
import sys
from collections import defaultdict
from pathlib import Path
from random import Random

root = Path(sys.argv[1]).resolve()
source = root / 'phase30_lean/gate_d/p0_gate_d.py'
sys.argv = [str(source), str(root), str(root / 'phase30_lean/gate_d/out')]
spec = importlib.util.spec_from_file_location('gate_d', source)
gate = importlib.util.module_from_spec(spec)
spec.loader.exec_module(gate)

def safe_mass(q, atoms, m):
    def dist(x):
        return min(abs(x % q), abs(x % q - q))
    def decode(x):
        return int(dist(x) >= dist(x - q//2))
    # Both equiprobable messages must decode correctly for every possible mask.
    safe = frozenset(s for s in range(q) if decode(s) == 0 and decode(s+q//2) == 1)
    mass = {frozenset({0}): 1}
    for _ in range(m):
        nxt = defaultdict(int)
        for reach, v in mass.items():
            for w, x in atoms:
                if not w:
                    continue
                new = reach | frozenset((s+x)%q for s in reach)
                if new <= safe:
                    nxt[new] += w*v
        mass = nxt
    return sum(mass.values())

rng = Random(3022)
for i in range(1000):
    q = rng.randrange(4, 21)
    m = rng.randrange(0, 13)
    atoms = [(rng.randrange(0, 7), rng.randrange(-4*q, 4*q+1))
             for _ in range(rng.randrange(1, 8))]
    if not sum(w for w, _ in atoms):
        atoms.append((1, 0))
    if i % 5 == 0:
        atoms.append(atoms[0])  # duplicate atom
    if i % 7 == 0:
        atoms.append((0, -q//2))
    actual = safe_mass(q, atoms, m)
    g = gate.p0num_G(q, atoms, m)
    c = gate.p0num_C(q, atoms, m)
    assert actual == g == c, (i, q, m, atoms, actual, g, c)
    assert 0 <= actual <= sum(w for w, _ in atoms)**m
print('Independent reachable-residue oracle: 1000 seeded random cases, zero mismatches')
