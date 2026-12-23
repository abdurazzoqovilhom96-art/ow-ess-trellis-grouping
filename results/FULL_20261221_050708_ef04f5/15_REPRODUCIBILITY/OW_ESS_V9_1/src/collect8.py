"""Reduction from committed task records to publication tables."""
from base import *
import recheck,random
from energy8 import F,median,Counter,defaultdict
import evaluation
NAMES='RAW_DATA VALIDATION THEOREMS PROOFS NOVELTY BASELINES STATISTICS TABLES FIGURES ABLATION SENSITIVITY COUNTEREXAMPLES NEGATIVE_RESULTS PERFORMANCE REPRODUCIBILITY LITERATURE MANUSCRIPT SUPPLEMENTARY JOURNAL AUDIT FINAL_REPORTS CHECKSUMS'.split()
def paths(r):return {i:r/f'{i:02}_{v}' for i,v in enumerate(NAMES,1)}
def design(mode):
    full=mode=='FULL'
    cases=[r for r in P['cases'] if full or [r['n'],r['k']] in P['smoke']]
    etas=P['eta']+P['eta_extra'] if full else [[4,2,2],[4,2,3],[6,2,3],[8,3,3]]
    dps=P['historical_dp'] if full else [[4,2,3]]
    check(len(set(map(tuple,etas)))==len(etas),'duplicate cut family')
    return cases,etas,dps
def checkbench(folder,quick):
    a=recheck.rel(folder);b=recheck.bct(folder)
    val=evaluation.evaluate(folder,'smoke' if quick else 'full',False)
    check(F(a['speed'])==F(val['summary']['REL120']['S']) and a['Q']==val['summary']['REL120']['Q'],'timing reduction')
    return dict(rel=a,bct=b,decision=val['decision'])
def check_trials(case,code,mode):
    reps=P['replicates'] if mode=='FULL' else 3
    warm=P['warmups'];n,k=case['n'],case['k']
    families=['G','U'] if case['G_fit'] else ['U']
    expected={(trial,f) for trial in range(1-warm,reps+1) for f in families}
    seen=set();K=1<<k
    check(sorted(x['family'] for x in code['storage'])==families,'missing or duplicated binary table')
    for rec in code['storage']:
        f=rec['family'];q=case[f+'_fit']
        check((rec['n'],rec['k'],rec['words'],rec['file'])==(n,k,K,f'{n}_{k}_{f}.bin'),'storage case')
        check(rec['bytes']==12+4*n+32*(1+sum(q['profile'])),'dense storage identity')
    for v in code['timings']:
        t=v['trial'];f=v['family'];slot=t,f
        check(slot in expected and slot not in seen,'duplicate or unexpected timing observation')
        seen.add(slot)
        sequence=families[::1 if (t-1+n+k)%2==0 else -1]
        check((v['n'],v['k'],v['warmup'],v['order'])==(n,k,int(t<=0),sequence.index(f)),'trial phase, case or order')
        check(v['words']==max(K,1024 if mode=='FULL' else 256),'invalid batch size')
        times=[v[x] for x in ('build_ns','rank_ns','unrank_ns')]
        check(all(isinstance(x,int) and x>0 for x in times) and sum(times)==v['wall_ns'],'inconsistent timing record')
    check(seen==expected,'missing timing observation')

def paired(timings):
    ds=defaultdict(dict);out=[];rng=random.Random(P['seed'])
    for v in timings:
        if v['warmup']:continue
        for measure in ['rank_ns','unrank_ns','build_ns']:
            trialmap=ds[v['n'],v['k'],measure,v['family']]
            check(v['trial'] not in trialmap,'duplicate measured trial')
            trialmap[v['trial']]=F(v[measure],1 if measure=='build_ns' else v['words'])
    for n,k,m,f in ds:
        if f!='G':continue
        a=ds[n,k,m,f];b=ds[n,k,m,'U'];check(a.keys()==b.keys(),'pairing')
        diff=[a[i]-b[i] for i in sorted(a)]
        dist=sorted(median(rng.choices(diff,k=len(diff))) for _ in range(P['bootstrap'])) if len(diff)>=9 else []
        out.append(dict(n=n,k=k,measure=m,unit='ns/build' if m=='build_ns' else 'ns/word',pairs=len(diff),
          G=str(median(a.values())),U=str(median(b.values())),G_minus_U=str(median(diff)),
          mad=str(median(abs(v-median(diff)) for v in diff)),lo=str(dist[74]) if dist else 'NA',hi=str(dist[2924]) if dist else 'NA'))
    return out
