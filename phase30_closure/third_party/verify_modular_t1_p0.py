"""Independent exact checks. Python standard library only."""
import argparse, csv, itertools, math, random, re, zipfile
from fractions import Fraction

def center(x,q):
    r=x%q
    return r-q if r>q//2 else r

def dec(x,q):
    def dist(y):
        r=y%q
        return min(r,q-r)
    return int(dist(x)>=dist(x-q//2))

def thresholds(q):
    h=q//2
    c=q-h
    return (h+1)//2, (h+1)//2 + int(q%4==1)

def predicted(e,q):
    L,M=thresholds(q)
    r=[center(x,q) for x in e]
    return sum(max(x,0) for x in r)>=L or sum(max(-x,0) for x in r)>=M

def oracle(e,q):
    reached={0}
    for x in e:
        reached |= {(r+x)%q for r in reached}
    return any(dec(s,q)!=0 or dec(s+q//2,q)!=1 for s in reached)

def check_keys():
    n=0
    for q in range(4,25):
        for m in range(1,4):
            for e in itertools.product(range(q),repeat=m):
                assert predicted(e,q)==oracle(e,q),(q,e)
                n+=1
    rng=random.Random(3017)
    for _ in range(20000):
        q=rng.randrange(4,101)
        e=[rng.randrange(-4*q,4*q+1) for _ in range(rng.randrange(0,31))]
        assert predicted(e,q)==oracle(e,q),(q,e)
        n+=1
    return n

def law(label):
    if label.startswith('CBD('):
        B=int(re.search(r'\d+',label).group())
        return {i:math.comb(2*B,B+i) for i in range(-B,B+1)},4**B
    if label.startswith('U('):
        B=int(re.search(r'\d+',label).group())
        return {i:1 for i in range(-B,B+1)},2*B+1
    if label=='sparse{-2,0,2}':
        return {-2:1,0:1,2:1},3
    raise ValueError(label)

def power_sums(weights,limit,m):
    # k selected positive magnitudes; sum integer coefficients of A(z)^k
    # through degree limit. All magnitudes are >=1.
    kmax=min(limit,m)
    row=[1]+[0]*limit
    out=[1]
    for k in range(1,kmax+1):
        nxt=[0]*(limit+1)
        for v,w in weights.items():
            for s in range(v,limit+1):
                nxt[s]+=w*row[s-v]
        row=nxt
        out.append(sum(row))
    return out

def exact_p0(weights,D,m,q):
    w={}
    for v,n in weights.items():
        c=center(v,q)
        w[c]=w.get(c,0)+n
    L,M=thresholds(q)
    P=power_sums({v:n for v,n in w.items() if v>0},L-1,m)
    N=power_sums({-v:n for v,n in w.items() if v<0},M-1,m)
    z=[w.get(0,0)**i for i in range(m+1)]
    num=0
    for i,pi in enumerate(P):
        for j,nj in enumerate(N[:m-i+1]):
            num+=math.comb(m,i)*math.comb(m-i,j)*pi*nj*z[m-i-j]
    return Fraction(num,D**m)

def check_mass():
    n=0
    for q in range(4,14):
        for m in range(1,5):
            for label in ('CBD(1)','CBD(2)','U(1)','sparse{-2,0,2}'):
                w,D=law(label)
                num=sum(math.prod(w[i] for i in e) for e in itertools.product(w,repeat=m) if not oracle(e,q))
                assert exact_p0(w,D,m,q)==Fraction(num,D**m),(q,m,label)
                n+=1
    return n

def main():
    cli=argparse.ArgumentParser()
    cli.add_argument('archive')
    cli.add_argument('output')
    args=cli.parse_args()
    print('KEY_CASES',check_keys(),'MISMATCHES 0',flush=True)
    print('MASS_CASES',check_mass(),'MISMATCHES 0',flush=True)
    with zipfile.ZipFile(args.archive) as z:
        rows=list(csv.DictReader(z.read('MATHCRYPT_PQC_RESEARCH/PERKEY_P0_CERTIFIED.csv').decode().splitlines()))
    out=[]
    for row in rows:
        m,q=int(row['m']),int(row['q'])
        w,D=law(row['law'])
        value=exact_p0(w,D,m,q)
        lo,hi=map(Fraction,(row['P0_lo_exact_repr'],row['P0_hi_exact_repr']))
        scope='outside_mB_le_h' if m*max(map(abs,w))>q//2 else 'inside_mB_le_h'
        out.append(dict(law=row['law'],m=m,q=q,scope=scope,p0_exact=str(value),p0_decimal=format(float(value),'.17g'),archived_lower=str(lo),archived_upper=str(hi),inside=lo<=value<=hi))
    with open(args.output,'w') as f:
        wr=csv.DictWriter(f,fieldnames=list(out[0]));wr.writeheader();wr.writerows(out)
    for scope in ('inside_mB_le_h','outside_mB_le_h'):
        a=[r for r in out if r['scope']==scope]
        print(scope,len(a),'inside',sum(r['inside'] for r in a))
    print('TOTAL',len(out),'inside',sum(r['inside'] for r in out))
    assert all(r['inside'] for r in out)
if __name__=='__main__':
    main()
