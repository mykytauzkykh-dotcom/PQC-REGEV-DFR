#!/usr/bin/env python3
"""TEST ONLY: independent modular scheme, ideal finite product, certificate comparisons."""
from fractions import Fraction as F
from random import Random
from itertools import product
from collections import Counter
import json,csv,sys,pathlib
rng=Random(3029)
def dec(q,x):
    return int(min((x-q//2)%q,(q//2-x)%q)<=min(x%q,(-x)%q))
def dot(a,s): return sum(x*y for x,y in zip(a,s))
def modular(q,A,s,e,r,mu):
    n=len(s); m=len(e)
    assert len(A)==len(r)==m and all(len(a)==n for a in A)
    b=[(dot(a,s)+z)%q for a,z in zip(A,e)]
    u=[sum(r[i]*A[i][j] for i in range(m))%q for j in range(n)]
    v=(sum(x*y for x,y in zip(r,b))+mu*(q//2))%q
    return (v-dot(u,s))%q
def mass(r,a,b): return a**sum(r)*(b-a)**(len(r)-sum(r))
def one(q,A,s,e,a,b):
    den=b**len(e)*2; total=0; ref=0
    for r in product((0,1),repeat=len(e)):
        for mu in (0,1):
            x=modular(q,A,s,e,r,mu)
            y=(sum(x*y for x,y in zip(r,e))+mu*(q//2))%q
            assert x==y
            total+=mass(r,a,b)*(dec(q,x)!=mu)
            ref+=mass(r,a,b)*(dec(q,y)!=mu)
    assert total==ref
    return F(total,den)
for _ in range(1100):
    q=rng.randint(4,103);m=rng.randrange(0,8);n=rng.randrange(0,6)
    A=[[rng.randint(-3*q,3*q) for _ in range(n)] for _ in range(m)]
    s=[rng.randint(-q,q) for _ in range(n)];e=[rng.randint(-q,q) for _ in range(m)]
    b=rng.randint(2,19);a=rng.randint(1,b-1)
    one(q,A,s,e,a,b)
for _ in range(120):
    q=rng.randint(4,22);m=rng.randrange(0,5);n=2
    b=rng.randint(2,10);a=rng.randint(1,b-1)
    w=[rng.randint(0,4) for i in range(3)]
    if not sum(w):w[0]=1
    pub=[([[rng.randint(-q,q) for _ in range(n)] for _ in range(m)],[rng.randint(-q,q) for _ in range(n)],j+1) for j in range(2)]
    keys=[(e, F(__import__('math').prod(w[z+1] for z in e),sum(w)**m)) for e in product((-1,0,1),repeat=m)]
    assert sum(p for e,p in keys)==1
    means=[]
    for A,s,z in pub: means.append(sum(p*one(q,A,s,e,a,b) for e,p in keys))
    assert means[0]==means[1]
    # independent thinned one-coordinate law; convolve by DP
    T={x:F(a,b)*F(w[x+1],sum(w)) for x in (-1,0,1)};T[0]+=1-F(a,b)
    dp={0:F(1)}
    for i in range(m):
        nxt=Counter()
        for x,p in dp.items():
            for y,t in T.items():nxt[x+y]+=p*t
        dp=nxt
    mean=sum(p*F(dec(q,x)+1-dec(q,x+q//2),2) for x,p in dp.items())
    assert means[0]==mean
    for t in (F(1,10),F(1,2),F(1)):
        prob=sum(p for e,p in keys if one(q,*pub[0][:2],e,a,b)>=t)
        assert t*prob<=mean
print('TEST ONLY PASS: 1100 modular full-key groups, 120 product law/Markov groups')
root=pathlib.Path(sys.argv[1])
arch=json.loads((root/'phase29_2/recert/CERTIFIED_DFR_RESULTS.json').read_text())['configurations']
key=lambda r:(r['label'],int(r['m']),int(r['q']))
a={key(r):r for r in arch}; rows=list(csv.DictReader((root/'phase30_closure/CERTIFICATE_COMPARISON_RAW.csv').open()))
assert len(a)==len(arch)==len(rows)==180 and len({key(r) for r in rows})==180 and {key(r) for r in rows}==set(a)
c=Counter()
for r in rows:
    src=a[key(r)]; lo,hi=F(r['stored_lower_exact']),F(r['stored_upper_exact'])
    assert lo==F.from_float(float.fromhex(r['stored_lower_hex']))==F(src['cert_lower_float_down'])
    assert hi==F.from_float(float.fromhex(r['stored_upper_hex']))==F(src['cert_upper_float_up'])
    if r['archived_status']=='exact_rational':
        val=F(int(r['exact_numerator']),int(r['exact_denominator']));assert lo<=val<=hi;c['exact']+=1
    else:
        l=F(int(r['arb_lower_man_hex'],16))*F(2)**int(r['arb_lower_exp']);h=F(int(r['arb_upper_man_hex'],16))*F(2)**int(r['arb_upper_exp'])
        assert lo<=l==F(r['arb_lower_exact'])<=h==F(r['arb_upper_exact'])<=hi;c['interval']+=1
assert c=={'exact':100,'interval':80}
print('TEST ONLY PASS: 180 distinct certificate IDs and interval containments (100 exact, 80 interval); not verification of enclosure truth')
