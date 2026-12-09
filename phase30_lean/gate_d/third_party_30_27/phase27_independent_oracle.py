#!/usr/bin/env python3
"""TEST ONLY. Independent count enumeration with exact Fraction arithmetic.
No imports from the audited project; direct bit decoder and selected count pairs.
"""
from fractions import Fraction as F
from math import comb, factorial
from collections import defaultdict
from random import Random

def bit(q,x):
    # nearest of 0 and floor(q/2); tie to one
    d=lambda a,b:min((a-b)%q,(b-a)%q)
    return int(d(x,q//2)<=d(x,0))
def err(q,x):
    return F(bit(q,x)+1-bit(q,x+q//2),2)
def dfr(q,P,N,r):
    return sum((comb(P,x)*comb(N,y)*r**(x+y)*(1-r)**(P+N-x-y)*err(q,x-y)
                for x in range(P+1) for y in range(N+1)),F(0))
def tv(a,b):
    return sum(abs(a.get(v,0)-b.get(v,0)) for v in a.keys()|b.keys())/2
def norm(a,z):
    return {v:w/z for v,w in a.items()}
def check(q,m,p,r):
    h=q//2; L=(h+1)//2; ap=err(q,L); an=err(q,-L); lm=L+(an==0)
    assert L<=m<=h and m<L+lm
    D=m-L; a=p/2; b=1-a; th=a/b; u=r*a; v=1-2*u; sig=1+int(an>0)
    assert ap>0
    M=defaultdict(F); G=defaultdict(F)
    for P in range(m+1):
        for N in range(m-P+1):
            if P<L and N<lm: continue
            w=comb(m,P)*comb(m-P,N)*a**(P+N)*(1-p)**(m-P-N)
            if not w: continue
            x=dfr(q,P,N,r)/r**L
            assert x>0
            M[x]+=w
            if P==L or (an>0 and N==L): G[x]+=w
    z=sum(M.values()); zg=sum(G.values())
    W=defaultdict(F)
    alphas=[ap]+([an] if an else [])
    bar=sum(alphas)/sig
    for n in range(D+1):
        for alpha in alphas:
            W[alpha*(1-r)**n]+=comb(D,n)*th**n*(1-th)**(D-n)/sig
    assert all(norm(G,zg).get(x,0)==w for x,w in W.items())
    assert sum(W.values())==1
    t=lambda j:comb(m,j)*a**(m-j)*b**j
    ep=D*th/(L+1); epp=D*u/((L+1)*v); lam=D*D*u*u/((L+1)*v*v)
    distance=tv(norm(M,z),W)
    assert distance<=1-zg/z<= (1 if an else 2)*ep/(1-ep)
    if D==0: assert distance==0
    if D and ap*(L+1)*(1-r)**D>1: assert distance>=t(D-1)/z>=ep*(1-ep)/2
    tau=lambda d:comb(m,d)*u**(m-d)*v**d
    pts=[]
    for d in range(D+1):
        pt=sum((F(factorial(m),factorial(m-d+j)*factorial(j)*factorial(d-2*j))*u**(m-d+2*j)*v**(d-2*j) for j in range(d//2+1)),F(0))
        pts.append(pt)
        ld=d*d*u*u/((m-d+1)*v*v)
        assert pt>=tau(d)
        if ld<1: assert pt<=tau(d)/(1-ld)
    mean=sum(x*w for x,w in M.items())/z
    assert mean==((ap+an)*pts[D]+2*sum(pts[:D]))/(r**L*z)
    assert sum(x*w for x,w in W.items())==bar*(1-th*r)**D
    k=v/b
    assert tau(D)/(r**L*t(D))==k**D
    assert k>1-th*r
    assert sig*t(D)<=z<=sig*t(D)*(1+ep)/(1-ep)
    if epp<1 and lam<1:
        assert (1-ep)/(1+ep)<=mean/(bar*k**D)<=(1+4*epp/(1-epp))/(1-lam)
    # Integer moments: branch-indexed reference and exact rescaling.
    for j in range(1,5):
        assert sum(x**j*w for x,w in W.items())==sum(a0**j for a0 in alphas)/sig*(1-th+th*(1-r)**j)**D
        assert sum((x*r**L)**j*w for x,w in M.items())==r**(j*L)*z*sum(x**j*w for x,w in M.items())/z
    return int(D>0 and ap*(L+1)*(1-r)**D>1),int(epp>=1),int(lam>=1)

def polynomial(res,i,n,r,negative):
    # Fix surplus i, opposite count n, and vary L. Direct selector counting.
    # When negative alpha=0, degree is i-1 and i>=1.
    vals=[]
    for L in range(i+n+2,2*(i+n+2)+3):
        q=4*L+res if res<2 else 4*L+res-4
        assert (q//2+1)//2==L
        alpha=err(q,-L if negative else L)
        deg=i if alpha else i-1
        P,N=(n,L+i) if negative else (L+i,n)
        vals.append(dfr(q,P,N,r)/r**L)
    lead=alpha*(1-r)**(i+n)/factorial(i) if alpha else r*(1-r)**(i-1+n)/factorial(i-1)
    for _ in range(deg): vals=[b-a for a,b in zip(vals,vals[1:])]
    assert vals and all(x==lead*factorial(deg) for x in vals)

def main():
    rng=Random(3027); counts=[0,0,0]; cases=0
    for q in range(4,39):
        h=q//2; L=(h+1)//2; lm=L+(err(q,-L)==0)
        for m in sorted({L,min(h,L+lm-1),min(h,L+lm-1,L+1)}):
            for p,r in [(F(1),F(1,2)),(F(1,2),F(1,3)),(F(3,4),F(9,10)),(F(1,19),F(1,11)),(F(1),F(99,100))]:
                v=check(q,m,p,r); counts=[x+y for x,y in zip(counts,v)]; cases+=1
    for _ in range(80):
        q=rng.randrange(12,65); h=q//2; L=(h+1)//2; lm=L+(err(q,-L)==0)
        m=rng.randint(L,min(L+lm-1,h))
        d=rng.randint(2,15); p=F(rng.randint(1,d),d)
        d=rng.randint(2,15); r=F(rng.randint(1,d-1),d)
        v=check(q,m,p,r); counts=[x+y for x,y in zip(counts,v)]; cases+=1
    poly=0
    for res in range(4):
        for negative in (False,True):
            for i in range(4):
                if negative and res==1 and i==0: continue
                for n in range(3):
                    for r in (F(1,3),F(3,4)):
                        polynomial(res,i,n,r,negative); poly+=1
    print(f'TEST ONLY PASS: {cases} exact T2/T3 domains; T2c active {counts[0]}; epsilon-prime >=1: {counts[1]}; lambda>=1: {counts[2]}; {poly} T4 finite-difference polynomial checks')
if __name__=='__main__': main()
