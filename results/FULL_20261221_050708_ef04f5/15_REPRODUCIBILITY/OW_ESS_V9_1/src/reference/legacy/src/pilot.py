"""Pilot mathematical routines retained for independent comparisons."""
import argparse
import json
from math import comb
from itertools import accumulate, product, combinations, permutations
from functools import lru_cache

WEIGHTS = (1, 4, 6, 4, 1)
CASES = ((64, 128), (64, 130), (128, 256), (128, 260))


def check(test, why):
    if not test:
        raise ValueError(why)


@lru_cache(None)
def classes(n):
    """Weight numerator -> exact number of words. Integer products only."""
    if not n:
        return {1: 1}
    result = {}
    for v, m in classes(n-1).items():
        for f, count in [(1, 2), (4, 2), (6, 1)]:
            result[v*f] = result.get(v*f, 0) + count*m
    check(len(result) == (n+1)*(n+2)//2 and sum(result.values()) == 5**n, 'types')
    check(sum(v*m for v,m in result.items()) == 16**n, 'mass')
    return result


def threshold(n, K):
    left = K
    for t in sorted(classes(n), reverse=True):
        if left <= classes(n)[t]:
            return t, left
        left -= classes(n)[t]
    raise ValueError('budget')


@lru_cache(None)
def row_intervals(n, j, tau):
    # State rows indexed by the numerator of the probability of each prefix.
    # Use actual suffix word counts rather than distinct suffix values.
    suf = classes(n-j)
    y = sorted(suf, reverse=True)
    end = len(y)
    r = count = 0
    rows = {}
    for x in sorted(classes(j)):
        while r < end and x*y[r] > tau:
            count += suf[y[r]]
            r += 1
        tie = suf[y[r]] if r < end and x*y[r] == tau else 0
        rows[x] = (count, count+tie)
    return rows


def hit(rows):
    # A primal solution and a disjoint family of the same size.
    last = 0
    picked = []
    for x,(a,b) in sorted(rows.items(), key=lambda it:it[1][1]):
        if a > last:
            picked.append(x)
            last = b
    ends = {0} | {rows[x][1] for x in picked}
    check(all(a in ends or b in ends for a,b in rows.values()),'coverage')
    check(all(rows[x][1] < rows[y][0] for x,y in zip(picked,picked[1:])), 'packing')
    return picked


def boundary(n,tau,rank,order):
    # rank is 1-based within the tie group
    needed = tau
    word = []
    ranks = []
    for rem in reversed(range(n)):
        for a in order:
            f = WEIGHTS[a]
            count = classes(rem).get(needed//f,0) if needed%f==0 else 0
            if rank<=count:
                needed //= f
                word.append(a)
                ranks.append(rank)
                break
            rank -= count
        else:
            raise ValueError('unrank')
    check(needed == rank == 1, 'tie')
    return word,ranks


def lex_width(n,tau,rank,order,allrows):
    # All strictly cheaper words plus the first "rank" tied words.
    word, ranks = boundary(n,tau,rank,order)
    earlier = {}
    equal = 1
    widths = []
    for j in range(1,n):
        nxt = {}
        for value,m in earlier.items():
            for f, mult in [(1,2),(4,2),(6,1)]:
                nxt[value*f] = nxt.get(value*f,0) + m*mult
        for a in order:
            if a==word[j-1]:
                break
            key = equal*WEIGHTS[a]
            nxt[key] = nxt.get(key,0)+1
        earlier = nxt
        equal *= WEIGHTS[word[j-1]]
        lengths = set()
        for x,(a,b) in allrows[j-1].items():
            l = earlier.get(x,0)
            if l:
                lengths.add(b)
            if classes(j)[x]>l+int(x==equal):
                lengths.add(a)
            if x==equal:
                check(0<ranks[j-1]<=b-a, 'rank range')
                lengths.add(a+ranks[j-1])
        widths.append(len(lengths-{0}))
    return widths


def small():
    # Independent brute force over literal words, and over all optimal subsets
    # at n=2 when K=2,4,8,16.
    for n in (2,3,4):
        words = list(product(range(5),repeat=n))
        def weight(w):
            v=1
            for a in w: v*=WEIGHTS[a]
            return v
        words.sort(key=lambda w:-weight(w))
        for k in range(1,(5**n).bit_length()):
            K = 2**k
            tau, rank = threshold(n,K)
            data = [row_intervals(n,j,tau) for j in range(1,n)]
            widths = lex_width(n,tau,rank,tuple(range(5)),data)
            def width(S,j):
                d={}
                for x in S:
                    d.setdefault(x[:j],set()).add(x[j:])
                return len({frozenset(s) for s in d.values()})
            for j in range(1,n):
                check(width(words[:K],j)==widths[j-1], 'explicit lex')
                check(len(hit(data[j-1]))<=widths[j-1], 'tiny lower')
            if n==2:
                A=[x for x in words if weight(x)>tau]
                B=[x for x in words if weight(x)==tau]
                exact=min(width(A+list(T),1) for T in combinations(B,rank))
                check(len(hit(data[0]))<=exact<=widths[0],'all optimal languages')
    row_intervals.cache_clear()


def penalty(n,k,j,w,levels=60):
    """Right-endpoint lower sum for the integral of excess packing counts.
    Each suffix length is an integer. No expansion of the 5**(n-j) words.
    """
    tau,_=threshold(n,2**k)
    den=16**n
    suffix=classes(n-j)
    ys=sorted(suffix,reverse=True)
    C=list(accumulate((suffix[y] for y in ys),initial=0))
    M=list(accumulate((suffix[y]*y for y in ys),initial=0))
    index={s:i for i,s in enumerate(C)}
    data=[]
    for x,(a,b) in row_intervals(n,j,tau).items():
        if not a: continue
        start=index[a]
        data.append((x,classes(j)[x],start,index[b],x*M[start]-tau*a))
    def pack(z):
        intervals=[]
        for x,m,u,v,g in data:
            t=g-z//m
            if t<=0: continue # interval contains the free point 0
            # First index with g(length)>=t in rising part
            i,h=0,u
            while h-i>1:
                p=(i+h)//2
                if x*M[p]-tau*C[p]>=t: h=p
                else: i=p
            d=x*ys[i]-tau
            low=C[i]+(t-(x*M[i]-tau*C[i])+d-1)//d
            # Last index with g(length)>=t in falling part
            i,h=v,len(C)
            while h-i>1:
                p=(i+h)//2
                if x*M[p]-tau*C[p]>=t:i=p
                else:h=p
            high=C[i] if i==len(ys) else C[i]+(x*M[i]-tau*C[i]-t)//(tau-x*ys[i])
            check(0<low<=C[u]<=C[v]<=high<=C[-1], 'penalty interval')
            intervals.append((high,low))
        last=count=0
        for b,a in sorted(intervals):
            if a>last:
                last=b
                count+=1
        return count
    prev=0
    total=0
    trail=[(0,pack(0))]
    check(trail[0][1]==len(hit(row_intervals(n,j,tau))),'z=0')
    for power in reversed(range(1,min(levels,4*n)+1)):
        z=den>>power
        num=pack(z)
        check(num<=trail[-1][1], 'monotonicity')
        trail.append((z,num))
        total+=(z-prev)*max(num-w,0)
        prev=z
        if num<=w: break
    mult=(5**n-1).bit_length()-k
    return dict(j=j,w=w,numerator=total,denominator=den,loss_lower=mult*total/den,trail=trail)


def tiny_penalty():
    for n in (2,3,4):
        for k in range(1,(5**n).bit_length()):
            tau,_=threshold(n,2**k)
            for j in range(1,n):
                suffix=sorted([v for v,m in classes(n-j).items() for _ in range(m)],reverse=True)
                for w in (1,2):
                    d=penalty(n,k,j,w)
                    test=[]
                    for x,m in classes(j).items():
                        gains=list(accumulate((x*y-tau for y in suffix),initial=0))
                        maximum=max(gains)
                        test.append([(maximum-v)*m for v in gains])
                    for z,expected in d['trail']:
                        intervals=[]
                        for vals in test:
                            idx=[p for p,v in enumerate(vals) if v<=z]
                            if idx[0]>0: intervals.append((idx[0],idx[-1]))
                        # Independent interval scheduling via longest compatible sequence.
                        paths=[]
                        for a,b in sorted(intervals):
                            paths.append((b,1+max((len0 for end,len0 in paths if end<a),default=0)))
                        check(max((l for end,l in paths),default=0)==expected,'literal interval test')
                    if len(suffix)==5:
                        exact=min(sum(min(r[t] for t in (0,)+choice) for r in test)
                                  for choice in combinations(range(1,6),w))
                        check(d['numerator']<=exact,'min-menu test')


def study(n,k):
    tau,rank = threshold(n,2**k)
    m = sum(comb(n,i)*comb(n-i,j)*2**(i+j) for i in range(n+1)
            for j in range(n-i+1) if 6**(n-i-j)*4**i>=tau)
    check(m-classes(n)[tau] < 2**k <= m,'direct count')
    data = [row_intervals(n,j,tau) for j in range(1,n)]
    selected = [hit(r) for r in data]
    lower = list(map(len,selected))
    check(lower==lower[::-1],'cut symmetry')
    j = lower.index(max(lower))+1
    # Six fixed alternative orders plus the original. All are feasible.
    orders = list(dict.fromkeys([tuple(range(5))]+[
        tuple(a for f in perm for a,v in enumerate(WEIGHTS) if f==v)
        for perm in permutations([1,4,6])]))
    upper = [lex_width(n,tau,rank,order,data) for order in orders]
    peaks=list(map(max,upper))
    check(max(lower)<=min(peaks),'width bound')
    q=penalty(n,k,n//2,256)
    report=dict(n=n,k=k,penalty=q,tau_numerator=tau,tie_count=classes(n)[tau],tie_selected=rank,
                lower_by_cut=lower,certificate_cut=j,
                disjoint=[[x,*data[j-1][x]] for x in selected[j-1]],
                tested_orders=orders,upper_by_cut=upper,lower=max(lower),
                original=peaks[0],best_upper=min(peaks),best_order=orders[peaks.index(min(peaks))])
    row_intervals.cache_clear()
    return report


