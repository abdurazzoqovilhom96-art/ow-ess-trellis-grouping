"""Paired secondary outcomes. All decision thresholds use rational arithmetic."""
import random,statistics as st,hashlib
from fractions import Fraction as F
from collections import defaultdict,Counter
from bench import P,load,save,check,jobs,batches,widths
from experiments import write
from safe_bench import valid
from time import perf_counter
import safe_bench
def evaluate(out,mode,emit=True):
    clocked={};meas=[];M=P['methods'];L=len(M);W=widths(mode);plan=list(jobs(mode))
    values={};times=defaultdict(list);ident={};npoints={}
    for i in range(0,len(plan),L):
        paths=[out/'raw'/f'{j:04}.json' for j in range(i,i+L)]
        check(valid(paths,out/'checkpoints'/f'{i//L:04}.json',plan[i:i+L]),'raw timing block missing')
        for path in paths:
            data=load(path);_,n,k,j,method,rep=data['job'];x=data['record']
            g=(n,k,j);h=(g,method);arr=x['values']
            check(len(arr)==len(W) and min(arr)>=0 and x['ns']>0,'raw timing dimensions')
            check(ident.setdefault(g,x['digest'])==x['digest'],'different input')
            check(values.setdefault(h,arr)==arr,'unstable values')
            check(npoints.setdefault(h,x['points'])==x['points'],'points')
            if method in ('REL120','FIX120') and rep>0:
                seq=x['stamps']
                check(len(seq)==x['points']+1 and seq[0][1]==0 and 0<seq[0][0]<=seq[-1][0]<=x['ns'],'clock trace')
                check(all(a[0]<=b[0] for a,b in zip(seq,seq[1:])) and sorted(z[1:] for z in seq)==x['trail'],'time sequence')
                clocked[g,rep,method]=seq
            if rep==1 and x['trail']:
                trace=x['trail']
                check(trace[0][0]==0 and len(trace)==x['points']+1 and all(a<b and u>=v for (a,u),(b,v) in zip(trace,trace[1:])),'grid')
                check(arr==[sum((b-a)*max(v-w,0) for (a,u),(b,v) in zip(trace,trace[1:])) for w in W],'integral')
            meas.append([n,k,j,method,rep,x['ns'],x['wall_ns'],x['rss'],x['points'],x['rows'],data['utc']])
            if rep>0:times[h].append(x['ns'])
    G=batches(mode);R=defaultdict(list);S={};qtable=[];srows=[];ablation=[]
    for g in G:
        for method in M:
            check(len(times[g,method])==P[mode+'_repeats'],'trial count')
            S[g,method]=F(st.median(times[g,'T3']),st.median(times[g,method]))
            srows.append([*g,method,npoints[g,method],st.median(times[g,method]),S[g,method],int(S[g,method]>=2)])
        for i,w in enumerate(W):
            v={m:values[g,m][i] for m in M}
            check(0<=v['INT60']<=v['DEEP90']<=v['REL120']<=v['T3'] and
                  v['DEEP90']<=v['FIX120']<=v['T3'] and max(v.values())==v['T3'],'bound order')
            qtable.append([*g,w]+[v[m] for m in M])
            if v['T3']:
                for m in M:R[g,m].append(F(v[m],v['T3']))
            a,b='REL120','FIX120'
            equal=npoints[g,a]==npoints[g,b]
            ablation.append([*g,w,npoints[g,a],npoints[g,b],v[a]-v[b],v[a]-v[b] if equal else 'NA',
                             v[a] if S[g,a]>=2 else 'NA',v[b] if S[g,b]>=2 else 'NA'])
    # Reconstruct information known before the same deadline in paired runs.
    # The last unfinished point is never counted. The integration itself is offline.
    point_rows=[];time_rows=[]
    for g in G:
        for rep in range(1,P[mode+'_repeats']+1):
            a,b=(clocked[g,rep,m] for m in ('REL120','FIX120'))
            check([x[1:] for x in a[:91]]==[x[1:] for x in b[:91]],'shared 90-point prefix')
            cap=min(a[-1][0],b[-1][0]);k=min(len(a),len(b))
            def compare_prefix(u,v,target,dst):
                def integrate(z,w):
                    if len(z)<91:return None
                    p=sorted(t[1:] for t in z)
                    return sum((j-i)*max(t-w,0) for (i,s),(j,t) in zip(p,p[1:]))
                for w in W:
                    x,y=integrate(u,w),integrate(v,w)
                    dst.append([*g,rep,w,target,len(u)-1,len(v)-1,x if x!=None else 'NA',y if y!=None else 'NA',
                                x-y if x!=None and y!=None else 'NA'])
            compare_prefix(a[:k],b[:k],k-1,point_rows)
            compare_prefix([x for x in a if x[0]<=cap],[x for x in b if x[0]<=cap],cap,time_rows)
    def calc(gs,m):
        q=[t for g in gs for t in R[g,m]]
        return (st.median(q) if q else None,st.median(S[g,m] for g in gs),len(q))
    def status(q,s):
        if mode=='smoke':return 'TEST_ONLY'
        if q is None:return 'INCONCLUSIVE'
        return 'PASS' if q>=F(P['quality_min']) and s>=P['speed_min'] else 'FAIL'
    agg=[];summary={};lengths=P[mode+'_n']
    for m in M[1:]:
        for name,gs in [('all',G)]+[('n='+str(n),[g for g in G if g[0]==n]) for n in lengths]+[('except='+str(n),[g for g in G if g[0]!=n]) for n in lengths if len(lengths)>1]:
            q,s,d=calc(gs,m)
            agg.append([m,name,len(gs),d,str(q) if q!=None else 'NA',s,status(q,s) if name=='all' and m=='REL120' else 'DESCRIPTIVE'])
            if name=='all':summary[m]=dict(Q=str(q) if q!=None else 'NA',S=str(s),positive_T3=d)
    if emit:
        write(out/'timings.csv','n k j method trial ns wall_ns peak_bytes positive_points active_rows utc',meas)
        write(out/'bounds.csv','n k j w '+' '.join(m+'_num' for m in M),qtable)
        write(out/'paired_speed.csv','n k j method positive_points median_ns ratio within_T3_half_time',srows)
        for name,label,rows in [('equal_time','budget_ns',time_rows),('equal_points','budget_points',point_rows)]:
            write(out/(name+'.csv'),'n k j trial w '+label+' REL_points FIX_points REL_num FIX_num delta_num',rows)
        write(out/'ablation.csv','n k j w REL_points FIX_points max_budget_delta equal_points_delta REL_under_half_T3 FIX_under_half_T3',ablation)
        write(out/'sensitivity.csv','method scope groups positive_T3 Q S status',agg)
        save(out/'bootstrap.json',bootstrap(lengths,G,R,S,mode))
    return dict(summary=summary,decision=status(*calc(G,'REL120')[:2]),jobs=len(plan),rows=len(qtable),previous='reported_negative_from_v6_1')
