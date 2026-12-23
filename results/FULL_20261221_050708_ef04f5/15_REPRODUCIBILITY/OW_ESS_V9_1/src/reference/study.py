"""Reconstruct and check every reported optimum. Keep discovery and validation separate."""
import csv, json, hashlib, random, struct, time
from itertools import combinations
from math import comb
from pathlib import Path
from bench import P,check,save
from experiments import write
from direct import layer,get_profile,all_l
from solver import reach,accepted,Limit
from independent import middle
import second

def base_shell(n,r,d):
    return ([x for i in range(d) for x in layer(n,r,i)],
            sorted(layer(n,r,d),key=lambda x:tuple(a or r+1 for a in x)))

def predictions(n,r,d,m):
    if n<2*(d-1):return None,None,None
    tau=min(r**(d-1),r*(n-d+1))
    t0=(n-1)//(d-1)
    return tau,(d+1 if 0<m<tau else d if m==tau else None),([d+int(t>=t0) for t in range(1,n)] if 0<m<r else None)

def dp_study(out,quick,truth):
    rows=[];cost=[];cross=0;gap=0;limits=[]
    alt,counts=middle()
    write(out/'boolean.csv','n r d m Wstar feasible_at_most_3',[(4,2,3,m,x,counts[m]) for m,x in enumerate(alt)])
    with (out/'routes.jsonl').open('w',encoding='utf8') as stream:
        for n,r,d in P['smoke_dp' if quick else 'full_dp']:
            base,shell=base_shell(n,r,d)
            chosen={}
            previous=set()
            done=True
            for w in range(1,d+1):
                print('DP',n,r,d,'w',w,flush=True)
                try:paths,states,vis,elapsed=reach(n,r,d,w,P['step_limit'])
                except Limit as e:
                    limits.append(str(e));done=False;break
                check(previous<=paths.keys(),'nonmonotone feasibility by w')
                previous=set(paths)
                for m,route in paths.items():
                    if m not in chosen:chosen[m]=(w,route)
                cost.append([n,r,d,w,len(paths),max(states),vis,elapsed,str(states)])
            if d==2:bits,_=second.table(n,r)
            for m in range(len(shell)+1):
                if not done and m not in chosen:continue
                W,route=chosen.get(m,(d+1,None))
                code=accepted(route,r,d) if route else base+shell[:m]
                prof=get_profile(code,n)
                check(len(set(code))==len(base)+m and max(prof)==W,('route',n,r,d,m,W,prof))
                tau,A,_=predictions(n,r,d,m)
                checks=[]
                if A is not None and W!=A:checks.append(('A_REFUTED_'+str(A),W))
                if (n,r,d,m) in truth:checks.append(('direct',truth[n,r,d,m]))
                if d==2:checks.append(('V4',second.optimum(n,r,m,bits)))
                if (n,r,d)==(4,2,3):checks.append(('boolean',alt[m]))
                check(all(actual==W for name,actual in checks),('mismatch',n,r,d,m,W,checks))
                cross+=int(any(x[0]!='A' for x in checks))
                lex=max(get_profile(base+shell[:m],n))
                check(W<=lex<=d+1,'lex')
                gap+=int(lex>W)
                rows.append([n,r,d,m,len(code),tau,W,lex,lex-W,'/'.join(map(str,prof)),','.join(x[0] for x in checks) or 'witness_only'])
                stream.write(json.dumps(dict(n=n,r=r,d=d,m=m,width=W,route=route,lex=route is None),separators=(',',':'))+'\n')
    write(out/'exact_dp.csv','n r d m K tau Wstar lex saved profile comparisons',rows)
    write(out/'dp_cost.csv','n r d w feasible_m peak_tables transitions seconds_by_width states_by_layer',cost)
    return dict(dp_cases=len(rows),crosschecked=cross,lex_improved=gap,limits=limits,boolean_cases=len(alt))

def codec(C,n,r):
    # Bottom-up minimized ordered acyclic automaton, one common terminal.
    layer_map={x:0 for x in C}
    rev=[];sizes=[1]
    for j in reversed(range(n)):
        keys=sorted(set(p[:-1] for p in layer_map))
        rows=[];idx={};nxt={};tot=[]
        for prefix in keys:
            row=tuple((layer_map.get(prefix+(a,),-1)) for a in range(r+1))
            if row not in idx:
                idx[row]=len(rows);rows.append(row)
                tot.append(sum(sizes[k] for k in row if k>=0))
            nxt[prefix]=idx[row]
        rev.append((rows,sizes))
        layer_map=nxt;sizes=tot
    check(sizes==[len(C)],'codec count')
    tables=rev[::-1]
    def rank(x):
        state=i=0
        for a,(rows,counts) in zip(x,tables):
            row=rows[state]
            i+=sum(counts[k] for k in row[:a] if k>=0)
            state=row[a]
            check(state>=0,'rank')
        return i
    def unrank(i):
        state=0;x=[]
        for rows,counts in tables:
            for a,k in enumerate(rows[state]):
                if k<0:continue
                if i<counts[k]:
                    state=k;x.append(a);break
                i-=counts[k]
            else:raise ValueError('unrank')
        return tuple(x)
    return tables,rank,unrank

