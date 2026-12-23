"""Conjecture audit. Predicted thresholds are never accepted as solver output."""
from math import comb
from itertools import combinations,product,islice
from collections import defaultdict,Counter
from functools import lru_cache
from direct import layer,get_profile
from bench import P,check,save
from experiments import write
from shells import cached
import csv,json
def predict(n,r,p,J):
    d=p+1
    v=[0]+[j for j in J if p<=j<=n-p]+[n]
    val=[(r**p,0,0,'cap')]
    for i,j in zip(v,v[1:]):
        a=d-(j-i)
        if a<=0:val.append((1,i,j,'gap'))
        else:
            if i:val.append((comb(i,a)*r**a,i,j,'left'))
            if j<n:val.append((comb(n-j,a)*r**a,i,j,'right'))
    return min(val)
def construct(n,r,p,desc):
    m,i,j,kind=desc;d=p+1
    if kind=='cap':
        return [x+(1,)+(0,)*(n-d) for x in layer(p,r,p)]
    if kind=='gap':return [(0,)*i+(1,)*d+(0,)*(n-i-d)]
    h=d-j+i
    if kind=='left':return [x+(1,)*(j-i)+(0,)*(n-j) for x in layer(i,r,h)]
    return [(0,)*i+(1,)*(j-i)+x for x in layer(n-j,r,h)]
def compressed(n,r,p,U):
    # Touched rows contain B_{p-h} and an explicit subset of the next shell.
    # Untouched rows of weight h share a single ball. Ball radii are capped.
    A=lambda s,h:comb(s,h)*r**h
    ws=[]
    for j in range(1,n):
        s=n-j;R=defaultdict(list)
        for x in U:R[x[:j]].append(x[j:])
        touched=Counter();classes=set()
        for u,V in R.items():
            h=j-u.count(0);touched[h]+=1
            if len(V)==A(s,p+1-h):classes.add(min(s,p+1-h))
            else:classes.add((h,frozenset(V)))
        for h in range(min(j,p)+1):
            if A(j,h)>touched[h]:classes.add(min(s,p-h))
        ws.append(len(classes))
    return ws
