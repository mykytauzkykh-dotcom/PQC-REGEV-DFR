"""New Phase 30.24 test, not the missing Phase 30.22 original. TEST ONLY."""
import importlib.util, itertools, random, sys
from pathlib import Path

def oracle(q, atoms, m):
    # Literal nearest-codeword decoder; ties choose one.
    dist=lambda x,y: min((x-y)%q,(y-x)%q)
    good={s for s in range(q) if all(int(dist(s+t*(q//2),0)>=dist(s+t*(q//2),q//2))==t for t in (0,1))}
    total=0
    for key in itertools.product(atoms,repeat=m):
        weight=1
        for w,x in key: weight*=w
        if not weight: continue
        if all(sum(x*t for (_,x),t in zip(key,mask))%q in good for mask in itertools.product((0,1),repeat=m)):
            total+=weight
    return total

def main(root):
    spec=importlib.util.spec_from_file_location('target',Path(root)/'phase30_lean/gate_d/p0_gate_d_strict.py')
    target=importlib.util.module_from_spec(spec); spec.loader.exec_module(target)
    rng=random.Random(3024)
    for i in range(1000):
        q=rng.randrange(4,41); m=rng.randrange(6)
        atoms=[(rng.randrange(5),rng.randrange(-4*q,4*q+1)) for _ in range(rng.randrange(1,5))]
        if not any(w for w,x in atoms): atoms.append((1,0))
        a=oracle(q,atoms,m); b=target.p0num_G(q,atoms,m); c=target.p0num_C(q,atoms,m)
        if not a==b==c: raise RuntimeError((i,q,m,atoms,a,b,c))
    print('TEST ONLY: 1000/1000; seed 3024; zero mismatches')
if __name__=='__main__': main(sys.argv[1])
