"""Boolean completion by distinct middle rows. Does not call the count-state DP."""
from itertools import product
def middle():
    pairs=list(product(range(3),repeat=2))
    weights=[(a!=0)+(b!=0) for a,b in pairs]
    full=511
    domains={}
    for h in range(3):
        domains[h]=[v for v in range(512) if all(h+t==3 or (v>>i)&1==int(h+t<3) for i,t in enumerate(weights))]
    # Prefix 00 forces the all-ones row. At most two further rows may appear.
    best=[4]*33
    seen=[0]*33
    tails={v:{(v>>s)&7 for s in (0,3,6)}-{0} for domain in domains.values() for v in domain}
    def dfs(i,rows,ends,count):
        if i==9:
            m=count-33
            seen[m]+=1
            best[m]=min(best[m],max(len(rows),len(ends),len(set(chunks))))
            return
        options=domains[weights[i]]
        for v in options:
            if v not in rows and len(rows)==3:continue
            new=ends|tails[v]
            if len(new)>3:continue
            picked.append(v)
            if i%3==2:chunks.append(tuple(picked[-3:]))
            dfs(i+1,rows|{v},new,count+v.bit_count())
            if i%3==2:chunks.pop()
            picked.pop()
    picked=[];chunks=[]
    dfs(0,set(),set(),0)
    return best,seen
