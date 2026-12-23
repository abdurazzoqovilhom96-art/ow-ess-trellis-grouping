"""Separate ordered-graph computations. No fitted constants or stored outcomes."""
from base import check,cached,checked,put,P
from itertools import combinations,permutations
from collections import Counter
from math import comb
import shapes as sh

def adj(n,mask):
    a=[0]*n
    for i,(u,v) in enumerate(sh.edges(n)):
        if mask>>i&1:a[u]|=1<<v;a[v]|=1<<u
    return tuple(a)
def encode(a):
    return sum(1<<i for i,(u,v) in enumerate(sh.edges(len(a))) if a[u]>>v&1)
def widths(A):
    # Bit sets represent singleton suffixes. A right pair makes H unique.
    n=len(A);result=[]
    for j in range(1,n):
        left=(1<<j)-1;right=(1<<n)-1-left
        rows={-1 if any(x&right for x in A[j:]) else right}
        rows.update(x&right for x in A[:j])
        if any(x&left for x in A[:j]):rows.add(0)
        result.append(len(rows))
    return result
def all_graphs(n):
    E=sh.edges(n)
    bits=[1<<((1<<(n-i-1))|(1<<(n-j-1))) for i,j in E]
    layer=sh.all_layers(n)
    c=1+sum(1<<(1<<j) for j in range(n));prior=0
    hist=Counter();ok=[]
    for i in range(1<<len(E)):
        g=i^(i>>1)
        if i:c^=bits[(prior^g).bit_length()-1]
        prior=g
        v=sh.bits_profile(c,layer)
        hist[g.bit_count(),max(v),sum(v)]+=1
        if max(v)<=2:ok.append(g)
    return dict(accepted=sorted(ok),joint=[[*k,c] for k,c in sorted(hist.items())])
def grouped(n,s):
    return tuple(((1<<j)-1 if s>>j&1 else 0)|(s&~((1<<(j+1))-1)) for j in range(n))
def reorder(A,p):
    return tuple(sum(1<<j for j,x in enumerate(p) if A[v]>>x&1) for v in p)
def by_group(n,plimit):
    h=Counter();orders=[];errors=[]
    for i in range(1<<(n-1)):
        A=grouped(n,2*i);m=sum(x.bit_count() for x in A)//2
        w=max(widths(A));h[m,w]+=1
        pred=2 if i.bit_count()<=1 or i==3<<(n-3) else 3
        if pred!=w:errors.append([i,w,pred])
        if n<=plimit:
            vals=Counter();first=''
            for p in permutations(range(n)):
                peak=max(widths(reorder(A,p)));vals[peak]+=1
                if peak<w and not first:first=' '.join(str(x+1) for x in p)
            orders.append(dict(n=n,endpoints=hex(i<<1),m=m,natural=w,best=min(vals),worst=max(vals),
              better=sum(v for k,v in vals.items() if k<w),equal=vals[w],worse=sum(v for k,v in vals.items() if k>w),example=first))
    return dict(joint=[[*k,c] for k,c in sorted(h.items())],orders=orders,errors=errors)
def extend_all(n,masks):
    out=[]
    for i,x in enumerate(masks):
        if n>=14 and i%20==0:print('  Parent',i+1,'of',len(masks),flush=True)
        for a in sh.extend(adj(n-1,x)):out.append(encode(a))
    return dict(masks=sorted(out),trials=len(masks)*(1<<(n-1)))
def local(n,good):
    ans,r=sh.local_models(n,good)
    return dict(accepted=sorted(ans),pruned=r)
def limits(quick):return P['graph']['smoke' if quick else 'full']
def run(p,quick):
    stop,gray,loc,perm=limits(quick)
    masks=[0]
    good={m for m in range(64) if max(sh.profile(sh.lang(4,m)))<=2}
    for n in range(2,stop+1):
        print('Width audit n =',n,'/',stop,'| extensions',len(masks)*(1<<(n-1)),flush=True)
        masks=cached(p,'extend_'+str(n),lambda:extend_all(n,masks))['masks']
        if n<3:continue
        cached(p,'group_'+str(n),lambda:by_group(n,perm))
        if n<=gray:cached(p,'cube_'+str(n),lambda:all_graphs(n))
        if 4<=n<=loc:cached(p,'local_'+str(n),lambda:local(n,good))
