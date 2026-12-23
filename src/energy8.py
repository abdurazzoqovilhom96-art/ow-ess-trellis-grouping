"""Exact shell search. Shards partition lexicographic combination ranks."""
from base import *
from collections import Counter,defaultdict
from fractions import Fraction as F
from itertools import combinations,islice,product
from math import comb
from statistics import median
from functools import lru_cache
import struct,random
import energy_verify as independent
from study import codec
A=(0,1,3,6)
def words(n,t):
    if n==0:
        if not t:yield ()
        return
    for i,c in enumerate(A):
        if 0<=t-c<=6*(n-1):
            for tail in words(n-1,t-c):yield (i,)+tail
def chars(x):return ''.join(str(2*i+1) for i in x)
def data(row):
    n,t=row['n'],row['T']
    b=sorted(x for h in range(t) for x in words(n,h));d=list(words(n,t))
    g=defaultdict(list)
    for i,x in enumerate(d):
        h=max(a for a in range(n) if x[a]);g[h,x[h]].append(i)
    check((len(b),len(d),len(g))==(row['B'],row['D'],row['groups']),'shell generation')
    return b,d,list(g.values())
def groups(g,m):
    def rec(i,left,ids):
        if left==0:
            yield sorted(ids);return
        for j in range(i,len(g)):
            if len(g[j])<=left:yield from rec(j+1,left-len(g[j]),ids+g[j])
    yield from rec(0,m,[])
def position(c,q,r):
    # Inverse of lexicographic subset rank. Avoid walking earlier checkpoints.
    out=[];a=0
    while q:
        v=comb(c-a-1,q-1)
        if r>=v:r-=v
        else:out.append(a);q-=1
        a+=1
    return out
def engine(B,D,n,invert):
    # Each cut has one suffix bit per distinct continuation. Maintain row
    # multiplicities and a mask-to-outdegree map for the active residuals.
    changes=[[] for _ in D];ws=[];degree=0
    for j in range(n):
        rows={};bits={};labels=[0]*4
        for x in B:
            k=x[:j];s=x[j:];b=1<<bits.setdefault(s,len(bits))
            rows[k]=rows.get(k,0)|b;labels[x[j]]|=b
        extra=[]
        for x in D:
            k=x[:j];s=x[j:];b=1<<bits.setdefault(s,len(bits))
            labels[x[j]]|=b;extra.append((k,b))
            rows[k]=rows.get(k,0)|(b if invert else 0)
        idx={key:i for i,key in enumerate(rows)}
        rr=list(rows.values());freq=Counter(rr);freq.pop(0,None)
        ws.append(len(freq))
        deg={mask:sum(bool(mask&a) for a in labels) for mask in freq};degree+=sum(deg.values())
        for i,(k,b) in enumerate(extra):changes[i].append((j,idx[k],b,rr,freq,deg,labels))
    def flip(i):
        nonlocal degree
        for j,k,b,rows,freq,deg,L in changes[i]:
            x=rows[k];y=x^b;rows[k]=y
            if x:
                if freq[x]==1:
                    del freq[x];ws[j]-=1;degree-=deg.pop(x)
                else:freq[x]-=1
            if y:
                if y in freq:freq[y]+=1
                else:
                    freq[y]=1;ws[j]+=1
                    a=bool(y&L[0])+bool(y&L[1])+bool(y&L[2])+bool(y&L[3])
                    deg[y]=a;degree+=a
    return flip,ws,lambda:degree
