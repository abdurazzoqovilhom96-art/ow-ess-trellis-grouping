"""Independent read-only reductions. No production search functions imported."""
from base import *
from collections import Counter,defaultdict
from fractions import Fraction as F
from statistics import median
from math import comb
from itertools import product
import random,struct
def profile(C):
    rows=[]
    for j in range(1,len(C[0])):
        v=defaultdict(set)
        for w in C:v[w[:j]].add(w[j:])
        rows.append(len(set(map(frozenset,v.values()))))
    return rows
def inspect_bytes(raw):
    n,r,K=struct.unpack_from('<III',raw);off=12;layers=[]
    for j in range(n):
        num=struct.unpack_from('<I',raw,off)[0];off+=4
        layers.append([[struct.unpack_from('<iI',raw,off+8*(4*i+j)) for j in range(4)] for i in range(num)])
        off+=32*num
    check(off==len(raw) and r==3,'binary format')
    last=[1]
    for lay in reversed(layers):
        check(all(d>=-1 and (last[d] if d>=0 else 0)==w for row in lay for d,w in row),'binary counts')
        last=[sum(w for _,w in row) for row in lay]
    check(last==[K],'binary root')
    active=[('',0)]
    for lay in layers:active=[(s+'1357'[i],d) for s,q in active for i,(d,w) in enumerate(lay[q]) if d>=0]
    return [s for s,q in active]
def literal_score(words):
    # Count the labels of each distinct residual, including the root.
    states=profile(words);arcs=0
    for j in range(len(words[0])):
        byprefix=defaultdict(list)
        for w in words:byprefix[w[:j]].append(w[j:])
        for residual in {tuple(sorted(v)) for v in byprefix.values()}:
            arcs+=len({v[0] for v in residual})
    return [max(states),sum(states),arcs]

def grouped_replay(base,boundary,groups,m):
    # Independent traversal, processing groups in descending size.
    blocks=sorted((tuple(sorted(c)) for c in groups),key=lambda g:(-len(g),g))
    rest=[0]*(len(blocks)+1)
    for i in reversed(range(len(blocks))):rest[i]=rest[i+1]+len(blocks[i])
    hist=Counter();best=None
    def scan(i,left,items):
        nonlocal best
        if left==0:
            ids=sorted(items)
            value=literal_score(base+[boundary[k] for k in ids])
            hist[tuple(value[:2])]+=1
            if best is None or (value,ids)<best:best=value,ids
            return
        if left>rest[i]:return
        if len(blocks[i])<=left:scan(i+1,left-len(blocks[i]),items+blocks[i])
        scan(i+1,left,items)
    scan(0,m,())
    return hist,best

def energy(r,root):
    n,k,m,t=[r[x] for x in ('n','k','m','T')]
    def build(s,left):
        if len(s)==n:yield (s,left);return
        for a in '1357':
            q=(int(a)**2-1)//8
            if q<=left:yield from build(s+a,left-q)
    bb=[];dd=[]
    for w,q in build('',t):(bb if q else dd).append(w)
    check(len(bb)==r['B'] and len(dd)==r['D'] and len(bb)+m==2**k,'shell data')
    gs=defaultdict(set)
    for i,s in enumerate(dd):
        z=s.rstrip('1')
        gs[len(z),z[-1]].add(i)
    ways=[1]+[0]*m
    for L in gs.values():
        for a in range(m,len(L)-1,-1):ways[a]+=ways[a-len(L)]
    check(ways[m]==r['G'] and comb(len(dd),m)==r['U'],'subset counts')
    actual,best=grouped_replay(bb,dd,list(gs.values()),m)
    check(sum(actual.values())==ways[m],'literal grouped count')
    check(r['U_fit']['count']==(min(r['U'],P['stress_limit']) if r['cohort']=='stress' else r['U']),'planned visitation count')
    for f in ('G','U'):
        q=r[f+'_fit']
        if not q:check(f=='G' and ways[m]==0,'missing solution');continue
        ids=q['ids'];check(len(set(ids))==m and all(0<=i<len(dd) for i in ids),'selection')
        if f=='G':check(all(not L.intersection(ids) or L.issubset(ids) for L in gs.values()),'partial group')
        C=sorted(bb+[dd[i] for i in ids]);prof=profile(C)
        check(q['boundary']==[dd[i] for i in ids] and q['profile']==prof and q['score'][:2]==[max(prof),sum(prof)],'width or witness')
        check(F(sum(int(c)**2 for s in C for c in s),n*len(C))==F(r['mean']),'energy')
        check(inspect_bytes((root/'binary'/f'{n}_{k}_{f}.bin').read_bytes())==C,'binary language')
        check(q['score']==literal_score(C),'witness arc count')
        check(len({(w,s) for w,s,_ in q['joint']})==len(q['joint']) and all(t>0 for w,s,t in q['joint']),'unique positive histogram cells')
        if f=='G':
            check((q['score'],ids)==best and actual=={(w,s):t for w,s,t in q['joint']},'literal grouped histogram or tie break')
        hist=Counter();sr=Counter()
        for a,b,v in q['joint']:hist[a]+=v;sr[b]+=v
        check(min(hist)==max(prof) and q['count']==sum(hist.values()) and hist==dict(q['hist']),'histogram')
        check(q['total']==r[f] and q['exact']==(q['count']==r[f]),'coverage')
        smin=min(sr);Ws=[a for a,b,v in q['joint'] if b==smin]
        check((min(Ws),max(Ws),sr[smin],min(Ws)-min(hist),hist[min(hist)])==(q['w_at_s_min'],q['w_at_s_max'],q['ties_s'],q['delta_sw'],q['ties_w']),'joint profile')
        check(q['intersection']==sum(v for a,b,v in q['joint'] if b==smin and a==min(hist)),'common minimizers')
        if f=='U':
            j=Counter();pos=0;winner=None
            for file in sorted((root/'tasks').glob(f'e{n}_{k}_U_*.json'),key=lambda x:int(x.stem.split('_')[-1])):
                p=checked(file,file.stem);check(p['start']==pos,'partition gap');pos+=p['count']
                check(p['count']>0 and sum(t for w,s,t in p['hist'])==p['count'] and all(t>0 for w,s,t in p['hist']),'partition size')
                check(min((w,s) for w,s,t in p['hist'])==tuple(p['score'][:2]),'partition optimum')
                candidate=p['score'],p['ids']
                if winner is None or candidate<winner:winner=candidate
                for a,b,v in p['hist']:j[a,b]+=v
            check((q['score'],ids)==winner,'merged U winner')
            check(pos==q['count'] and j=={(a,b):v for a,b,v in q['joint']},'partition histogram')
        check([[l.count(c) for c in '1357'] for l in zip(*C)]==q['marginals'],'marginals')
    if r['G_fit'] and r['U_fit']['exact']:
        check(actual<=Counter({(w,s):t for w,s,t in r['U_fit']['joint']}),'grouped inclusion by W and S')
    if r['status']=='EXACT_ENUM':
        check(r['delta']==r['G_fit']['score'][0]-r['U_fit']['score'][0]>=0,'paired gap')
    return True