def collect(root,mode):
    cases,etas,dps=design(mode);rows=[];ties=[];perf=[];store=[];joint=[];controls=[];summary=[];threshold=[];dp=[];allcases=[];bounds=[]
    def item(t):return checked(root/'tasks'/(t+'.json'),t)
    for c in cases:
        n,k=c['n'],c['k'];tag=f'e{n}_{k}'
        a=item(tag);check(all(a[i]==c[i] for i in c),'input drift')
        recheck.energy(a,root);g,u=a['G_fit'],a['U_fit'];allcases.append(a)
        code=item(tag+'_timing');check_trials(a,code,mode)
        for b in code['storage']:
            path=root/'binary'/b['file'];check(sha(path)==b['sha256'] and path.stat().st_size==b['bytes'],'code table')
        perf.extend(code['timings']);store.extend(code['storage'])
        size={v['family']:v['bytes'] for v in code['storage']}
        wg=g['score'][0] if g else None;wu=u['score'][0];delta=a['delta']
        check(a['lower']<=min(wu,wg if wg is not None else wu),'inconsistent free-code bounds')
        rows.append(dict(case=tag,cohort=c['cohort'],n=n,k=k,K=2**k,T=a['T'],m=a['m'],mean_energy=a['mean'],
          W_G=wg,W_U=wu if u['exact'] else None,U_lower=wu if u['exact'] else a['lower'],U_upper=min(wu,wg) if g else wu,U_seen=wu,
          delta=delta,percent_exact=str(F(100*delta,wg)) if delta is not None else None,
          G_bytes=size.get('G'),U_candidate_bytes=size['U'],TV_max=str(max(map(F,a['TV']))) if g else None,
          visited=u['count'],eligible=u['total'],status=a['status']))
        controls.append(dict(case=tag,cohort=c['cohort'],**a['controls']))
        bounds.append(dict(case=tag,method=a['certificate']['method'],excluded=a['certificate']['ruled_out'],U=a['U'],row_lower=a['lower']))
        for name,q in [('G',g),('U',u)]:
            if not q:continue
            ties.append(dict(case=tag,family=name,scope='all' if q['exact'] else 'visited only',
              **{x:q[x] for x in ('s_min','w_at_s_min','w_at_s_max','ties_s','ties_w','intersection','delta_sw')}))
            best=10**10
            for w,s,count in sorted(q['joint']):
                joint.append(dict(case=tag,family=name,W=w,S=s,count=count,frontier=int(s<best),complete=q['exact']))
                best=min(best,s)
    for e in etas:
        z=item('eta_'+'_'.join(map(str,e)));recheck.eta(z)
        check([z['summary'][i] for i in ['n','r','d']]==e,'eta index')
        cohort='history' if e in P['eta'] else 'extension'
        summary.append(dict(cohort=cohort,**z['summary']));threshold.extend(z['cases'])
    for c in dps:
        h=item('dp_'+'_'.join(map(str,c)))
        n,r,d=c
        for rec,path in zip(h['rows'],h['routes'],strict=True):
            check(rec['m']==path['m'],'route key')
            if path['route'] is not None:
                language=[((),0)]
                for layer in path['route']:language=[(u+(a,),q) for u,i in language for a,q in enumerate(layer[i]) if q!=-1]
                C=[w for w,q in language]
                check(len(set(C))==len(C) and recheck.profile(C)==rec['profile'],'DP verification')
            dp.append(rec)
    base=checkbench(root/'legacy',mode!='FULL')
    ext=[a for a in rows if a['cohort']=='extension']
    feasible=[r for r in ext if r['status']!='INFEASIBLE_G']
    dec='TEST_ONLY' if mode!='FULL' else 'EXISTS_ON_GRID' if any(a['delta'] is not None and a['delta']>0 for a in feasible) else 'NONE_ON_FEASIBLE_GRID' if feasible and all(a['delta']==0 for a in feasible) else 'INCONCLUSIVE'
    report=dict(mode=mode,decision=dec,legacy=base,dp_rows=len(dp),threshold_masks=len(threshold),
        disagreements=sum(a['disagreement'] for a in summary),rp_open=sum(a['rp_open'] for a in summary),
        t_unresolved=sum(a['t_pred']!=a['t_bound_witness'] for a in summary),
        delta_sw_positive=sum(a['delta_sw']>0 and a['scope']=='all' for a in ties))
    for name in ['control','replication','extension','stress']:
        sub=[a for a in rows if a['cohort']==name]
        valid=[a for a in sub if a['delta'] is not None]
        report[name]=dict(total=len(sub),paired=len(valid),gap=sum(a['delta']>0 for a in valid),
          tie=sum(a['delta']==0 for a in valid),smaller_storage=sum(a['U_candidate_bytes']<a['G_bytes'] for a in valid),
          changed=sum(F(a['TV_max'])>0 for a in valid))
    return dict(report=report,energy=rows,ties=ties,timings=perf,storage=store,joint=joint,controls=controls,certificates=bounds,
        thresholds=threshold,eta=summary,dp=dp,paired=paired(perf),allcases=allcases)
