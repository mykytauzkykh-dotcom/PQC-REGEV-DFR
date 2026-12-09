"""Independent finite arithmetic tests; not a Lean proof or a security claim."""
from random import Random
from itertools import product
from fractions import Fraction
r=Random(3025)
def dec(q,d):
    dist=lambda x:min(x%q,(-x)%q)
    return int(dist(d)>=dist(d-q//2))
def fail2(q,S): return int(dec(q,S)!=0)+int(dec(q,S+q//2)!=1)
def center(q,x):
    a=x%q
    return a if a<=q//2 else a-q
def threshold(q):
    L=(q-2)//4+1
    return L,L+(q%4==1)
# Explicit integer model AND independent modular encryption.
for _ in range(10000):
    q=r.randrange(4,101); n=r.randrange(0,9); m=r.randrange(0,12)
    s=[r.randrange(-3*q,3*q+1) for _ in range(n)]
    A=[[r.randrange(-3*q,3*q+1) for _ in range(n)] for _ in range(m)]
    e=[r.randrange(-3*q,3*q+1) for _ in range(m)]
    mask=[r.randrange(2) for _ in range(m)]
    S=sum(t*x for t,x in zip(mask,e))
    u=[sum(t*a[j] for t,a in zip(mask,A))%q for j in range(n)]
    b=[(sum(x*y for x,y in zip(a,s))+z)%q for a,z in zip(A,e)]
    fails=0
    for bit in (0,1):
        v=(sum(t*z for t,z in zip(mask,b))+bit*(q//2))%q
        d=(v-sum(x*y for x,y in zip(u,s)))%q
        assert d==(S+bit*(q//2))%q
        fails+=dec(q,d)!=bit
    assert fails==fail2(q,S)
# arbitrary strictly positive mask weights vs modular threshold
for _ in range(2000):
    q=r.randrange(4,101); m=r.randrange(0,10)
    e=[r.randrange(-4*q,4*q+1) for _ in range(m)]
    c=[center(q,x) for x in e]
    L,Lm=threshold(q)
    weight_sum=sum(r.randrange(1,100)*fail2(q,sum(x*t for x,t in zip(e,mask))) for mask in product((0,1),repeat=m))
    assert bool(weight_sum)==(sum(max(x,0) for x in c)>=L or sum(max(-x,0) for x in c)>=Lm)
# finite Bernoulli weight normalization and first-coordinate marginals
for _ in range(1000):
    b=r.randrange(2,100); a=r.randrange(1,b); m=r.randrange(1,10)
    w=[(mask,a**sum(mask)*(b-a)**(m-sum(mask))) for mask in product((0,1),repeat=m)]
    assert sum(v for _,v in w)==b**m
    assert sum(v for mask,v in w if mask[0])==a*b**(m-1)
    assert sum(v for mask,v in w if not mask[0])==(b-a)*b**(m-1)
for q in range(4,10001):
    assert threshold(q)[0]==(q//2+1)//2
    assert fail2(q,0)==0
assert fail2(4,3)==1
print("TEST ONLY: 10000 modular-Regev cases, 2000 arbitrary-positive-weight cases, 1000 Bernoulli cases, 9997 threshold/empty-key cases; all PASS")
