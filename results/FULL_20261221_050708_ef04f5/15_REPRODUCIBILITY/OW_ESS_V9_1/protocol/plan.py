"""Recreate the protocol from input geometry only. Use in a new build directory."""
from collections import Counter
import math, json, hashlib, csv
from pathlib import Path
R=Path(__file__).resolve().parent
def gen():
    for n in range(3,31):
        f=[Counter({0:1})]
        for i in range(n):
            t=Counter()
            for a,b in f[-1].items():
                for c in (0,1,3,6):t[a+c]+=b
            f.append(t)
        assert sum(f[-1].values())==4**n
        for k in range(1,2*n):
            b=0
            for t,c in sorted(f[n].items()):
                if b+c>=2**k:break
                b+=c
            m=2**k-b
            g=[u[t-h] for u in f[:-1] for h in (1,3,6) if u[t-h]]
            assert sum(g)==c
            cls='outside resource envelope'
            num=math.comb(c,m) if b<15000 and min(m,c-m)<=30 else None
            if t<2 or m==c:cls='degenerate shell'
            elif (n,k)==(4,6):cls='control'
            elif num and n<=14 and len(g)<=20 and num<=10**7:cls='replication'
            elif num and num<=30000000:cls='extension'
            elif num and num<=10**9:cls='stress'
            row=dict(n=n,k=k,T=t,B=b,D=c,m=m,groups=len(g),U=num,cohort=cls)
            if cls in ('replication','extension','control','stress'):
                dp=Counter({0:1})
                for v in g:dp.update({i+v:s for i,s in dp.items() if i+v<=m})
                row['G']=dp[m]
            else:row['G']=None
            yield row
if __name__=='__main__':
    rows=list(gen());valid=[r for r in rows if r['G'] is not None]
    with (R/'screen.csv').open('w',newline='',encoding='utf8') as f:
        z=csv.DictWriter(f,fieldnames=list(rows[0]));z.writeheader();z.writerows(rows)
    ref=json.loads((R.parent/'src/reference/protocol.json').read_text())
    cfg=dict(version='9.1',seed=12027,cases=valid,smoke=[[3,3],[4,3],[4,6],[7,4]],chunk=180000,
        stress_limit=50000,verify_nodes=180000,legacy_steps=4000000,replicates=9,warmups=2,
        bootstrap=3000,eta=[[n,r,p+1] for p in range(1,5) for r in (2,3,4) for n in range(2*p,min(4*p+1,13)+1)],
        eta_extra=[[6,5,3],[10,2,3],[11,2,3],[10,5,4]],brute_limit=18000,
        historical_dp=ref['regression_dp']+ref['new_dp'],order='natural fixed',objective='W,S,arcs,selected word indices',
        exposure='All 33 energy cases are prior exposures. Their cohort names belong to the V8 replay. Only n=15..17 extend the supplied deletion run.',
        decision='Secondary V8 replication only. Any exact extension G>U establishes existence. All eligible complete without a gap means none on this grid. Otherwise inconclusive.',
        limits='Single CPU worker. Stress: first 50000 combinations. No replacement. Each external timing call at most 3600 s.',
        statistics='Fixed grid, exact rational counts, descriptive paired medians. Paired bootstrap by trial, conditional on this host. No hypothesis tests on timings.',
        historical_input_hash=hashlib.sha256((R.parent/'src/reference/protocol.json').read_bytes()).hexdigest())
    cfg.update(graph=dict(full=[17,7,8,6],smoke=[6,5,5,4],axes=['extension max','cube max','local max','order max'],
             products=[3,4,5,6],paired=12,warmups=2,conditioned=[[4,6],[5,7]]),
             primary='Zero mismatches for the finite ordered graph checks A-D. A mismatch challenges its named claim. SMOKE never decides.',
             secondary='Condition on pooled amplitude counts at T=7. Use all strata. Report position differences. Product examples and timings are descriptive only.')
    masks=cfg['eta']+cfg['eta_extra']
    assert len(set(map(tuple,masks)))==len(masks)==76
    (R/'protocol.json').write_text(json.dumps(cfg,indent=2)+'\n',encoding='utf8')
    (R/'PROTOCOL.md').write_text('# OW-ESS 9.1 experiment protocol\n\n'+
       '\n\n'.join('**'+k+'**  \n'+str(v) for k,v in cfg.items() if not isinstance(v,list))+
       '\n\nSee protocol.json for exact lists and screen.csv for all candidates. Theoretical checks and controls are separate. Read DESIGN.md before running.\n',encoding='utf8')
