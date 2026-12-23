"""Reconstruct the N=4 example from printed node labels.
The facts transcribed below are from figure 7.3 (bottom), page 126,
Y.C. Gultekin, Eindhoven PhD thesis (2020). No source PDF is needed.
"""
from shapes import profile,write,ensure
from collections import Counter,defaultdict
from itertools import combinations,product,permutations
from fractions import Fraction
import sys
from pathlib import Path
def energy(x):return sum(int(a)**2 for a in x)
# Only active nodes are included. Labels denote suffix counts, not widths.
nodes=[{0:64},{1:29,9:20,25:13,49:2},
       {2:12,10:8,18:8,26:7,34:4,50:2},
       {3:4,11:3,19:3,27:3,35:2,43:2,51:2}]
A='1357'
X=list(map(''.join,product(A,repeat=4)))
B=[x for x in X if energy(x)<60];D=[x for x in X if energy(x)==60]
def fits(c):
    for i in range(4):
        observed={}
        for u,v in Counter(x[:i] for x in c).items():
            e=energy(u)
            if e in observed and v!=observed[e]:return False
            observed[e]=v
        if observed!=nodes[i]:return False
    return True
def groups():
    z=defaultdict(list)
    for x in D:
        y=x.rstrip('1')
        z[len(y),y[-1]].append(x)
    for bits in product([0,1],repeat=len(z)):
        choice=tuple(sorted(x for i,g in zip(bits,z.values()) if i for x in g))
        if len(choice)==6:yield choice
def row(y):
    c=B+list(y);pr=profile(c)
    return dict(boundary=' '.join(y),profile=' '.join(map(str,pr)),peak=max(pr),
                states=sum(pr),sevens=sum(x.count('7') for x in y),fits=int(fits(c)))
