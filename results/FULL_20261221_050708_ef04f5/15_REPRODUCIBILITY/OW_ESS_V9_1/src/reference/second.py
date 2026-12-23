"""Exact optimal width in the double-deviation shell. No external solver."""
from itertools import combinations,product
from math import comb

def check(ok, msg):
    if not ok: raise ValueError(msg)

def edges(n,r):
    return [(u,v) for u in range(n*r) for v in range((u//r+1)*r,n*r)]

def moves(j,r,z,used):
    # Prefix group A contains the zero prefix and z one-deviation prefixes.
    # B contains all other single deviations and any accepted doubles.
    h=j*r-z
    for d in range(1 if used or not h else r+1):
        added=z*r+h*d
        for merge in range(2 if h and not used else 1):
            for u in range(1 if z else r+1):
                yield (z+merge*h+u, bool(used or added)),added,(d,merge,u)

def table(n,r,keep=False):
    check(n>=2 and r>=1,'domain')
    states={(0,False):1}
    layers=[states] if keep else []
    for j in range(n-1):
        nxt={}
        for (z,used),bits in states.items():
            for key,delta,_ in moves(j,r,z,used):
                nxt[key]=nxt.get(key,0)|(bits<<delta)
        states=nxt
        if keep: layers.append(states)
    accepted=0
    for (z,used),bits in states.items():
        h=(n-1)*r-z
        for d in range(1 if used or not h else r+1):
            accepted|=bits<<(z*r+h*d)
    check(accepted.bit_length()<=r*r*comb(n,2)+1,'overflow')
    return accepted,layers

def optimum(n,r,m,bits):
    check(0<=m<=r*r*comb(n,2),'edge count')
    if n==2 and m==r*r:return 1
    return 2 if (bits>>m)&1 else 3

def witness(n,r,m,bits,layers):
    # Edge IDs carry their coordinate as vertex // r.
    if optimum(n,r,m,bits)==3:return edges(n,r)[:m]
    target=m
    def last():
        for (z,used),old in layers[-1].items():
            h=(n-1)*r-z
            for d in range(1 if used or not h else r+1):
                w=z*r+h*d
                if w<=target and (old>>(target-w))&1:
                    return (z,used),w,(d,0,0)
        raise ValueError('terminal witness')
    state,w,op=last()
    route=[op]
    target-=w
    for j in range(n-2,-1,-1):
        def find():
            for key,old in layers[j].items():
                for nxt,delta,op in moves(j,r,*key):
                    if nxt==state and delta<=target and (old>>(target-delta))&1:
                        return key,delta,op
            raise ValueError('missing predecessor')
        state,w,op=find()
        route.append(op)
        target-=w
    check(state==(0,False) and target==0,'bad origin')
    A=[];B=[];E=[]
    for j,(d,merge,u) in enumerate(reversed(route)):
        new=list(range(j*r,(j+1)*r))
        E.extend(product(A,new))
        E.extend(product(B,new[:d]))
        A=A+(B if merge else [])+new[:u]
        B=([] if merge else B)+new[u:]
    check(len(E)==m,'bad size')
    return E

def graph_profile(n,r,E):
    # Directly count neighborhoods. Group labels from the DP are not used.
    check(len(set(E))==len(E) and all(0<=u<v<n*r and u//r<v//r for u,v in E),'edges')
    rows=[0]*(n*r)
    for u,v in E:rows[u]|=1<<v
    first=min((v for u,v in E),default=n*r)
    last=max((u for u,v in E),default=-1)
    result=[]
    for p in range(r,n*r,r):
        neighbors={s>>p for s in rows[:p]}
        if first<p:neighbors.add(0)
        if last>=p: result.append(1+len(neighbors))
        else:result.append(len(neighbors|{(1<<(n*r-p))-1}))
    return result

def local_masks(n,r):
    # Exact single-cut optima, max over cuts. Includes m=0.
    M=r*r*comb(n,2)
    one=two=(1<<(M+1))-1
    for j in range(1,n):
        A=j*r;B=(n-j)*r
        P=r*r*comb(j,2);Q=r*r*comb(n-j,2)
        hit=(1<<(P+Q+1))-4 if P and Q else 0
        for u in range(A+1):
            if P:hit|=((1<<P)-1)<<(1+B*u)
            for v in range(B+1):
                hit|=1<<(u*B+(A-u)*v)
        if Q:
            for v in range(B+1):hit|=((1<<Q)-1)<<(1+A*v)
        one&=1<<(A*B)
        two&=hit
    return one,two

def brute(n,r):
    # Enumerate edge sets and calculate actual suffix sets for every prefix.
    # Words are encoded in base r+1. No neighborhood formula or DP is used.
    places=[(u%r+1)*(r+1)**(n-1-u//r) for u in range(n*r)]
    pairs=[places[u]+places[v] for u,v in edges(n,r)]
    mandatory=[0]+places
    answer=[];local=[]
    for m in range(len(pairs)+1):
        best=10**9
        mins=[10**9]*(n-1)
        for pick in combinations(pairs,m):
            profile=[]
            for j in range(1,n):
                div=(r+1)**(n-j)
                groups={}
                for x in (*mandatory,*pick):
                    a,b=divmod(x,div)
                    groups.setdefault(a,set()).add(b)
                profile.append(len(set(map(frozenset,groups.values()))))
            mins=list(map(min,zip(mins,profile)))
            best=min(best,max(profile))
        answer.append(best);local.append(max(mins))
    return answer,local

def constrained(n,r,m):
    b,layers=table(n,r,True)
    E=witness(n,r,m,b,layers)
    profile=graph_profile(n,r,E)
    w=optimum(n,r,m,b)
    check(max(profile)==w,'mismatch')
    return dict(n=n,r=r,K=1+n*r+m,m=m,width=w,edges=E,widths=profile)