def eta(a):
    h=a['summary'];n,r,d=[h[k] for k in ('n','r','d')];p=d-1;L=1<<(n-1)
    check(len(a['cases'])==L-1,'cut count')
    edges={}
    for i,j,b,x,y in a['lower_edges']:
        vals=[comb(i,u)*comb(n-j,v)*r**(u+v) for u,v in product(range(p+1),repeat=2)
              if u<=i and v<=n-j and 0<=d-u-v<=j-i]
        check(min(vals)==b==comb(i,x)*comb(n-j,y)*r**(x+y),'lower edge');edges[i,j]=b
    bits={}
    for u in a['witnesses']:
        words=list(map(tuple,u['words']))
        check(len(words)==len(set(words)) and all(len(x)==n and n-x.count(0)==d for x in words),'shell')
        # Independent row signatures use the largest full radius and the
        # actual added shell suffixes. Full rows share one integer signature.
        widths=[]
        for j in range(1,n):
            rows=defaultdict(set)
            for v in words:rows[v[:j]].add(v[j:])
            count=Counter(j-k.count(0) for k in rows)
            classes=set()
            for k in range(min(p,j)+1):
                if count[k]<comb(j,k)*r**k:classes.add(min(n-j,p-k))
            for prefix,V in rows.items():
                k=d-(j-prefix.count(0))
                classes.add(k if len(V)==comb(n-j,k)*r**k else (k,tuple(sorted(V))))
            widths.append(len(classes))
        check(widths==u['profile'],'witness width')
        bits[u['id']]=(len(words),sum(1<<j for j,v in enumerate(widths) if v<=d))
    for m,row in enumerate(a['cases'],1):
        seq=[0]+[x for x in range(p,n-p+1) if m&(1<<(x-1))]+[n]
        check(row['mask']==m and row['lower']==min(edges[i,j] for i,j in zip(seq,seq[1:])),'mask LB')
        if row['upper'] is not None:
            N,t=bits[row['witness']];check(N==row['upper'] and m&t==m,'threshold UB')
        if row['rp_witness'] is not None:
            N,t=bits[row['rp_witness']];check(N==r*p and m&t==m,'rp witness')
        if row['rp_state']=='EXCLUDED_BOUND':check(row['lower']>r*p,'rp exclusion')
    return True
def rel(folder):
    t=defaultdict(list);q=[]
    for x in read(folder/'timings.csv'):
        if int(x['trial'])>0:t[(x['n'],x['k'],x['j']),x['method']].append(int(x['ns']))
    for x in read(folder/'bounds.csv'):
        if int(x['T3_num']):q.append(F(int(x['REL120_num']),int(x['T3_num'])))
    rat=[F(median(v),median(t[a,'REL120'])) for (a,b),v in t.items() if b=='T3']
    return dict(Q=str(median(q)) if q else None,speed=str(median(rat)),eligible=len(q))
def bct(folder):
    C=read(folder/'constructions.csv');groups=defaultdict(list)
    for r in C:
        if r['in_budget'] in ('1','True') and int(r['size'])==1<<int(r['k']):groups[r['n'],r['k'],r['trial'],r['z']].append(r)
    dec=Counter()
    for row in read(folder/'coverage.csv'):
        if row['comparison']=='legacy36':continue
        def val(z):return min((F(x['loss_exact']) for x in groups[row['n'],row['k'],row['trial'],z] if int(x['W'])<=int(row['w'])),default=None)
        a,b=val('none'),val('4')
        code=('NEITHER' if a is b is None else 'NO_F1' if a is None else 'NO_BCT' if b is None else 'WIN' if a>b else 'LOSS' if a<b else 'TIE')
        check(code==row['result'],'BCT replay')
        if row['comparison']=='fixed':dec[code]+=1
    return dict(dec)