def bootstrap(lengths,G,R,S,mode):
    if mode=='smoke':return dict(status='TEST_ONLY')
    # Weighted medians on a fixed ordering. Equal sampled lengths move together.
    m='REL120';rnd=random.Random(P['seed'])
    def weighted(arr,C):
        n=sum(C[i] for _,i in arr)
        if not n:return None
        a,b=(n-1)//2,n//2;cnt=0;x=None
        for v,i in arr:
            cnt+=C[i]
            if x is None and cnt>a:x=v
            if cnt>b:return (x+v)/2
    q=sorted((v,g[0]) for g in G for v in R[g,m]);s=sorted((S[g,m],g[0]) for g in G)
    samples=[[],[]]
    for _ in range(P['bootstrap']):
        C=Counter(rnd.choices(lengths,k=len(lengths)))
        for out,arr in zip(samples,[q,s]):
            x=weighted(arr,C)
            if x is not None:out.append(float(x))
    def interval(a):
        a.sort()
        if not a:return []
        return [a[(len(a)*p+999)//1000-1] for p in (25,975)]
    return dict(seed=P['seed'],replicates=P['bootstrap'],method='length block resampling, nearest ranks 0.025/0.975, descriptive only',
                valid_Q=len(samples[0]),Q=interval(samples[0]),S=interval(samples[1]))
def run(out,quick):
    mode='smoke' if quick else 'full'
    safe_bench.run(mode,out)
    return evaluate(out,mode)

