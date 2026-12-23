"""Nested threshold languages and exact shell selection. All decisions use integers."""
from fractions import Fraction as F
from math import ceil, floor, isqrt
from collections import Counter
from functools import lru_cache
from trellis import build_min_trellis

def check(ok, msg):
    if not ok:
        raise ValueError(msg)

def bands(src,n,cost,z):
    b = max(cost)
    if z=='none':
        return [(0,n*b+1)]*(n+1)
    mu = F(sum(w*c for w,c in zip(src.weights,cost)),src.denom)
    var = F(sum(w*c*c for w,c in zip(src.weights,cost)),src.denom)-mu**2
    out=[None]
    for r in range(n-1,0,-1):
        d=1+isqrt(ceil(F(z)**2*var*r)-1)
        out.append((max(0,floor(mu*r)-d),ceil(mu*r)+d))
    return out+[(0,n*b+1)]

# The width envelope and the observed number of live states are distinct.
# A 170-symbol word with max cost 82 needs 2 + 169*(170*82+3) cells
# in the envelope. The trellis budget below remains independently enforced.
ENVELOPE_LIMIT=2400000
RAW_STATE_LIMIT=2000000

def layout(src,n,h,z,K,mode='band'):
    # Pruning the top would break nesting. "upper" disables that clamp instead.
    check(2<=n<=200 and 1<=K<src.q**n and h[0]==0 and 0<max(h)<=100,'domain')
    check(mode in ('band','upper','q2','q4'), 'mode')
    check(mode=='band' or ((mode=='upper')==(z!='none')), 'band/quantizer')
    costs=tuple(h[c] for c in src.class_of_symbol())
    dmax=max(costs)
    step=int(mode[1:]) if mode.startswith('q') else 1
    band=bands(src,n,costs,z)
    limit=band[1][1]+dmax if z!='none' and mode=='band' else n*(dmax+step-1)+1
    if mode=='upper' or z=='none':
        band=[None]+[(lo,limit) for lo,_ in band[1:]]
        if mode=='upper':
            limit+=max(l for l,_ in band[1:])
            band=[None]+[(lo,limit) for lo,_ in band[1:]]
    bound=1+max(hi-low+1 for low,hi in band[1:n])
    required=2+sum(hi-low+2 for low,hi in band[1:n])
    return costs,step,band,limit,bound,required

def construct(src,n,h,z,K,mode='band',cap=RAW_STATE_LIMIT):
    costs,step,band,limit,bound,required=layout(src,n,h,z,K,mode)
    if required>ENVELOPE_LIMIT:
        raise ValueError(f'preallocation guard n={n}, h={h}, z={z}, required={required}, limit={ENVELOPE_LIMIT}')
    mult=list(Counter(costs).items())
    def move(t,x,c):
        if x<0: return -1
        y=x-c
        if t==n: return int(y>0) if y>0 else -1
        lo,hi=band[t]
        if y<lo: return -1
        return min(y-y%step,hi)
    @lru_cache(None)
    def count(t,x):
        if x<0: return 0
        if t==n: return 1
        return sum(m*count(t+1,move(t+1,x,c)) for c,m in mult)
    try:
        high=count(0,limit)
        plateau=high<=K
        if plateau:
            theta=limit
        else:
            lo,hi=0,limit
            while hi-lo>1:
                m=(lo+hi)//2
                if count(0,m)<=K: lo=m
                else: hi=m
            theta=lo
        base=count(0,theta)
        upper=base if plateau else count(0,theta+1)
        take=0 if plateau else K-base
        check((plateau and base<=K) or base<=K<upper,'threshold bracket')
        x,y=theta,theta+1
        boundary=[]
        if take:
            rank=take
            for t in range(1,n+1):
                for a,c in enumerate(costs):
                    p,q=move(t,x,c),move(t,y,c)
                    delta=count(t,q)-count(t,p)
                    check(delta>=0,'nesting')
                    if rank<=delta:
                        x,y=p,q
                        boundary.append(a)
                        break
                    rank-=delta
                else: raise ValueError('unrank')
            check(x<0 and y==1 and rank==1,'last word')
        cache_size=count.cache_info().currsize
    finally:
        count.cache_clear()
    class Spec:
        def __init__(self):
            self.n,self.q,self.denom=n,src.q,src.denom
        def weight(self,a): return src.weights[a]
        def start(self): return (theta,theta+1) if take else theta
        def step(self,t,s,a):
            c=costs[a]
            if isinstance(s,tuple):
                lo,hi=s
                if a==boundary[t] and t+1<n:
                    return move(t+1,lo,c),move(t+1,hi,c)
                s=hi if a<=boundary[t] else lo
            v=move(t+1,s,c)
            return v if v>=0 else None
        def accept(self,s): return s==1
    mt=build_min_trellis(Spec(),max_raw_states=cap)
    check(mt.size()==base+take<=K and mt.width()<=bound,'width or size')
    return dict(h=list(h),z=z,mode=mode,theta=theta,limit=limit,plateau=plateau,
                base=base,upper=upper,take=take,beta=boundary,size=mt.size(),slack=K-mt.size(),
                W=mt.width(),bound=bound,V=str(mt.coverage()),states=mt.total_states(),
                counter_bits=mt.counter_bits(),cells=cache_size),mt
