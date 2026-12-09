"""Independent finite arithmetic check for P2/P3 and preparation for T2/T3. TEST ONLY."""
from collections import defaultdict
from fractions import Fraction as F
from random import Random
from math import comb
from itertools import product
r=Random(3026)
def dec(q,x):
    ds=[min((x-c)%q,(c-x)%q) for c in (0,q//2)]
    return int(ds[1]<=ds[0])
def fbit(q,s,bit): return int(dec(q,s+bit*(q//2))!=bit)
def params(q):
    h=q//2;c=q-h;L=(q-2)//4+1
    return L,L+(q%4==1),(L,(c+1)//2),(c//2+1,h//2+1),F(fbit(q,L,0)+fbit(q,L,1),2),F(fbit(q,-L,0)+fbit(q,-L,1),2)
def dfr(q,e,rho):
    den=rho.denominator; num=rho.numerator
    d={0:1}
    for x in e:
        a=defaultdict(int)
        for s,w in d.items(): a[s]+=w*(den-num);a[s+x]+=w*num
        d=a
    DD=den**len(e)
    p=[F(sum(w*fbit(q,s,bit) for s,w in d.items()),DD) for bit in (0,1)]
    return p[0],p[1],sum(p)/2,{s:F(w,DD) for s,w in d.items()}
def coeff(P,N,j,v):
    return sum((F(comb(P,i)*comb(N,j-i))*v**(P-i+j-i)*(1-v)**(i+N-(j-i)) for i in range(P+1) if 0<=j-i<=N),F(0))
def hformula(q,P,N,v):
    L,Lm,_,_,ap,am=params(q)
    if P<L and N<Lm:return F(0)
    if P>=L:t=P-L;alpha=ap
    else:P,N=N,P;t=P-L;alpha=am
    return alpha*coeff(P,N,t,v)+sum((coeff(P,N,j,v) for j in range(t)),F(0))
n=0
for q in range(4,251):
    L,Lm,t0,t1,ap,am=params(q)
    for s in range(-(q//2),q//2+1):
        for bit,(a,b) in enumerate((t0,t1)):
            assert fbit(q,s,bit)==(s>=a or s<=-b); n+=1
for _ in range(5000):
    q=r.randrange(4,120); B=r.randrange(1,5);m=r.randrange(min(q//2//B,10)+1)
    e=[r.randrange(-B,B+1) for _ in range(m)]; b=r.randrange(2,13); v=F(r.randrange(1,b),b)
    L,Lm,t0,t1,ap,am=params(q); a0,a1,a,d=dfr(q,e,v)
    U=sum(max(x,0) for x in e);V=sum(max(-x,0) for x in e)
    for bit,t in zip((a0,a1),(t0,t1)): assert (bit>0)==(U>=t[0] or V>=t[1])
    assert (a==0)==(max(a0,a1)==0)
    assert a==ap*d.get(L,0)+am*d.get(-L,0)+sum(w for s,w in d.items() if abs(s)>L)
    if m*B<L+Lm: assert not(U>=L and V>=Lm)
for _ in range(5000):
    q=r.randrange(4,101);L,Lm,*_=params(q);m=r.randrange(min(q//2,L+Lm-1,20)+1)
    P=r.randrange(m+1);N=r.randrange(m-P+1)
    e=[1]*P+[-1]*N+[0]*(m-P-N)
    b=r.randrange(2,13);v=F(r.randrange(1,b),b)
    assert dfr(q,e,v)[2]==hformula(q,P,N,v)
print('P2/P3 TEST ONLY:',n,'literal bit checks; 5000 bounded fixed-key groups; 5000 independent H coefficient groups; no mismatches')
# T2/T3 finite exact formulas and bounds, no asymptotic proof.
for _ in range(400):
    q=r.randrange(4,65);L,Lm,_,_,ap,am=params(q)
    m=r.randrange(L,min(q//2,L+Lm-1)+1);Dlt=m-L
    p=r.choice([F(1,5),F(1,2),F(4,5),F(1)])
    v=r.choice([F(1,5),F(1,2),F(4,5)])
    a=p/2;b=1-a; theta=a/b
    dist=defaultdict(F);good=defaultdict(F);massD=massG=F(0);E=F(0)
    for P in range(m+1):
        for N in range(m-P+1):
            Z=m-P-N; w=comb(m,P)*comb(m-P,N)*a**(P+N)*(1-p)**Z
            if not w:continue
            if P<L and N<Lm: continue
            W=dfr(q,[1]*P+[-1]*N+[0]*Z,v)[2]/v**L
            if W:
                assert P>=L or N>=Lm
                massD+=w;dist[W]+=w;E+=w*W
                if P==L or (N==L and am>0): massG+=w;good[W]+=w
    sigma=1+int(am>0); ref=defaultdict(F)
    for alpha in [ap]+([am] if am else []):
        for j in range(Dlt+1):
            ref[alpha*(1-v)**j]+=F(comb(Dlt,j),sigma)*theta**j*(1-theta)**(Dlt-j)
    assert {k:w/massG for k,w in good.items() if w}=={k:w for k,w in ref.items() if w}
    tv=sum(abs(dist[k]/massD-ref[k]) for k in set(dist)|set(ref))/2
    eps=Dlt*theta/(m-Dlt+1)
    assert tv<=1-massG/massD
    if eps<1:
        assert 1-massG/massD<=(1 if am else 2)*eps/(1-eps)
        if Dlt>=1 and ap*(L+1)*(1-v)**Dlt>1: assert tv>=eps*(1-eps)/2
    # exact conditional mean from unconditional S; independent convolution of thinned key noise
    u=v*a; law={0:F(1)}
    for i in range(m):
        t=defaultdict(F)
        for s,w in law.items():
            for x,z in [(-1,u),(0,1-2*u),(1,u)]:t[s+x]+=w*z
        law=t
    assert E/massD==((ap+am)*law.get(L,0)+2*sum(w for s,w in law.items() if s>L))/(v**L*massD)
    ep2=Dlt*u/((m-Dlt+1)*(1-2*u));lam=Dlt**2*u*u/((m-Dlt+1)*(1-2*u)**2)
    if eps<1 and ep2<1 and lam<1:
        ratio=(E/massD)/((ap+am)/sigma*((1-2*u)/b)**Dlt)
        assert (1-eps)/(1+eps)<=ratio<=(1+4*ep2/(1-ep2))/(1-lam)
print('T2/T3 finite preparations: 400 exact conditional-law, TV and mean groups; no mismatches')