def write_raw(y,data):
    put(y[2]/'verified.json',data['report'])
    for i,key in ((1,'energy'),(1,'ties'),(1,'joint'),(1,'thresholds'),(1,'eta'),(1,'dp'),(6,'controls'),(2,'certificates'),(14,'timings'),(14,'storage'),(7,'paired')):
        table(y[i]/(key+'.csv'),data[key])
    order=[];positions=[]
    for a in data['allcases']:
        n,k=a['n'],a['k']
        for j,tv in enumerate(a.get('TV',[]),1):
            positions.append(dict(n=n,k=k,position=j,TV_G_vs_U_candidate=tv,cohort=a['cohort']))
        for family in ['G','U']:
            fit=a[family+'_fit']
            if not fit:continue
            words=recheck.inspect_bytes((y[1]/'binary'/f'{n}_{k}_{family}.bin').read_bytes())
            for name,fn in [('natural',lambda x:x),('reverse',lambda x:x[::-1]),('rotate_left',lambda x:x[1:]+x[:1])]:
                v=recheck.profile([fn(w) for w in words])
                if name=='natural':check(v==fit['profile'],'Order control')
                order.append(dict(n=n,k=k,cohort=a['cohort'],family=family,order=name,scope='same fixed witness',W=max(v),S=sum(v),profile=v))
    table(y[11]/'fixed_witness_orders.csv',order)
    deltas=[]
    for row in data['energy']:
        if row['G_bytes'] is None:continue
        b=row['G_bytes'];a=row['U_candidate_bytes']
        deltas.append(dict(case=row['case'],scope=row['status'],G_bytes=b,U_witness_bytes=a,bytes_saved=b-a,percent_of_G=str(F(100*(b-a),b))))
    table(y[14]/'storage_change.csv',deltas)
    table(y[11]/'positions.csv',positions,cols=['n','k','position','TV_G_vs_U_candidate','cohort'])
    for file in ['comparison','coverage','bounds','loss_bounds','constructions','widths','timings','ablation','sensitivity','equal_points','equal_time']:
        src=y[1]/'legacy'/(file+'.csv')
        dst=y[10 if file in ('ablation','equal_points','equal_time') else 11 if file=='sensitivity' else 6]
        shutil.copy2(src,dst/('legacy_'+src.name))
    shutil.copy2(y[1]/'legacy/bootstrap.json',y[7]/'legacy_bootstrap.json')
    lines(y[12]/'disagreements.jsonl',[a for a in data['thresholds'] if a['status']=='DISAGREEMENT' or a['rp_state']=='DISAGREEMENT'])
    disagreements=[x for x in data['thresholds'] if 'DISAGREEMENT' in (x['status'],x['rp_state'])]
    smallest=min(disagreements,key=lambda u:tuple(u[k] for k in ['n','r','d','J_count','mask']),default=None)
    put(y[12]/'replay.json',dict(order=['n','r','d','J_count','mask'],scope='registered grid only',first_disagreement=smallest,
        record='01_RAW_DATA/tasks/eta_n_r_d.json',instructions='See audit/REPLAY.md. A disagreement needs independent adjudication.'))
    lines(y[12]/'objective_separations.jsonl',[a for a in data['ties'] if a['scope']=='all' and a['delta_sw']>0])
    lines(y[13]/'ties_and_partial.jsonl',[a for a in data['energy'] if not a['delta']])
    lines(y[13]/'benchmark_exceptions.jsonl',[a for a in read(y[6]/'legacy_coverage.csv') if a['result']!='WIN'])
    put(y[13]/'README.md','# Denominators\n\nNO_F1 and NO_BCT are coverage differences. Neither is a paired win. Timing non-passes and historical results remain in the baseline and sensitivity tables. A missing objective separation is evidence only on a fully enumerated grid.\n')
    put(y[18]/'README.md','# Reproduction\n\nFull profiles, counts, proofs and source are supplied in 01, 02, 04 and 15. The threshold witness ID is local to its (n,r,d) task. See audit/REPLAY.md in the source snapshot.\n')
