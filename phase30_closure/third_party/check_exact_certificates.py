"""Recompute the 100 finite-noise exact certificates via independent linear convolution.
Input the archived Phase29.2 CERTIFIED_DFR_RESULTS.json. Check archived outward float bounds only;
archived exact rationals are not all serialized. No claim of reproducing 80 interval certificates.
"""
from fractions import Fraction as F
from math import comb
from functools import lru_cache
import json,sys,re
@lru_cache(None)
def dist(label,m):
    B=int(re.search(r'\d+',label)[0]); w=[comb(2*B,i) for i in range(2*B+1)] if label.startswith('CBD') else [1]*(2*B+1)
    d=sum(w); w[B]+=d; d*=2
    a=[1]
    for _ in range(m):
        z=[0]*(len(a)+2*B)
        for j,v in enumerate(w):
            for i,x in enumerate(a): z[i+j]+=x*v
        a=z
    assert sum(a)==d**m
    return B,a,d**m

def exact(label,m,q):
    B,a,D=dist(label,m); h=q//2
    def cyc(z): z%=q; return min(z,q-z)
    def dec(z): return int(cyc(z)>=cyc(z-h))
    fw=[int(dec(s)!=0)+int(dec(s+h)!=1) for s in range(q)]
    return F(sum(x*fw[(i-B*m)%q] for i,x in enumerate(a)),2*D)

def main(path):
    records=json.load(open(path))['configurations']; data=[]
    for r in records:
        if r['status']!='exact_rational': continue
        x=exact(r['label'],r['m'],r['q']); lo,hi=F(r['cert_lower_float_down']),F(r['cert_upper_float_up'])
        data.append(dict(label=r['label'],m=r['m'],q=r['q'],inside=lo<=x<=hi,zero=x==0,numerator=str(x.numerator),denominator=str(x.denominator)))
    print(json.dumps(dict(rows=len(data),failures=sum(not r['inside'] for r in data),scope='Exact rational recomputation checked against archived outward binary64 endpoints; interval certificates excluded',results=data),indent=2))
    assert all(r['inside'] for r in data)
if __name__=='__main__': main(sys.argv[1])
