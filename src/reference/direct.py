"""Direct enumeration from words and residual sets. Standard Python 3.10+."""
if not __debug__: raise RuntimeError("Run without -O")
import itertools as it
import math
import csv
from collections import defaultdict
from pathlib import Path

def layer(n,r,d):
    for pos in it.combinations(range(n),d):
        for values in it.product(range(1,r+1),repeat=d):
            x=[0]*n
            for j,v in zip(pos,values):
                x[j]=v
            yield tuple(x)

def get_profile(C,n):
    out=[]
    for j in range(1,n):
        groups=defaultdict(set)
        for x in C:
            groups[x[:j]].add(x[j:])
        out.append(len(set(map(frozenset,groups.values()))))
    return tuple(out)
def all_l(profiles,n):
    return [max(min(max(v[j] for j in J) for v in profiles) for J in it.combinations(range(n-1),t)) for t in range(1,n)]
