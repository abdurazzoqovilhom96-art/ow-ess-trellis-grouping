"""Independent finite verifier for the ordered-graph theorem. Pure Python 3.10+.
The only basic width oracle uses the accepted words and their literal derivatives.
The mask order is lexicographic, with edge (1,2) the least significant bit.
"""
from itertools import combinations, product
from collections import Counter
from math import comb
from pathlib import Path
import csv, json,sys

def ensure(ok,msg):
    if not ok: raise RuntimeError(msg)

def write(path,data):
    with open(path,'x',encoding='utf-8',newline='') as f:
        writer=csv.DictWriter(f,fieldnames=data[0].keys())
        writer.writeheader()
        writer.writerows(data)

def profile(C):
    C=tuple(C)
    values=[]
    for k in range(1,len(C[0])):
        partitions={}
        for x in C:partitions.setdefault(x[:k],set()).add(x[k:])
        values.append(len({frozenset(v) for v in partitions.values()}))
    return tuple(values)

def edges(n):
    return list(combinations(range(n),2))

def lang(n,mask):
    zero='0'*n
    def word(I): return ''.join('1' if x in I else '0' for x in range(n))
    return [zero]+[word((i,)) for i in range(n)]+[word(e) for k,e in enumerate(edges(n)) if mask>>k&1]

def classes(n):
    # Independent of the numerical m-formula. Indices in this routine start at 0.
    d={}
    def take(name,es):
        es=set(es);m=sum(1<<j for j,e in enumerate(edges(n)) if e in es)
        ensure(m.bit_count()==len(es) and m not in d, ('class collision',n,m,name))
        d[m]=name
    take('empty',[])
    for b in range(1,n-1):
        for a in range(b+1,n-1):
            take('two stars',[(v,b) for v in range(b)]+[(a,w) for w in range(a+1,n)])
        l=range(b);r=range(b+1,n)
        star=[(i,b) for i in l]+[(b,j) for j in r]
        take('shared center',star)
        take('three parts',star+list(product(l,r)))
        take('one isolate',product(l,r))
    for p in range(1,n):
        q=n-p
        if p==1: patterns=[('x','B'),('x','R')]
        elif q==1: patterns=[('0','R'),('R','R')]
        else:patterns=[('0','R'),('B','R'),('D','R'),('R','R'),('B','B'),('R','B'),('R','D')]
        nbr={'x':[],'0':[],'R':range(p,n),'B':[p],'D':range(p+1,n)}
        for u,v in patterns:
            take('adjacent '+u+v,list(product(range(p-1),nbr[u]))+[(p-1,j) for j in nbr[v]])
    return d

def terms(n):
    # One exponent for each term, repeated for genuine multiplicities.
    yield 0
    for i in range(1,n-2):
        for j in range(1,n-1-i):yield i+j
    for i in range(1,n-1):
        j=n-1-i
        yield n-1
        yield n-1+i*j
        yield i*j
    yield from (1,n-1,1,n-1)
    for p in range(2,n-1):
        q=n-p
        yield from (q,n-1,p*(q-1)+1,p*q,p,(p-1)*q+1,p*q-1)

def restrict(mask,n,vertices):
    idx={e:k for k,e in enumerate(edges(n))}
    return sum(1<<r for r,e in enumerate(combinations(vertices,2)) if mask>>idx[e]&1)

def local_models(n,good):
    # Backtracking, no hereditary graph file is read. Each rejected prefix
    # accounts for every extension of its not-yet-assigned edge bits.
    E=edges(n)
    guards=[[] for e in E]
    nums={e:k for k,e in enumerate(E)}
    for V in combinations(range(n),4):
        keys=tuple(nums[e] for e in combinations(V,2))
        guards[max(keys)].append(keys)
    ans=set()
    rejected=0
    def visit(k,m):
        nonlocal rejected
        if k==len(E):
            ans.add(m)
            return
        for val in (m,m|(1<<k)):
            for keys in guards[k]:
                pattern=sum(1<<j for j,i in enumerate(keys) if val>>i&1)
                if pattern not in good:
                    rejected+=1<<(len(E)-k-1)
                    break
            else:visit(k+1,val)
    visit(0,0)
    ensure(len(ans)+rejected==1<<len(E),'cube coverage')
    return ans,rejected

def extend(parent):
    # Attach one new rightmost vertex. For a fixed old cut the new
    # vertex can create a right edge, including when the suffix was empty.
    size=len(parent)
    last=1<<size
    for mask in range(last):
        good=True
        for j in range(size,0,-1):
            left=(1<<j)-1
            rest=last-1-left
            internal_right=bool(mask & rest) or any(parent[i]&rest for i in range(j,size))
            # Sentinel -1 for a suffix that contains a pair.
            zero=-1 if internal_right else rest|last
            kinds={zero}
            for i in range(j):
                if parent[i]&left: kinds.add(0)
                kinds.add((parent[i]&rest) | (last if mask&(1<<i) else 0))
                if len(kinds)>2:break
            if len(kinds)>2:
                good=False
                break
        if good:
            yield tuple(r | (last if mask&(1<<i) else 0) for i,r in enumerate(parent))+(mask,)

def all_layers(n):
    # A bit at index x records the entire binary word x in the language.
    # Split at the most significant remaining coordinate. Retain each
    # distinct nonempty residual language exactly once at every layer.
    return [(1<<i,(1<<(1<<i))-1) for i in range(n-1,0,-1)]

def bits_profile(c,layers):
    out=[]
    rows={c}
    for shift,mask in layers:
        child=set()
        for x in rows:
            child.add(x & mask)
            child.add(x >> shift)
        child.discard(0)
        out.append(len(child))
        rows=child
    return tuple(out)