def shard(B,D,n,m,eng,start,count):
    c=len(D);q=min(m,c-m);inv=m>c-m;universe=set(range(c))
    flip,ws,arcs=eng
    h=Counter();best=None;take=position(c,q,start)
    # Base 8 encodes two multiplicities because m=6 in both strata.
    strata=Counter();examples={};codes=None
    if n in (4,5) and m==6 and c in (24,55) and all(sum(A[k] for k in x)==7 for x in D):
        codes=[int(3 in x)*8+int(x.count(1)==4) for x in D]
        check(not inv,'composition direction')
    for x in take:flip(x)
    for step in range(count):
        W=max(ws);S=sum(ws)-1;h[W,S]+=1
        if codes:
            a,b=divmod(sum(codes[j] for j in take),8)
            strata[a,b,W,S]+=1
            if (a,b) not in examples or (W,S)<examples[a,b][:2]:
                examples[a,b]=(W,S,take.copy())
        if best is None or (W,S)<=best[0][:2]:
            key=(W,S,arcs())
            if best is None or key<=best[0]:
                ids=sorted(universe.difference(take)) if inv else take.copy()
                if best is None or (key,ids)<best[:2]:best=key,ids,ws[1:]
        if step+1==count:break
        i=q-1
        while i>=0 and take[i]==c-q+i:i-=1
        check(i>=0,'partition exceeds shell')
        for j in range(i,q):
            v=take[i]+1 if j==i else take[j-1]+1
            if take[j]!=v:flip(take[j]);take[j]=v;flip(v)
    for x in take:flip(x)
    key,ids,prof=best
    check(independent.direct_score(B+[D[i] for i in ids],n)==(list(key),prof),'shard witness')
    return dict(start=start,count=count,witnesses=[[*k,*v] for k,v in sorted(examples.items())],pooled=[[*k,v] for k,v in sorted(strata.items())],hist=[[a,b,t] for (a,b),t in sorted(h.items())],score=list(key),ids=ids,profile=prof)
def reduce_parts(parts,total):
    hh=Counter();off=0
    for t in parts:
        check(t['start']==off and t['count']==sum(z[2] for z in t['hist']),'shard coverage')
        hh.update({(a,b):v for a,b,v in t['hist']});off+=t['count']
    check(off<=total,'excess codes')
    best=min(parts,key=lambda x:(x['score'],x['ids']))
    W=min(a for a,b in hh);S=min(b for a,b in hh)
    sw=[a for a,b in hh if b==S];hw=Counter()
    for (a,b),v in hh.items():hw[a]+=v
    check(W==best['score'][0] and hh[tuple(best['score'][:2])]>0,'minimum mismatch')
    return dict(score=best['score'],ids=best['ids'],profile=best['profile'],count=off,total=total,
        exact=off==total,hist=[list(q) for q in sorted(hw.items())],joint=[[a,b,v] for (a,b),v in sorted(hh.items())],
        s_min=S,w_at_s_min=min(sw),w_at_s_max=max(sw),ties_s=sum(hh[a,S] for a in sw),
        ties_w=hw[W],intersection=hh[W,S],delta_sw=min(sw)-W)
