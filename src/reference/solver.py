"""Exact small-shell solver using canonical count vectors. No floating point."""
from itertools import product
from math import comb
from time import perf_counter
from bench import check
from direct import get_profile

def valid(v,rem,d):
    support=[i for i,k in enumerate(v) if k]
    return support[-1]-support[0]<=1 or rem<=d-support[-1]

def options(state,r,d,w,rem):
    # Tokens have identical destinations for every prefix sharing (state,letter).
    tokens=[]
    for i,v in enumerate(state):
        if any(v[d+1:]):raise ValueError('bad state')
        tokens.append((i,0,v,True))
        if not v[d]:
            for a in range(1,r+1):
                tokens.append((i,a,(0,)+v[:-1],any(v[:d-1])))
        elif any(v[:d-1]):
            return
    tokens.sort(key=lambda t:not t[3])
    # Restricted growth partition. A new bin is inserted once up to permutation.
    out=[]; path=[[-1]*(r+1) for _ in state]
    def forced(v):
        supp=[i for i,k in enumerate(v) if k]
        if len(supp)>1 or supp[0]==d or supp[-1]+rem<d:
            return min(rem,d-supp[-1])
        return None
    def allowed(j,v):
        if not valid(v,rem,d):return False
        z=forced(v)
        return z is None or not any(forced(u)==z for i,u in enumerate(out) if i!=j)
    def walk(t):
        if t==len(tokens):
            if rem:
                # Mixed bins have forced ball residuals. In a reduced DFA they are unique.
                balls=[]
                for row in out:
                    supp=[i for i,k in enumerate(row) if k]
                    if len(supp)>1 or supp[0]==d or supp[-1]+rem<d:
                        balls.append(min(rem,d-supp[-1]))
                if len(set(balls))!=len(balls):return
            order=sorted(range(len(out)),key=out.__getitem__)
            perm={old:new for new,old in enumerate(order)}
            yield tuple(out[j] for j in order),tuple(tuple(perm.get(k,-1) for k in row) for row in path)
            return
        i,a,v,required=tokens[t]
        # Nonzero letters with equal token weights are interchangeable.
        lo=path[i][a-1] if a>1 else -1
        if not required and lo<0:
            path[i][a]=-1
            yield from walk(t+1)

        for j,u in enumerate(out):
            if j<lo:continue

            out[j]=tuple(x+y for x,y in zip(u,v))
            if not allowed(j,out[j]):
                out[j]=u;continue
            path[i][a]=j
            yield from walk(t+1)
            out[j]=u
        if len(out)<w and allowed(-1,v):
            path[i][a]=len(out)
            out.append(v)
            yield from walk(t+1)
            out.pop()
        path[i][a]=-1
    fixed={}
    free=[]
    for i,a,v,req in tokens:
        z=forced(v)
        if z is None or not req:
            free.append((i,a,v,req))
            continue
        if z not in fixed:
            fixed[z]=len(out)
            out.append((0,)*(d+1))
        j=fixed[z]
        path[i][a]=j
        out[j]=tuple(x+y for x,y in zip(out[j],v))
    tokens=free
    if len(out)<=w:
        yield from walk(0)

class Limit(Exception):pass

def reach(n,r,d,w,cap=2000000):
    start=perf_counter()
    history=[]
    cur={((1,)+(0,)*d,):None}
    visited=0
    for j in range(n):
        new={}
        for state in cur:
            for key,rows in options(state,r,d,w if j<n-1 else 1,n-j-1):
                visited+=1
                if visited>cap or len(new)>120000:raise Limit((n,r,d,w,j,visited))
                if not all(valid(v,n-j-1,d) for v in key):continue
                new.setdefault(key,(state,rows))
        history.append(new)
        cur=new
    routes={}
    for key in cur:
        v=key[0]
        check(v[:-1]==tuple(comb(n,h)*r**h for h in range(d)),'mandatory')
        route=[]
        for step in reversed(history):
            key,rows=step[key];route.append(rows)
        routes[v[-1]]=route[::-1]
    return routes,[len(a) for a in history],visited,perf_counter()-start

def accepted(route,r,d):
    cur=[((),0)]
    for rows in route:
        cur=[(p+(a,),rows[s][a]) for p,s in cur for a in range(r+1) if rows[s][a]>=0]
    words=[x for x,s in cur]
    n=len(route)
    check(all(sum(a!=0 for a in x)<=d for x in words),'overweight')
    check(sum(sum(a!=0 for a in x)<d for x in words)==sum(comb(n,h)*r**h for h in range(d)),'missing base')
    return words
