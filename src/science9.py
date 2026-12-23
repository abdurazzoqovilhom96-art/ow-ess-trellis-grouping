"""Measurements, raw-data reduction and verification for the new study."""
from base import *
from fractions import Fraction as F
from statistics import median
from itertools import permutations
from collections import Counter,defaultdict
from math import comb
import shapes as sh,graph9,bridge9,energy8 as en,recheck,random

def pair(b):
    q=(1<<b)-1;n=q+3
    # Vertex j (zero based) contributes j earlier edges.
    g=graph9.grouped(n,sum(1<<j for j in (n-4,n-3,n-2)))
    u=tuple(((1<<n)-8 if j<3 else 7) for j in range(n))
    def language(a):
        return [tuple(map(int,s)) for s in sorted(sh.lang(n,graph9.encode(a)))]
    return n,{'G':language(g),'U':language(u)}
def product_data(root,b,quick):
    n,c=pair(b);K=len(c['G']);functions={};rows=[]
    for f,code in c.items():
        raw,r,u,_=en.codec_bytes(code,n)
        check(all(r(x)==i and u(i)==x for i,x in enumerate(code)),'product rank/unrank')
        put(root/'binary'/f'prod_{b}_{f}.bin',raw)
        functions[f]=(r,u)
    repeat=max(1,(256 if quick else 1024)//K)
    rounds=2 if quick else P['graph']['paired']
    rng=random.Random(P['seed']+b)
    sequence=['GU','UG']*(rounds//2);rng.shuffle(sequence)
    for i,order in enumerate(['GU','UG']+sequence):
        for j,f in enumerate(order):
            r,u=functions[f]
            start=time.perf_counter_ns()
            for _ in range(repeat):cod=list(map(r,c[f]))
            t=time.perf_counter_ns()
            for _ in range(repeat):dec=list(map(u,range(K)))
            end=time.perf_counter_ns()
            check(dec==c[f] and cod==list(range(K)),'timed round trip')
            rows.append(dict(n=n,b=b,family=f,K=K,words=repeat*K,phase='warmup' if i<2 else 'measured',trial=i-1,sequence=j+1,
                             rank_ns=t-start,unrank_ns=end-t))
    return rows
def exponents(quick):return P['graph']['products'][:1] if quick else P['graph']['products']
def run(root,quick):
    for b in exponents(quick):
        print('Paired product benchmark, exponents 2 and',b,flush=True)
        cached(root,f'prod_{b}',lambda:product_data(root,b,quick))
def products(root,quick,issues):
    summary=[];trials=[];profiles=[];speeds=[]
    for b in exponents(quick):
        n,c=pair(b);K=1<<(2+b)
        tag=f'prod_{b}';tim=checked(root/'tasks'/(tag+'.json'),tag);trials.extend(tim)
        row=dict(n=n,k=2+b,K=K,rate=str(F(b+2,n)),m=3*(n-3))
        rounds=2 if quick else P['graph']['paired']
        check(len(tim)==(rounds+2)*2,'product trial count')
        for i in range(-1,rounds+1):
            t=[r for r in tim if r['trial']==i]
            check(sorted(x['sequence'] for x in t)==[1,2] and sorted(x['family'] for x in t)==['G','U'],'trial pairing')
            check(all(x['phase']==('warmup' if i<=0 else 'measured') and x['n']==n and x['K']==K and x['b']==b
                      and x['rank_ns']>0 and x['unrank_ns']>0 and x['words']==max(K,256 if quick else 1024) for x in t),'measurement metadata')
        for f,C in c.items():
            raw=(root/'binary'/f'prod_{b}_{f}.bin').read_bytes()
            check(len(C)==K and recheck.inspect_bytes(raw)==list(map(en.chars,C)),'product serialization')
            prof=sh.profile(C)
            row['W_'+f]=max(prof);row['S_'+f]=sum(prof);row['bytes_'+f]=len(raw)
            check(len(raw)==12+4*n+32*(1+sum(prof)),'state and byte count')
            for j,w in enumerate(prof,1):profiles.append(dict(n=n,family=f,cut=j,W=w))
            row['threes_'+f]=sum(map(sum,C))
            exp=3 if f=='G' else 2
            if max(prof)!=exp:issues.append(dict(n=n,test='product peak',key=f,expected=str(exp),observed=str(max(prof))))
        check(row['threes_G']==row['threes_U']==n+2*row['m'],'pooled counts')
        row['energy']=str(1+F(8*row['threes_G'],n*K))
        row['TV_max']=str(max(F(abs(sum(x)-sum(y)),K) for x,y in zip(zip(*c['G']),zip(*c['U']))))
        summary.append(row)
        for what in ('rank','unrank'):
            vals={}
            for f in c:
                slot=[r for r in tim if r['family']==f and r['phase']=='measured']
                check(len(slot)==(2 if quick else 12) and sum(r['sequence']==1 for r in slot)*2==len(slot),'unbalanced trials')
                vals[f]={r['trial']:F(r[what+'_ns'],r['words']) for r in slot}
            check(vals['G'].keys()==vals['U'].keys() and len(vals['G'])==len(slot),'unpaired timings')
            d=[vals['G'][i]-vals['U'][i] for i in sorted(vals['G'])]
            rng=random.Random(P['seed']+b)
            dist=sorted(median(rng.choices(d,k=len(d))) for i in range(3000)) if not quick else []
            speeds.append(dict(n=n,op=what,pairs=len(d),G=str(median(vals['G'].values())),U=str(median(vals['U'].values())),
               diff=str(median(d)),low=str(dist[74]) if dist else None,high=str(dist[2924]) if dist else None))
    return dict(products=summary,product_trials=trials,product_profiles=profiles,product_times=speeds)

def conditioned(root,r):
    n,k,m=r['n'],r['k'],r['m'];B,D,G=en.data(r)
    def category(x):return (int(3 in x),int(x.count(1)==4))
    def sig(ids):return tuple(map(sum,zip(*(category(D[i]) for i in ids))))
    strata=Counter(category(x) for x in D)
    check(set(strata)<={(0,1),(1,0),(0,0)} and all(len({tuple(sorted(x)) for x in D if category(x)==v})==1 for v in strata),'boundary types')
    def counts(a,b):
        return [n*m-2*a-3*(m-a-b)-5*b, a+4*b+(m-a-b), b+2*(m-a-b),a]
    examples={}
    h=defaultdict(Counter);g=defaultdict(Counter);t=Counter()
    for start in range(0,r['U'],P['chunk']):
        tag=f'e{n}_{k}_U_{start}'
        part=checked(root/'tasks'/(tag+'.json'),tag)
        chk=Counter()
        for a,b,w,s,c in part['pooled']:h[a,b][w]+=c;chk[w,s]+=c
        check(len(part['witnesses'])==len({(a,b) for a,b,w,s,c in part['pooled']}),'missing conditional examples')
        for a,b,w,s,ids in part['witnesses']:
            check(len(ids)==m and sorted(set(ids))==ids and 0<=ids[0]<=ids[-1]<len(D) and sig(ids)==(a,b),'U composition')
            check((w,s)==min((x,y) for l,j,x,y,t in part['pooled'] if (a,b)==(l,j) and t>0),'shard composition optimum')
            rec=(w,s,ids);key=(a,b,'U')
            examples[key]=min(examples.get(key,rec),rec)
        check(chk=={(w,s):c for w,s,c in part['hist']},'conditional histogram vs shard')
    for ids in en.groups(G,m):
        v=sh.profile(B+[D[i] for i in ids]);w=max(v);g[sig(ids)][w]+=1;t[w]+=1
        rec=(w,sum(v),ids);key=(*sig(ids),'G')
        examples[key]=min(examples.get(key,rec),rec)
    check(t==dict(r['G_fit']['hist']),'direct grouped histogram')
    choice=sig(r['G_fit']['ids']);rows=[];distro=[]
    for (a,b),cnt in sorted(h.items()):
        check(sum(cnt.values())==comb(strata[1,0],a)*comb(strata[0,1],b)*comb(strata[0,0],m-a-b),'multivariate hypergeometric count')
        gg=g[a,b];v=min(cnt);u=min(gg) if gg else None
        check(not gg or gg<=cnt,'conditional inclusion')
        rows.append(dict(n=n,k=k,sevens=a,four_threes=b,boundary_counts=counts(a,b),G_choices=sum(gg.values()),U_choices=sum(cnt.values()),
          W_G=u,W_U=v,delta=u-v if gg else None,chosen_G=int(choice==(a,b)),ties_U=cnt[v]))
        for w,num in sorted(cnt.items()):distro.append(dict(n=n,k=k,sevens=a,four_threes=b,W=w,U=num,G=gg[w]))
    check(sum(x['U_choices'] for x in rows)==r['U'] and sum(x['G_choices'] for x in rows)==r['G'],'conditional total')
    proof=[]
    for (a,b,f),(w,s,ids) in sorted(examples.items()):
        words=[en.chars(D[i]) for i in ids]
        actual=Counter(''.join(words))
        check([actual[i] for i in '1357']==counts(a,b),'amplitude count mismatch')
        profile=recheck.profile([en.chars(x) for x in B]+words)
        check((max(profile),sum(profile))==(w,s) and w==min((h if f=='U' else g)[a,b]),'conditional witness replay')
        proof.append(dict(n=n,k=k,sevens=a,four_threes=b,family=f,W=w,S=s,profile=profile,boundary=words))
    check(len(proof)==len(rows)+sum(bool(x['G_choices']) for x in rows),'conditional witness coverage')
    return rows,distro,proof
def energy_controls(root,a):
    allpos=[];pooled=[];details=[];orders=[];proofs=[]
    for r in a['allcases']:
        n,k=r['n'],r['k'];g,u=r['G_fit'],r['U_fit']
        same=pos=ident=None
        if g:
            same=Counter(''.join(g['boundary']))==Counter(''.join(u['boundary']))
            pos=g['marginals']==u['marginals'];ident=g['ids']==u['ids']
            tv=[str(F(sum(abs(x-y) for x,y in zip(a,b)),2*(1<<k))) for a,b in zip(g['marginals'],u['marginals'])]
            check(tv==r['TV'] and pos==all(F(t)==0 for t in tv),'position count replay')
        best=u['score'][0]
        allpos.append(dict(n=n,k=k,cohort=r['cohort'],status=r['status'],same_pool=same,same_positions=pos,same_code=ident,
          U_seen=best,valid_upper=min(best,g['score'][0]) if g else best,lower=best if u['exact'] else r['lower']))
        if [n,k] not in P['graph']['conditioned']:continue
        rs,ds,ws=conditioned(root,r);proofs.extend(ws);pooled.extend(rs);details.extend(ds)
        for f in ('G','U'):
            C=recheck.inspect_bytes((root/'binary'/f'{n}_{k}_{f}.bin').read_bytes())
            for p in permutations(range(n)):
                v=sh.profile([''.join(x[i] for i in p) for x in C])
                orders.append(dict(n=n,k=k,family=f,order=''.join(str(i+1) for i in p),peak=max(v),states=sum(v),profile=list(v)))
    refs=[bridge9.row(y) for y in bridge9.groups()]
    ref=next(x for x in a['allcases'] if (x['n'],x['k'])==(4,6))
    for r in refs:r['same_G']=int(r['boundary'].split()==ref['G_fit']['boundary'])
    return dict(position_test=allpos,pooled=pooled,pooled_hist=details,pooled_witnesses=proofs,fixed_orders=orders,prior_control=refs)
def crosscheck(data,a,issues):
    cells={(z['n'],z['m']):z for z in data['coefficients']}
    rows=[]
    for case in a['allcases']:
        key=case['n'],case['m']
        if case['T']!=2 or key not in cells:continue
        x=cells[key];g,u=case['G_fit'],case['U_fit']
        check(g and u['exact'] and x['K']==2**case['k'],'overlap must be paired and exact')
        observed=sum(t for w,s,t in u['joint'] if w==2)
        row=dict(n=key[0],k=case['k'],m=key[1],N2_graph=x['N_observed'],N2_energy=observed,
            count_graph=x['G_codes'],count_energy=g['count'],G_graph=x['W_G'],G_energy=g['score'][0],
            U_graph=x['W_U'],U_energy=u['score'][0])
        mismatch=[]
        for field in ['N2','count','G','U']:
            first=row[field+'_graph'];second=row[field+'_energy']
            if first!=second:
                mismatch.append(field)
                issues.append(dict(n=x['n'],test='T2 overlap '+field,key=str(x['m']),expected=str(first),observed=str(second)))
        rows.append(dict(**row,agreement=not mismatch))
    check(rows,'missing T2 cross-check')
    return rows

def reduce(root,a,mode):
    quick=mode=='SMOKE'
    data,issues=graph9.reduce(root,quick)
    data.update(products(root,quick,issues));data.update(energy_controls(root,a))
    data['T2_overlap']=crosscheck(data,a,issues)
    for x in data['position_test']:
        if x['same_positions']!=x['same_code']:
            issues.append(dict(n=x['n'],test='position equivalence',key=str(x['k']),expected=str(x['same_code']),observed=str(x['same_positions'])))
    nt=sum(x['discrepancies'] for x in data['coverage'])
    state=dict(mode=mode,primary='TEST_ONLY' if quick else ('MISMATCH' if nt else 'NO_MISMATCH_ON_GRID'),
               graph_issues=nt,overlap_issues=sum(x['test'].startswith('T2 overlap') for x in issues),product_issues=sum(x["test"]=="product peak" for x in issues),position_issues=sum(x["test"]=="position equivalence" for x in issues),issues=issues,limits=graph9.limits(quick),
               counts={k:len(v) for k,v in data.items()},priority='UNVERIFIED',external_review='PENDING',submission='HOLD')
    return data,state
def verify(y,a,m,state):
    data,s=reduce(y[1],a,m['mode']);folder=y[1].parent/'00_PAPER'
    check(state['primary']==s['primary'] and get(y[2]/'V9.json')==s,'graph replay')
    for name,rows in data.items():
        loaded=read(y[1]/'v9'/(name+'.csv'))
        check(len(loaded)==len(rows) and all(all(x[k]==('' if v is None else pack(v).decode() if isinstance(v,list) else str(v)) for k,v in z.items()) for x,z in zip(loaded,rows)),'data replay '+name)
    items=get(folder/'assets.json')
    from paperdata import table_specs
    expected={f'F{i:02d}' for i in range(1,6)}
    for tag,title,key,rows,cap in table_specs(data):
        expected.update([tag] if len(rows)<=16 else [f'{tag}_{i+1:02d}' for i in range((len(rows)+15)//16)])
    check(len(items)==len(expected) and {x['id'] for x in items}==expected,'paper asset set')
    for item in items:
        f=folder/item['path']
        check(sha(f)==item['sha256'] and f.read_bytes()[:8]==b'\x89PNG\r\n\x1a\n','paper figure')
    check((folder/'REPORT.pdf').read_bytes().startswith(b'%PDF-') and (folder/'REPORT.html').is_file(),'report')
    from paperdata import table_specs,negative,narrative
    def same(path,rows):
        rr=read(path)
        check(len(rr)==len(rows) and all(r=={k:('' if v is None else str(v)) for k,v in t.items()} for r,t in zip(rr,rows)),'derived table '+path.name)
    for tag,_,_,rows,_ in table_specs(data):same(folder/'tables'/(tag+'.csv'),rows)
    same(y[12]/'graph_and_control_flags.csv',s['issues'])
    same(y[13]/'V9_limits.csv',negative(data))
    md=(folder/'REPORT.md').read_text(encoding='utf-8')
    check(all(h in md and t in md for h,t in narrative(data,s,a)),'narrative replay')
    check({x['id'] for x in items} >= {f'F{i:02d}' for i in range(1,6)},'chart set')
    for x in items:
        path=folder/x['path']
        check(path.with_suffix('.pdf').is_file() and path.with_suffix('.svg' if x['id'][0]=='F' else '.tex').is_file(),'publication formats')
    with zipfile.ZipFile(folder/'tables/Tables.xlsx') as z:check(z.testzip() is None,'table workbook')
    covered=Counter()
    for row in read(y[20]/'replication_png.csv'):
        src=row['source'];check(sha(y[8]/row['file'])==row['sha256'],'appendix PNG')
        check(covered[src]+1==int(row['first'])<=int(row['last']),'appendix pagination')
        covered[src]=int(row['last'])
    check(len(covered)==6 and all(len(read(y[8]/k))==v for k,v in covered.items()),'appendix rows')