def solve(out,row,chunk=None,stop=None,progress=True):
    n,k,m=(row[u] for u in ['n','k','m']);key=f'e{n}_{k}'
    B,D,G=data(row);c=len(D);total=comb(c,m)
    check(total==row['U'] and m+len(B)==1<<k,'case counts')
    def grouped():
        hh=Counter();best=None
        for ids in groups(G,m):
            sc,pr=independent.direct_score(B+[D[i] for i in ids],n)
            hh[tuple(sc[:2])]+=1
            if best is None or (sc,ids)<best[:2]:best=(sc,ids,pr)
        check(sum(hh.values())==row['G'],'group DP mismatch')
        if not hh:return None
        return reduce_parts([dict(start=0,count=row['G'],hist=[[a,b,v] for (a,b),v in hh.items()],score=best[0],ids=best[1],profile=best[2])],row['G'])
    g=cached(out,key+'_G',grouped)
    lim=min(total,P['stress_limit']) if row['cohort']=='stress' else total
    chunk=chunk or P['chunk'];parts=[];eng=engine(B,D,n,2*m>c)
    elapsed=0;amount=0
    for start in range(0,lim,chunk):
        part=min(chunk,lim-start);tic=time.perf_counter()
        q=cached(out,f'{key}_U_{start}',lambda:shard(B,D,n,m,eng,start,part))
        check((q['start'],q['count'])==(start,part),'wrong shard')
        parts.append(q);t=time.perf_counter()-tic
        if t>0.03:elapsed+=t;amount+=part
        if progress and (start//chunk%5==0 or start+part==lim):
            eta=str(round((lim-start-part)*elapsed/amount))+' s' if amount else 'pending'
            print(f'  {n},{k}: U {start+part:,}/{lim:,} ({(start+part)*100/lim:.1f}%). Elapsed {elapsed:.1f}s. Case ETA {eta}. Saved {key}_U_{start}',flush=True)
        if stop and len(parts)==stop:raise InterruptedError('test stop')
    u=reduce_parts(parts,total)
    cert=dict(method='PARTIAL',ruled_out=0)
    if g and u['exact']:
        check(g['score'][0]>=u['score'][0],'G inclusion')
        def certificate():
            ref=[row[t] for t in ('n','k','T','B','D','m','groups','U')]
            if c<800:return independent.prove(ref,u,g,None,key)
            # The admissible residual row cardinalities form intervals.
            # A disjoint subfamily is a lower bound valid for every selection.
            return dict(method='row_intervals',limit=lower_intervals(B,D,n)-1,ruled_out=total if lower_intervals(B,D,n)==u['score'][0] else 0)
        cert=cached(out,key+'_proof',certificate)
    ctrls={}
    for d in [1,-1]:
        for rev in [False,True]:
            ix=sorted(range(c),key=lambda i:D[i][::d],reverse=rev)[:m]
            ctrls[('lex' if d==1 else 'colex')+('_last' if rev else '_first')]=independent.direct_score(B+[D[i] for i in ix],n)[0][0]
    e=F(sum(sum((2*i+1)**2 for i in x) for x in B)+m*(n+8*row['T']),n*2**k)
    result=dict(**row,G_fit=g,U_fit=u,controls=ctrls,certificate=cert,mean=str(e),lower=lower_intervals(B,D,n))
    result['delta']=g['score'][0]-u['score'][0] if g and u['exact'] else None
    result['status']='INFEASIBLE_G' if not g else 'EXACT_ENUM' if u['exact'] else 'PARTIAL'
    for a in [g,u]:
        if not a:continue
        C=sorted(B+[D[i] for i in a['ids']])
        check(sum(sum((2*i+1)**2 for i in x) for x in C)==e*n*len(C),'energy equality')
        a['boundary']=[chars(D[i]) for i in a['ids']]
        a['marginals']=[[Counter(l)[i] for i in range(4)] for l in zip(*C)]
    if g:
        result['TV']=[str(F(sum(abs(x-y) for x,y in zip(a,b)),2*2**k)) for a,b in zip(g['marginals'],u['marginals'])]
    return result
def lower_intervals(B,D,n):
    limit=1
    for j in range(1,n):
        a=Counter(x[:j] for x in B);b=Counter(x[:j] for x in D)
        end=0;num=0
        for hi,lo in sorted((v+b[x],v) for x,v in a.items()):
            if lo>end:num+=1;end=hi
        limit=max(limit,num)
    return limit
def codec_bytes(C,n):
    tables,rank,unrank=codec(C,n,3)
    raw=bytearray(struct.pack('<III',n,3,len(C)))
    for rows,sizes in tables:
        raw+=struct.pack('<I',len(rows))
        for a in rows:
            for x in a:raw+=struct.pack('<iI',x,sizes[x] if x>=0 else 0)
    return bytes(raw),rank,unrank,tables
def bench_code(row,folder,quick):
    n,k=row['n'],row['k'];B,D,_=data(row)
    reps=3 if quick else P['replicates'];warm=P['warmups']
    C={};result=[];timing=[];ops={};K=2**k
    for name in ('G','U'):
        f=row[name+'_fit']
        if not f:continue
        C[name]=sorted(B+[D[i] for i in f['ids']])
        raw,r,u,t=codec_bytes(C[name],n)
        check(list(map(r,C[name]))==list(range(K)) and list(map(u,range(K)))==C[name],'codec mismatch')
        check([len(level) for level,_ in t[1:]]==f['profile'],'codec profile')
        filename=f'{n}_{k}_{name}.bin';put(folder/'binary'/filename,raw)
        result.append(dict(n=n,k=k,family=name,bytes=len(raw),words=K,file=filename,sha256=dig(raw)))
        ops[name]=(r,u)
    N=max(1,(256 if quick else 1024)//K)
    for j in range(-warm,reps):
        order=list(ops)[::1 if (j+n+k)%2==0 else -1]
        for ix,name in enumerate(order):
            r,u=ops[name];cc=C[name];cpu=time.process_time_ns();start=time.perf_counter_ns()
            codec_bytes(cc,n);mid=time.perf_counter_ns()
            for _ in range(N):list(map(r,cc))
            mid2=time.perf_counter_ns()
            for _ in range(N):list(map(u,range(K)))
            end=time.perf_counter_ns()
            timing.append(dict(n=n,k=k,family=name,trial=j+1,warmup=int(j<0),order=ix,
                words=K*N,build_ns=mid-start,rank_ns=mid2-mid,unrank_ns=end-mid2,wall_ns=end-start,cpu_ns=time.process_time_ns()-cpu,process_peak_bytes=memory_peak()))
    return dict(storage=result,timings=timing)
