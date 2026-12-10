#!/usr/bin/env python3
"""TEST ONLY. Independent exact pattern and exponent checks, no project imports."""
from fractions import Fraction as F
from math import comb, factorial
from collections import defaultdict
from itertools import combinations_with_replacement
from random import Random

def dec(q,x):
    d=lambda y: min(y%q,(-y)%q)
    return int(d(x-q//2)<=d(x))
def err(q,x):
    return F(dec(q,x)+1-dec(q,x+q//2),2)
def law(e,r):
    D={0:F(1)}
    for v in e:
        N=defaultdict(F)
        for x,w in D.items():
            N[x]+=w*(1-r); N[x+v]+=w*r
        D=N
    return D
def dfr(q,e,r):
    return sum(w*err(q,x) for x,w in law(e,r).items())
def q_for(L,c):
    return 4*L+c if c<2 else 4*L+c-4
def patterns(B,D):
    for t in range(D+1):
        for pi in combinations_with_replacement(range(-B,B),t):
            delta=sum(B-max(v,0) for v in pi)
            if delta<=D: yield pi,delta
def check(B,D,c,pi,delta,r,m,negative):
    t=len(pi); L=m*B-D; q=q_for(L,c)
    alpha=err(q,-L if negative else L)
    budget=D-int(alpha==0)
    sign=-1 if negative else 1
    e=[sign*B]*(m-t)+[sign*v for v in pi]
    dist=law(pi,r)
    coeff=[]
    for K in range(m-t+1):
        g=sum(w*(alpha if z==0 else int(z>0)) for v,w in dist.items()
              for z in [D-B*t-B*K+v])
        coeff.append(g)
    k=(budget-delta)//B
    assert all(g==0 for K,g in enumerate(coeff) if K>k)
    if k>=0:
        assert coeff[k]>0
    direct=dfr(q,e,r)/r**m
    expansion=sum(comb(m-t,K)*((1-r)/r)**K*r**(-t)*g for K,g in enumerate(coeff))
    assert direct==expansion
    if k<0: assert direct==0
    if t==D and alpha>0: assert direct==alpha
    if delta==t and (D-t)%B==0 and alpha>0:
        assert coeff[(D-t)//B]==alpha*r**t
    return 1
def main():
    rng=Random(3028)
    count=0
    for B in range(2,5):
        for D in range(7):
            ps=list(patterns(B,D))
            for pi,delta in (ps if len(ps)<=60 else rng.sample(ps,60)):
                for c in range(4):
                    for negative in (False,True):
                        count+=check(B,D,c,pi,delta,rng.choice([F(1,13),F(1,2),F(12,13)]),D+3,negative)
    expo=0
    for B in range(2,12):
        for D in range(25):
            for t in range(D+1):
                for delta in range(t,D+1):
                    k=(D-delta)//B; d=D-t; u=delta-t
                    assert (k==d//B)==(u<=d%B)
                    for j in range(1,B+4):
                        mx=D+max(0,j-B)*(D//B)
                        a=t+j*k
                        want=(t==D if j<B else (t==delta and d%B==0) if j==B else (t==delta and d==B*(D//B)))
                        assert a<=mx and (a==mx)==want
                        if delta<D: assert t+j*((D-1-delta)//B)<mx
                        expo+=1
    # Exact leading critical and supercritical mass factors, full and sparse laws.
    constants=0
    for B in range(2,6):
        for D in range(11):
            for j in [B,B+1,B+3]:
                a,b,r=F(1,7),F(2,7),F(2,5)
                kstar=D//B
                vals=[]
                for k in range(kstar+1):
                    if j>B and k!=kstar: continue
                    t=D-k*B
                    mass_lead=F(1,factorial(t))*a**(-t)*b**t
                    dfr_lead=F(1,factorial(k))*((1-r)/r)**k
                    normal=F(1,factorial(D))*a**(-D)*b**D
                    vals.append(mass_lead*dfr_lead**j/normal)
                printed=sum(F(factorial(D),factorial(D-k*B)*factorial(k)**j)*(a/b)**(k*B)*((1-r)/r)**(k*j) for k in (range(kstar+1) if j==B else [kstar]))
                assert sum(vals)==printed
                if j==B: assert (printed>1)==(D>=B)
                constants+=1
    print(f'TEST ONLY PASS: {count} direct pattern/branch identities; {expo} exponent checks; {constants} leading-factor checks')
if __name__=='__main__': main()
