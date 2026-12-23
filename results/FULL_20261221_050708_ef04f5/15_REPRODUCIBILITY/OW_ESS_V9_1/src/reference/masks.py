"""Exact minimisation by incremental enumeration of residual masks.
One checkpoint per lexicographic subtree. No output used as solver input."""
from collections import Counter,defaultdict
from itertools import combinations
from time import perf_counter
from math import comb
from bench import check,P
from shells import cached
from direct import get_profile
from study import codec
from statistics import median
from fractions import Fraction as F

def score(words,n):
    tt=codec(words,n,3)[0]
    prof=[len(x[0]) for x in tt[1:]]
    return (max(prof),sum(prof),sum(k>=0 for rows,_ in tt for row in rows for k in row)),prof

def grouped(B,D,G,m,n):
    best=None; H=Counter();t=perf_counter()
    for mask in range(1<<len(G)):
        if sum(len(v) for j,v in enumerate(G) if mask>>j&1)!=m:continue
        ix=tuple(sorted(a for j,v in enumerate(G) if mask>>j&1 for a in v))
        C=B+[D[i] for i in ix]
        key,p=score(C,n)
        H[key[0]]+=1
        if best is None or (key,ix)<best[:2]:best=(key,ix,p)
    check(best is not None,'G empty')
    return dict(score=list(best[0]),ids=list(best[1]),profile=best[2],hist=sorted([k,v] for k,v in H.items()),count=sum(H.values()),seconds=perf_counter()-t)

def chunks(c,r,cap,prefix=(),a=0):
    if comb(c-a,r)<=cap:
        yield prefix,a,r
    else:
        for v in range(a,c-r+1):yield from chunks(c,r-1,cap,prefix+(v,),v+1)
def engine(B,D,n,invert):
    # Each slot holds one live prefix. Counts of distinct nonempty residuals
    # and outgoing letter classes give widths and number of trellis arcs.
    Bset=set(B);updates=[[] for _ in D];ws=[];degree=0
    for j in range(n):
        masks=defaultdict(int);bits={};letters=defaultdict(int)
        for x in B+D:
            suffix=x[j:]
            bit=1<<bits.setdefault(suffix,len(bits))
            letters[x[j]]|=bit
            if invert or x in Bset:masks[x[:j]]|=bit
        keys={x[:j] for x in B+D}
        index={k:i for i,k in enumerate(sorted(keys))}
        rows=[masks[k] for k in sorted(keys)]
        freq=Counter(rows);freq[0]=0
        ws.append(len(freq)-1)
        masks_by_letter=list(letters.values())
        deg={k:sum(bool(k&v) for v in masks_by_letter) for k in freq}
        degree+=sum(deg.values())
        for i,x in enumerate(D):
            updates[i].append((j,index[x[:j]],1<<bits[x[j:]],rows,freq,deg,masks_by_letter))
    def toggle(i):
        nonlocal degree
        for j,k,b,rows,freq,deg,ll in updates[i]:
            old=rows[k];new=old^b;rows[k]=new
            if old:
                if freq[old]==1:
                    del freq[old];ws[j]-=1;degree-=deg.pop(old)
                else:freq[old]-=1
            if new:
                if new not in freq:
                    ws[j]+=1
                    val=sum(1 for mask in ll if new&mask)
                    deg[new]=val;degree+=val;freq[new]=1
                else:freq[new]+=1
    def vals():return (max(ws),sum(ws)-1,degree)
    return toggle,vals,ws

