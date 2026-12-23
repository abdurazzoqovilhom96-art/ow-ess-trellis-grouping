"""Read-only historical audit. Accept only the two identified archives."""
from pathlib import Path
import sys,io,zipfile,csv,json,tempfile
sys.path.insert(0,str(Path(__file__).resolve().parents[1]/'src'))
sys.path.insert(0,str(Path(__file__).resolve().parent))
from base import *
import recheck
from collections import Counter
from fractions import Fraction as F
def review(v6,v7):
    inputs=read(ROOT/'HANDOFF/INPUTS.csv')
    for path,row in zip((v6,v7),inputs[2:0:-1]):
        check(sha(path)==row['sha256'],'historical input digest')
    result={}
    with zipfile.ZipFile(v6) as old,zipfile.ZipFile(v7) as cur:
        for z in (old,cur):
            m=json.loads(z.read('FULL/SHA256.json'))
            check(len(m)+1==len(z.namelist()) and all(dig(z.read('FULL/'+f))==h for f,h in m.items()),'historical manifest')
        def rows(name,z=cur):
            return list(csv.DictReader(io.StringIO(z.read('FULL/'+name+'.csv').decode('utf-8-sig'))))
        def dp(z):
            v=rows('exact_dp',z)
            d={tuple(u[h] for h in ('n','r','d','m')):u['Wstar'] for u in v}
            check(len(d)==len(v),'duplicate keys');return d
        a,b=dp(old),dp(cur)
        result['same_dp']=sum(a[k]==b[k] for k in a.keys()&b.keys())
        hh=rows('energy_histogram');cc=rows('energy_codec')
        result['grid']=[];count=Counter()
        for r in rows('energy_cases'):
            if r['set']!='prospective':continue
            def group(t):return [u for u in t if (u['n'],u['k'])==(r['n'],r['k'])]
            size={u['family']:int(u['bytes']) for u in group(cc)}
            selected=group(hh);vals=[]
            for f in 'GU':
                t=[u for u in selected if u['family']==f]
                vals.append(min(int(u['width']) for u in t if int(u['count'])>0))
                check(sum(int(u['count']) for u in t)==int(r[f+'_total']),'family count')
            delta=vals[0]-vals[1];check(delta==int(r['delta']),'gap mismatch')
            count['positive' if delta>0 else 'other']+=1
            count['reduced_bytes']+=size['G']>size['U']
            count['changed']+=any(F(z['total_variation'])!=0 for z in group(rows('distributions')))
            result['grid'].append([r['n'],r['k'],*vals])
        result['counts']=dict(count)
        tt=rows('threshold_cases')
        result['threshold']=dict(Counter(x['status']+('_trivial' if x['eta_pred']=='1' else '_nontrivial') for x in tt))
        result['finite_t']=sum(x['t_star_pred'].isdigit() for x in rows('threshold_summary'))
        with tempfile.TemporaryDirectory() as w:
            for filename in ('bounds.csv','timings.csv','coverage.csv','constructions.csv'):
                put(Path(w)/filename,cur.read('FULL/'+filename))
            result['rel']=recheck.rel(Path(w));result['bct']=recheck.bct(Path(w))
    return result
if __name__=='__main__':print(json.dumps(review(*sys.argv[1:]),indent=1))
