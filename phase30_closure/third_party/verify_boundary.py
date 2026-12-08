"""Exact rational verification for the bounded-noise boundary model. No third-party dependencies."""
from fractions import Fraction as F
from itertools import product
from math import comb, prod, factorial
import csv, json
from pathlib import Path

def decoder(v,q):
    def dist(v):
        v %= q
        return min(v,q-v)
    return int(dist(v)>=dist(v-q//2))

def brute_g(e,q):
    m=len(e)
    bad=0
    for r in product((0,1), repeat=m):
        s=sum(a*b for a,b in zip(e,r))
        bad+=sum(decoder(s+mu*(q//2),q)!=mu for mu in (0,1))
    return F(bad,2**(m+1))

def poly_mass(poly,m,d):
    v=[F(1)]+[F(0)]*d
    for _ in range(m):
        v=[sum(v[j-i]*poly.get(i,F(0)) for i in range(j+1)) for j in range(d+1)]
    return sum(v)

def formulas(law,m,d):
    B=max(law)
    K={}; A={}
    for e,p in law.items():
        i=B-max(e,0)
        K[i]=K.get(i,F(0))+p
        i=B-e
        A[i]=A.get(i,F(0))+p/2
    A[B]=A.get(B,F(0))+F(1,2)
    return 2*poly_mass(K,m,d),2*poly_mass(A,m,d)

def ternary_g(e,d):
    m=len(e); P=e.count(1); N=e.count(-1); L=m-d
    if max(P,N)<L: return F(0)
    return F(sum(comb(P+N,i) for i in range(max(P,N)-L+1)),2**(P+N))

def ternary_scaled_moment(m,d,p,k):
    r=(1-2*p)/(1-p)
    ws=[F(comb(m,j))*p**(m-j)*(1-p)**j for j in range(d+1)]
    total=sum(ws)
    return sum(w*sum(F(comb(j,z))*r**z*(1-r)**(j-z)*(2**z*sum(comb(m-z,i) for i in range(d-j+1)))**k for z in range(j+1)) for j,w in enumerate(ws))/total

def main():
    laws=[{-1:F(1,4),0:F(1,2),1:F(1,4)}, {-1:F(1,3),0:F(1,3),1:F(1,3)},
          {-2:F(1,10),-1:F(1,5),0:F(2,5),1:F(1,5),2:F(1,10)},
          {-2:F(1,4),0:F(1,2),2:F(1,4)}]
    configurations=keys=0
    for law in laws:
      B=max(law)
      for m in range(2,8 if B==1 else 5):
        for d in range(m*B):
          L=m*B-d; q=4*L-2
          if L<2 or m*B>2*L-1 or 2*L<=m*B: continue
          w=a=F(0); moments=[F(0) for _ in range(3)]
          for e in product(law,repeat=m):
            g=brute_g(e,q); weight=prod(law[x] for x in e)
            assert bool(g)==(max(sum(max(x,0) for x in e),sum(max(-x,0) for x in e))>=L)
            if B==1: assert g==ternary_g(e,d)
            w+=weight*bool(g); a+=weight*g; keys+=1
            if B==1:
                for k in range(1,4): moments[k-1]+=weight*(2**m*g)**k
          assert (w,a)==formulas(law,m,d),(m,d,law,w,a)
          if B==1:
            for k in range(1,4):
                assert moments[k-1]/w==ternary_scaled_moment(m,d,law[1],k)
          configurations+=1
    rows=[]
    for p in (F(1,4),F(1,3)):
      for d in (1,2,3):
        for m in (16,32,64,128,256,512,1024):
          mean=ternary_scaled_moment(m,d,p,1)
          second=ternary_scaled_moment(m,d,p,2)
          coeff=(p/(1-p))**d/F(factorial(d))
          rows.append(dict(p=str(p),d=d,m=m,scaled_mean=float(mean),mean_limit=2**d,second_moment=float(second),second_normalized=float(second/(m**d)),second_limit=float(coeff)))
    path=Path(__file__).parent
    with (path/'boundary_convergence.csv').open('w') as f:
      writer=csv.DictWriter(f,fieldnames=rows[0]);writer.writeheader();writer.writerows(rows)
    result=dict(exact_configurations=configurations,exact_key_cases=keys,failed=0,asymptotic_data_rows=len(rows),method='brute modular decoder vs exact polynomial and ternary formulas; asymptotic table ratios evaluated from rational formulas')
    (path/'verification_results.json').write_text(json.dumps(result,indent=2))
    print(json.dumps(result,indent=2))
if __name__=='__main__':main()
