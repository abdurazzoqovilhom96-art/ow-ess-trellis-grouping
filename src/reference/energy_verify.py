"""Independent constraint test: assign boundary membership bits.
A partial assignment is pruned only if w fully decided, unequal active
rows already force width >= w. All pruned subtrees carry exact counts."""
from collections import defaultdict,Counter
from itertools import combinations
from math import comb
from time import perf_counter
from bench import P,check
from shells import cached

def independent(row):
    n,k,T,b,c,m,L,N=row
    def generate(i,remaining):
        if i==0:
            if remaining==0:yield ()
            return
        for a in range(4):
            cost=((2*a+1)**2-1)//8
            if 0<=remaining-cost<=6*(i-1):
                for tail in generate(i-1,remaining-cost):yield (a,)+tail
    B={x for t in range(T) for x in generate(n,t)}
    D=sorted(generate(n,T))
    check(len(B)==b and len(D)==c and b+m==2**k and comb(c,m)==N,'separate generator')
    return B,D
def direct_score(C,n):
    W=[];arcs=0
    for j in range(n):
        dd=defaultdict(set)
        for x in C:dd[x[:j]].add(x[j:])
        rr=set(map(frozenset,dd.values()))
        arcs+=sum(len({v[0] for v in s}) for s in rr)
        if j:W.append(len(rr))
    return [max(W),sum(W),arcs],W
def check_all_G(B,D,row,g):
    n,k,T,b,c,m,L,N=row
    sets=defaultdict(list)
    for i,x in enumerate(D):
        pos=n-1
        while not x[pos]:pos-=1
        # Group by position and accumulated energy immediately BEFORE entry.
        sets[(pos,sum((2*a+1)**2 for a in x[:pos]))].append(i)
    check(len(sets)==L,'branch labels')
    groups=list(sets.values());H=Counter()
    def selections(i,need,ids):
        if need==0:yield sorted(ids)
        elif i<len(groups) and need>0:
            yield from selections(i+1,need,ids)
            yield from selections(i+1,need-len(groups[i]),ids+groups[i])
    best=None
    for ids in selections(0,m,[]):
        key,pr=direct_score(B|{D[i] for i in ids},n)
        H[key[0]]+=1
        if best is None or (key,ids)<best:best=(key,ids)
    check(best==(g['score'],g['ids']) and H==dict(g['hist']) and sum(H.values())==g['count'],'G mismatch')
def prove(row,u,g,cache,tag):
    B,D=independent(row);n,k,T,b,c,m,L,N=row
    for candidate in [u,g]:
        ids=candidate['ids']
        check(len(set(ids))==m and min(ids)>=0 and max(ids)<c,'witness')
        sc,p=direct_score(B|{D[i] for i in ids},n)
        check(sc==candidate['score'] and p==candidate['profile'],'upper witness')
    check_all_G(B,D,row,g)
    limit=u['score'][0]
    # Enumerate in alphabetical prefix order, opposite decisions from the main search.
    # On each cut, prefixes form contiguous runs of variables. Finalized rows
    # are frozensets of actual suffix tuples, not bit masks.
    marked=[[] for _ in D]
    fixed=[]
    for j in range(1,n):
        base=defaultdict(set);var=defaultdict(list)
        for x in B:base[x[:j]].add(x[j:])
        for i,x in enumerate(D):var[x[:j]].append(i)
        fixed.append({frozenset(v) for y,v in base.items() if y not in var})
        for y,inds in var.items():
            suffixes=[D[t][j:] for t in inds];first=inds[0];last=inds[-1]
            check(last-first+1==len(inds),'order')
            marked[last].append((j-1,first,frozenset(base[y]),suffixes))
    if any(len(s)>=limit for s in fixed):
        return dict(ruled_out=N,limit=limit-1,nodes=0,seconds=0,method='mandatory_rows')
    started=perf_counter();bits=[False]*c;nodes=0;rejected=0
    def walk(i,need):
        nonlocal nodes,rejected
        nodes+=1
        if nodes>180000:raise TimeoutError()
        if i==c:raise ValueError('Smaller witness found '+str([h for h,v in enumerate(bits) if v]))
        for keep in (False,True):
            left=need-int(keep)
            if left<0 or left>c-i-1:continue
            bits[i]=keep;added=[]
            for j,a,base,suffixes in marked[i]:
                val=base.union(s for t,s in enumerate(suffixes,a) if bits[t])
                if val and val not in fixed[j]:
                    fixed[j].add(val);added.append((j,val))
                    if len(fixed[j])>=limit:
                        rejected+=comb(c-i-1,left)
                        break
            else:walk(i+1,left)
            for j,val in added:fixed[j].remove(val)
    try:walk(0,m)
    except TimeoutError:return dict(ruled_out=rejected,limit=limit-1,nodes=nodes,seconds=perf_counter()-started,method='NODE_LIMIT')
    check(rejected==N,'lower bound coverage')
    return dict(ruled_out=rejected,limit=limit-1,nodes=nodes,seconds=perf_counter()-started,method='closed_prefix_partition')

