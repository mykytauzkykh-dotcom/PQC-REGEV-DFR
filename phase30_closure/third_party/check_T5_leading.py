"""Independent leading-coefficient check of the fixed-deficit pattern argument.
Exact rationals; integer moments. Finite check of algebra, not proof of limits.
No imports from Claude's code. 2026-12-07.
"""
from fractions import Fraction as F
from math import factorial, comb
from collections import Counter
from itertools import combinations_with_replacement, product
import json

def alpha(q):
    h=q//2; L=(q-2)//4+1
    def dist(z):
        z%=q; return min(z,q-z)
    def dec(z): return int(dist(z)>=dist(z-h))
    return tuple(F(int(dec(x)!=0)+int(dec(x+h)!=1),2) for x in (L,-L))

def patterns(B,D,law):
    vals=[v for v,p in law.items() if p and v!=B]
    for t in range(D+1):
        for pi in combinations_with_replacement(vals,t):
            delta=sum(B-max(v,0) for v in pi)
            if delta<=D: yield pi,delta

def leading_classes(B,D,law,rho,residue):
    # Pick m large enough that failing sums cannot reach the opposite branch.
    m=2*D+30; L=m*B-D; q=next(q for q in range(4*L-2,4*L+2) if q%4==residue)
    ap,am=alpha(q); h=q//2
    out=[]
    for a in (ap,am):
        # a=0: first nonzero negative failure is at L+1, with weight 1.
        ds=D-int(a==0); a0=a or F(1)
        if ds<0: continue
        for pi,delta in patterns(B,ds,law):
            t=len(pi); k=(ds-delta)//B
            prob=F(1)
            for v,n in Counter(pi).items(): prob*= (law[v]/law[B])**n/factorial(n)
            g=F(0)
            for r in product((0,1),repeat=t):
                j=sum(r); surplus=ds-B*t-B*k+sum(x*b for x,b in zip(pi,r))
                w=F(0) if surplus<0 else a0 if surplus==0 else F(1)
                g+=w*rho**j*(1-rho)**(t-j)
            lead=g/rho**t*((1-rho)/rho)**k/factorial(k)
            assert lead>0
            out.append((t,k,prob,lead))
    return out,ap,am

def test():
    cnt=0; cases=0; pattern_count=0
    for B in (2,3,4):
        laws=[{v:F(1,2*B+1) for v in range(-B,B+1)},
              {v:F(comb(2*B,B+v),2**(2*B)) for v in range(-B,B+1)},
              {v:F(1,4) for v in (-B,1-B,B-1,B)}]
        for law,rho,r,D in product(laws,(F(1,3),F(1,2),F(3,4)),range(4),range(B+3)):
            rows,ap,am=leading_classes(B,D,law,rho,r); cases+=1; pattern_count+=len(rows)
            sig=1+int(am>0); alphas=[ap]+([am] if am else [])
            max_t=max(t for t,k,p,w in rows)
            den=sum(p for t,k,p,w in rows if t==max_t)
            assert max_t==D and den==sig*(law[B-1]/law[B])**D/factorial(D); cnt+=1
            for s in sorted({1,B-1,B,B+1,B+2}):
                max_exp=max(t+s*k-D for t,k,p,w in rows)
                c=sum(p*w**s for t,k,p,w in rows if t+s*k-D==max_exp)/den
                ea=sum(a**s for a in alphas)/sig; K=D//B; lam=law[B]/law[B-1]; u=(1-rho)/rho
                if s<B or D<B: expected_exp,expected_c=0,ea
                elif s==B: expected_exp,expected_c=0,ea*sum(F(factorial(D),factorial(D-k*B)*factorial(k)**B)*(lam*u)**(k*B) for k in range(K+1))
                else: expected_exp,expected_c=K*(s-B),ea*F(factorial(D),factorial(D-K*B)*factorial(K)**s)*lam**(K*B)*u**(K*s)
                assert (max_exp,c)==(expected_exp,expected_c),(B,D,r,rho,s,max_exp,c,expected_exp,expected_c)
                cnt+=1
    return dict(configurations=cases,pattern_count=pattern_count,checks=cnt,failed=0,scope='coefficient comparisons for finite integer orders; sparse endpoint-adjacent supports additionally checked, not original T5 claim')
if __name__=='__main__': print(json.dumps(test(),indent=2))
