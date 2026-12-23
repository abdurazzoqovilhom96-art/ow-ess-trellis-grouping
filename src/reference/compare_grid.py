"""Independent code validation, fixed count and cumulative time budgets."""
import time,math,statistics,collections
from fractions import Fraction as F
from bench import P,tasks,check,widths
from theory import read
from shells import cached
from experiments import write

def params(quick):
    return [(n,2*n+t) for n in P['smoke_n' if quick else 'full_n'] for t in [0,n//32]]
def grid(quick):
    return [[0,a,tasks._round_ratio_cbd2(a)+b] for a in range(1,3 if quick else 19) for b in range(-2,3)]

def run(out,quick):
    cache=out/'construct';cache.mkdir(exist_ok=True)
    oldrows=[];observed=[];coverage=[];gaprows=[]
    for n,k,l,u in ([[32,64,0,0]] if quick else P['regression_width']):
        print('Width',n,k,flush=True)
        c=cached(cache/f'w{n}_{k}.json',lambda:tasks.compute(['WIDTH',n,k],False))
        if not quick:check([l,u]==[c['lower'],c['best_upper']],'old width audit')
        oldrows.append([n,k,l or None,u or None,c['lower'],c['best_upper'],c['certificate_cut'],c['best_upper']/c['lower']])
    write(out/'widths.csv','n k old_L old_U lower upper cut U_over_L',oldrows)
    ns=P['time_budget_ns'] if not quick else 20000000
    reps=P['time_repeats'] if not quick else 1
    ws=P['smoke_widths'] if quick else P['comparison_widths']
    t3=collections.defaultdict(int)
    for row in read(out,'bounds'):
        key=tuple(int(row[v]) for v in ('n','k','w'))
        t3[key]=max(t3[key],int(row['T3_num']))
    count_grid=grid(quick)
    for idx,(n,k) in enumerate(params(quick)):
        V=tasks.top_check(n,k).V;scale=(5**n-1).bit_length()-k
        print('F1 / BCT',idx+1,'/',len(params(quick)),n,k,flush=True)
        for rep in range(reps+1):
            def measure(z,begin,end,total):
                data=[]
                for i in range(begin,end):
                    h=count_grid[i]
                    start=time.perf_counter_ns()
                    row,mt=tasks.construct(tasks.CBD2,n,h,z,2**k)
                    del mt
                    ns_used=time.perf_counter_ns()-start
                    total+=ns_used
                    check(tasks.verify(tasks.CBD2,n,2**k,row),'code verification')
                    loss=scale*(V-F(row['V']))
                    check(loss>=0,'loss')
                    data.append([n,k,rep,z,i,h,row['size'],row['W'],str(loss),ns_used,total,int(not rep or total<=ns),row['states'],row['counter_bits']])
                    if rep and total>ns:break
                return data
            order=P['z'][::1 if (rep+idx)%2==0 else -1]
            if rep:
                # Keep the two timed arms together. No disk writes inside a pair.
                def timed_pair():
                    return [item for z in order for item in measure(z,0,len(count_grid),0)]
                group=cached(cache/f'c{n}_{k}_{rep}.json',timed_pair)
                print(f'  Timed trial {rep}/{reps}',flush=True)
            else:
                group=[]
                for z in order:
                    total=0
                    for begin in range(0,len(count_grid),10):
                        end=min(begin+10,len(count_grid))
                        chunk=cached(cache/f'c{n}_{k}_0_{z}_{begin}.json',
                                     lambda:measure(z,begin,end,total))
                        check(len(chunk)==end-begin,'fixed chunk size')
                        for i,item in enumerate(chunk,begin):
                            check(item[:6]==[n,k,0,z,i,count_grid[i]],'fixed chunk identity')
                            total+=item[9]
                            check(total==item[10],'fixed cumulative time')
                        group.extend(chunk)
                        label='F1' if z=='none' else 'BCT'
                        print(f'  {label} {end}/{len(count_grid)} saved',flush=True)
            observed.extend(group)
            if rep==0:check(len(group)==2*len(count_grid),'count grid')
            for label in (['timed'] if rep else ['fixed','legacy36']):
                for w in ws:
                    def best(z):
                        return min(((F(x[8]),x[7],x[4]) for x in group if x[3]==z and x[11] and x[6]==2**k and x[7]<=w and (label!='legacy36' or x[5] in tasks.grid(False))),default=None)
                    x,y=best('none'),best('4')
                    delta=x[0]-y[0] if x and y else None
                    outcome=('NEITHER' if not x and not y else 'NO_F1' if not x else 'NO_BCT' if not y else 'WIN' if delta>0 else 'LOSS' if delta<0 else 'TIE')
                    coverage.append([n,k,w,label,rep,outcome,delta]+[a for v in (x,y) for a in (list(v)+[w-v[1]] if v else ['']*4)])
                    if label=='fixed':
                        T=F(t3[n,k,w]*scale,16**n) if (n,k,w) in t3 else None
                        U=min([v[0] for v in (x,y) if v],default=None)
                        if T is not None and U is not None:check(T<=U,'invalid lower bound')
                        status='NO_T3' if T is None else 'NO_CODE' if U is None else 'EXACT' if T==U else 'ZERO_T3' if T==0 else 'BOUNDED'
                        gaprows.append([n,k,w,T,U,status,math.log10(U/T) if T and U else ''])
    write(out/'constructions.csv','n k trial z order h size W loss_exact construct_ns cumulative_ns in_budget states counter_bits',observed)
    write(out/'coverage.csv','n k w comparison trial result delta F1_loss F1_W F1_id F1_slack BCT_loss BCT_W BCT_id BCT_slack',coverage)
    write(out/'loss_bounds.csv','n k w T U status log10_U_T',gaprows)
    stats=[]
    for label,rep in [('fixed',0),('legacy36',0)]+[('timed',i) for i in range(1,reps+1)]:
        selected=[x for x in coverage if x[3:5]==[label,rep]]
        check(len(selected)==len(ws)*len(params(quick)),'coverage')
        c=collections.Counter(x[5] for x in selected)
        delta=[x[6] for x in selected if x[6] is not None]
        md=statistics.median(delta) if delta else None
        ok=md is not None and md>0 and c['WIN']>c['LOSS'] and c['NO_F1']>=c['NO_BCT']
        stats.append([label,rep]+[c[k] for k in 'WIN LOSS TIE NO_F1 NO_BCT NEITHER'.split()]+[md,ok])
    write(out/'comparison.csv','comparison trial wins losses ties bct_only f1_only neither median_delta conditions',stats)
    votes=sum(x[-1] for x in stats[2:])
    return dict(pairs=len(gaprows),wins=stats[0][2],losses=stats[0][3],timed_votes=votes,decision='TEST_ONLY' if quick else 'SUPPORTED_ON_GRID' if stats[0][-1] and votes>=5 else 'OPEN' if stats[0][-2] is None or all(row[-2] is None for row in stats[2:]) else 'NOT_ESTABLISHED')