def reduce(root,quick):
    def task(name,n):
        tag=name+'_'+str(n)
        return checked(root/'tasks'/(tag+'.json'),tag)
    stop,gray,loc,perm=limits(quick)
    patterns=[];cases=[];ret=[];ex=[];totals=[];orders=[];grid=[];joint=[]
    def issue(n,what,key,pred,obs):
        if pred!=obs:ex.append(dict(n=n,test=what,key=str(key),expected=str(pred),observed=str(obs)))
    for i in range(64):
        v=sh.profile(sh.lang(4,i))
        patterns.append(dict(mask=i,edges=''.join(str(i>>k&1) for k in range(6)),peak=max(v),allowed=int(max(v)<=2)))
    prev=task('extend',2)['masks'];check(prev==[0,1],'seed coverage')
    for n in range(3,stop+1):
        e=task('extend',n);obs=set(e['masks']);nn=comb(n,2)
        check(len(obs)==len(e['masks']) and e['trials']==len(prev)*(1<<(n-1)),'extension partition')
        prev=obs
        hist=Counter(x.bit_count() for x in obs)
        ref=sh.classes(n);pred=Counter(sh.terms(n));before=len(ex)
        def compare(key,alt):
            for x in sorted(obs^set(alt)):issue(n,key,hex(x),int(x in alt),int(x in obs))
        compare('A templates',ref)
        for x in sorted(obs):
            pr=sh.profile(sh.lang(n,x));v=widths(adj(n,x))
            issue(n,'literal residuals',hex(x),list(pr),v)
            issue(n,'retained peak',hex(x),2,max(pr))
            ret.append(dict(n=n,mask=hex(x),m=x.bit_count(),shape=ref.get(x,'unlisted'),profile=list(pr),W=max(pr),S=sum(pr)))
        g=task('group',n)
        check(sum(t for m,w,t in g['joint'])==1<<(n-1),'group coverage')
        for s,w,predicted in g['errors']:issue(n,'D natural',hex(2*s),predicted,w)
        if n<=perm:
            from math import factorial
            check(len(g['orders'])==1<<(n-1),'missing orders')
            for r in g['orders']:
                check(sum(r[k] for k in ['better','equal','worse'])==factorial(n),'order count')
                issue(n,'D permutation',r['endpoints'],r['natural'],r['best'])
                orders.append(r)
        if n<=gray:
            z=task('cube',n);compare('literal Gray traversal',z['accepted'])
            for m,w,s,t in z['joint']:joint.append(dict(n=n,m=m,W=w,S=s,count=t))
        if 4<=n<=loc:
            z=task('local',n);compare('C local constraints',z['accepted'])
            check(len(z['accepted'])+z['pruned']==1<<nn,'local coverage')
        # Coefficients of product (1 + z^j) for grouped endpoint choices.
        ways=[1]+[0]*nn
        for j in range(1,n):
            for h in range(nn,j-1,-1):ways[h]+=ways[h-j]
        for m in range(nn+1):
            families=[(w,t) for l,w,t in g['joint'] if l==m]
            check(sum(t for w,t in families)==ways[m],'grouped size coefficient')
            wg=min(w for w,t in families)
            wu=2 if hist[m] else wg
            issue(n,'B coefficient',m,pred[m],hist[m])
            issue(n,'D group optimum',m,2 if m<n or m==2*n-3 else 3,wg)
            if n<=gray:
                js=[r for r in joint if r['n']==n and r['m']==m]
                check(sum(r['count'] for r in js)==comb(nn,m),'Gray binomial coverage')
                issue(n,'minimum U',m,wu,min(r['W'] for r in js))
                issue(n,'Gray coefficient',m,hist[m],sum(r['count'] for r in js if r['W']==2))
            K=1+n+m
            r=dict(n=n,m=m,K=K,N_formula=pred[m],N_observed=hist[m],G_codes=sum(t for w,t in families),W_G=wg,W_U=wu,delta=wg-wu)
            cases.append(r)
            if m and K&(K-1)==0:grid.append(dict(k=K.bit_length()-1,**r))
        total=(n*n+15*n-38)//2
        issue(n,'B total','all',total,len(obs))
        totals.append(dict(n=n,cohort='replay' if n<=14 else 'extension',tested=e['trials'],retained=len(obs),formula=total,
          all_graphs=1<<nn if n<=gray else None,local=int(4<=n<=loc),grouped=1<<(n-1),discrepancies=len(ex)-before))
    return dict(coverage=totals,patterns=patterns,coefficients=cases,dyadic=grid,graphs=ret,orders=orders,gray_joint=joint),ex
