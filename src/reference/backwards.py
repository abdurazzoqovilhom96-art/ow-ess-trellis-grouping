"""Independent reverse construction of sets of suffix-language sizes.
No call to the forward solver or to the equations for A or B."""
from itertools import combinations
from math import comb
import csv,sys
from collections import defaultdict
from zipfile import ZipFile
from io import StringIO
from time import perf_counter
from functools import lru_cache
def reverse(n,r,d,w,limit=None):
    @lru_cache(None)
    def ball(s,u):
        return sum(comb(s,i)*r**i for i in range(u+1))
    last={(1,)}
    stat=[]
    for s in range(1,n+1):
        cur=set()
        us=range(max(1,d-n+s),d+1)
        for states in last:
            def choices(u):
                if u<0:return {0}
                if u==0:return {0,1} if 1 in states else {0}
                return {v for v in states if ball(s-1,u-1)<=v<=ball(s-1,u)}
            possible=[]
            for u in us:
                a=choices(u)
                b=choices(u-1)
                for _ in range(r):
                    a={x+y for x in a for y in b}
                if limit is not None: a={x for x in a if x<=ball(s,u-1)+limit}
                if not a:break
                possible.append(a)
            else:
                if 1 in states and n-s>=d: optional={1}
                else:optional=set()
                pool=set.union(*possible)|optional
                if s==n:
                    cur.update((v,) for v in pool)
                    continue
                if len(pool)<=w:cur.add(tuple(sorted(pool)));continue
                for t in combinations(sorted(pool),w):
                    if all(not a.isdisjoint(t) for a in possible):
                        cur.add(t)
        stat.append(len(cur))
        last=cur
    return {t[0]-ball(n,d-1) for t in last},stat

