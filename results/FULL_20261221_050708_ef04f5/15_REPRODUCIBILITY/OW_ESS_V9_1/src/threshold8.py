"""Cut thresholds with explicit constructions and independent integer lower bounds."""
from base import *
from threshold_core import predict,construct,compressed
from direct import layer,get_profile
from math import comb
from itertools import combinations,product,islice
from functools import lru_cache
import study,backwards,solver
def weight(w):return len(w)-w.count(0)
def bounds(n,r,d):
    # Enumerate all feasible external weights for a first completed row.
    p=d-1
    points=[0,*range(p,n-p+1),n]
    edges={}
    for i,j in combinations(points,2):
        options=[(comb(i,a)*comb(n-j,b)*r**(a+b),a,b)
             for a in range(min(i,p)+1) for b in range(min(n-j,p)+1) if 0<=d-a-b<=j-i]
        edges[i,j]=min(options)
    return edges
def decode(n,mask):return [j for j in range(1,n) if mask>>(j-1)&1]
def okmask(prof,d):return sum(1<<j for j,w in enumerate(prof) if w<=d)
def brute(n,r,d,cap):
    # Exact subset enumeration on independent small cases only.
    size=comb(n,d)*r**d
    if size>100 or sum(comb(n,i)*r**i for i in range(d))>150:return {}
    B=[v for a in range(d) for v in layer(n,r,a)]
    S=list(layer(n,r,d));out={}
    for m in range(1,min(size,r**(d-1)+1)+1):
        cnt=comb(size,m)
        if cnt>cap:break
        seen=set()
        for V in combinations(S,m):seen.add(okmask(get_profile(B+list(V),n),d))
        out[m]=(cnt,seen)
    return out
def case(n,r,d,budget=None):
    p=d-1;total=1<<(n-1);h=r*p;eligible=h<r**p
    edges=bounds(n,r,d)
    stored={};wits=[];t_masks={}
    Bn=sum(comb(n,i)*r**i for i in range(d))
    B=[x for a in range(d) for x in layer(n,r,a)] if Bn<=3200 else None
    def add(V,name):
        V=sorted(V)
        check(len(V)==len(set(V)) and all(len(x)==n and weight(x)==d and all(0<=a<=r for a in x) for x in V),'invalid threshold witness')
        profile=compressed(n,r,p,V)
        if B is not None:check(list(get_profile(B+V,n))==profile,'threshold width check')
        ix=len(wits)
        wits.append(dict(id=ix,construction=name,words=V,profile=profile))
        mask=okmask(profile,d)
        if len(V)==h:t_masks.setdefault(mask,ix)
        return len(V),mask,ix
    small=brute(n,r,d,P['brute_limit'] if budget is None else budget)
    if eligible:
        # Actual codes at m=rp. Every support inside a length-d contiguous block
        # is assigned the first rp label words and also the reversed pattern.
        labels=list(islice(product(range(1,r+1),repeat=d),h))
        for i in range(n-d+1):
            v=[(0,)*i+x+(0,)*(n-d-i) for x in labels]
            add(v,'fixed-size interval');add([x[::-1] for x in v],'reversed interval')
        v=[x+(a,1)+(0,)*(n-d) for x in islice(product(range(1,r+1),repeat=p-1),p) for a in range(1,r+1)]
        add(v,'left edge');add([x[::-1] for x in v],'right edge')
    rows=[];pending=[]
    for mask in range(1,total):
        J=decode(n,mask)
        C=[0]+[a for a in J if p<=a<=n-p]+[n]
        lb,i,j=min((edges[a,b][0],a,b) for a,b in zip(C,C[1:]))
        desc=predict(n,r,p,J)
        if desc not in stored:stored[desc]=add(construct(n,r,p,desc),desc[3])
        upper,bits,ix=stored[desc];valid=(bits&mask)==mask
        check(upper==desc[0],'construction count')
        first=None
        for m,(count,S) in small.items():
            if any((q&mask)==mask for q in S):first=m;break
        agree=valid and lb==upper and (first is None or first==upper) and (first is not None or upper>len(small))
        state=('EXACT_ENUM' if first is not None else 'MATCHED_BOUND_AND_WITNESS') if agree else 'DISAGREEMENT'
        row=dict(n=n,r=r,d=d,mask=mask,J_count=len(J),predicted=desc[0],lower=lb,edge_i=i,edge_j=j,
            upper=upper if valid else None,witness=ix,enumerated=first,status=state)
        rows.append(row)
    for row in rows:
        mask=row['mask'];status='OUT_OF_DOMAIN';witness=None
        if eligible:
            witness=next((ix for q,ix in t_masks.items() if q&mask==mask),None)
            if witness is not None:status='FEASIBLE' if row['lower']<=h else 'DISAGREEMENT'
            elif row['lower']>h:status='EXCLUDED_BOUND'
            elif h in small:status='EXCLUDED_ENUM' if not any(q&mask==mask for q in small[h][1]) else 'FEASIBLE_ENUM'
            else:status='OPEN'
        row.update(rp_state=status,rp_witness=witness)
    N=n-2*p
    pred=('INF' if N==0 else 2 if N<p else 1+(N+2+p-1)//p) if eligible else 'NA'
    first=min((a['J_count'] for a in rows if a['rp_state'].startswith('EXCLUDED')),default=n)
    obs=('OPEN' if any(a['J_count']<first and a['rp_state'] in ('OPEN','DISAGREEMENT') for a in rows)
         else first if first<n else 'INF') if eligible else 'NA'
    if any(a['rp_state']=='DISAGREEMENT' for a in rows):obs='CONFLICT'
    summary=dict(n=n,r=r,d=d,masks=len(rows),nontrivial=sum(a['predicted']>1 for a in rows),
        direct=sum(a['enumerated'] is not None for a in rows),matched=sum(a['status']=='MATCHED_BOUND_AND_WITNESS' for a in rows),
        disagreement=sum(a['status']=='DISAGREEMENT' for a in rows),rp=h,t_pred=pred,t_bound_witness=obs,
        rp_open=sum(a['rp_state']=='OPEN' for a in rows),ball=Bn,profile_check='explicit' if B is not None else 'compressed')
    return dict(summary=summary,cases=rows,witnesses=wits,brute_counts={str(k):v[0] for k,v in small.items()},
        lower_edges=[[a,b,*x] for (a,b),x in edges.items()])
def dp_case(n,r,d):
    B,D=study.base_shell(n,r,d)
    seen={};reverse={};routes=[];tbl=[]
    for w in range(1,d+1):
        try:states,_,_,_=solver.reach(n,r,d,w,P['legacy_steps'])
        except solver.Limit:break
        reverse[w]=backwards.reverse(n,r,d,w)[0]
        for m,route in states.items():seen.setdefault(m,(w,route))
    for m in range(len(D)+1):
        w,path=seen.get(m,(None,None))
        C=solver.accepted(path,r,d) if path else B+D[:m]
        check(set(B)<=set(C)<=set(B+D) and len(set(C))==len(B)+m,'DP word set')
        pr=get_profile(C,n);u=max(pr)
        lo=1+max([0]+[i for i,v in reverse.items() if m not in v])
        check(lo<=u and (w is None or u==w),'DP incompatible certificate')
        tbl.append(dict(n=n,r=r,d=d,m=m,lower=lo,upper=u,Wstar=u if u==lo else None,status='CERTIFICATE' if u==lo else 'BOUNDED',profile=list(pr)))
        routes.append(dict(m=m,route=path,lex=path is None))
    return dict(rows=tbl,routes=routes)
