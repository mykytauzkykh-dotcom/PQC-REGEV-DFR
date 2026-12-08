from itertools import product
from collections import Counter
from random import Random

def cyc(q,x):
    return min(x%q,(-x)%q)

def dec(q,d):
    return int(cyc(q,d)>=cyc(q,d-q//2))

def f2(q,s):
    return dec(q,s)+(1-dec(q,s+q//2))

def threshold(q):
    l=(q-2)//4+1
    return l,l+(q%4==1)

def criterion(q,e,raw=False):
    r=list(e) if raw else [x%q if x%q<=q//2 else x%q-q for x in e]
    l,lm=threshold(q)
    return sum(max(x,0) for x in r)>=l or sum(max(-x,0) for x in r)>=lm

def num(q,e,a,b):
    # residue DP via independent convolution, not Boolean masks
    p={0:1}
    for x in e:
        n=Counter()
        for s,w in p.items():
            n[s]+=(b-a)*w
            n[(s+x)%q]+=a*w
        p=n
    assert sum(p.values())==b**len(e)
    return sum(w*f2(q,s) for s,w in p.items())

def test(qs,ns,limits,a,b,raw=False):
    n=0
    for q in qs:
        for m in ns:
            lo,hi=limits(q)
            for e in product(range(lo,hi+1),repeat=m):
                assert (num(q,e,a,b)>0)==criterion(q,e,raw),(q,e,a,b,raw)
                n+=1
    return n

if __name__=='__main__':
    tests=[test(range(4,13),range(3),lambda q:(-q-2,q+2),1,2),
           test(range(4,10),range(4),lambda q:(-q-2,q+2),1,3),
           test(range(4,10),[4],lambda q:(-(q//2),q//2),1,2,True)]
    print('Matched Lean regression ranges:',tests,'total',sum(tests))
    assert tests==[4407,40900,19174]
    n=0
    for q in range(4,501):
        l,lm=threshold(q)
        ap=2 if q%4==2 else 1
        am=[1,0,2,2][q%4]
        for s in range(-(q//2),q//2+1):
            expected=0 if -l<s<l else ap if s==l else am if s==-l else 2
            assert f2(q,s)==expected,(q,s)
            n+=1
    print('Step form independently checked:',n)
    rng=Random(301)
    for _ in range(10000):
        q=rng.randrange(4,151); m=rng.randrange(0,18); b=rng.randrange(2,31); a=rng.randrange(1,b)
        e=[rng.randrange(-4*q,4*q+1) for i in range(m)]
        assert (num(q,e,a,b)>0)==criterion(q,e),(q,e,a,b)
    print('Random extended cases:',10000)
    assert num(4,[4],1,2)==0 and criterion(4,[4],True) and not criterion(4,[4])
    print('All independent tests: PASS, zero mismatches')
