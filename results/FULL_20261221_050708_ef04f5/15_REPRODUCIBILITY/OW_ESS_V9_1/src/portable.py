"""Export a sealed continuation at an idle checkpoint, excluding environments."""
from base import *
import tempfile
def export(p=None):
    from run import sourcecopy,W,X,active,validate_core
    X.mkdir(exist_ok=True)
    with lock(W/'.active.lock'),tempfile.TemporaryDirectory(dir=W) as stage:
        co=Path(stage)/'OW_ESS_V9_1';sourcecopy(co)
        num=max([0,get(ROOT/'HANDOFF/CURRENT.json')['sequence'] if (ROOT/'HANDOFF/CURRENT.json').exists() else 0]+[int(x.stem.split('_')[-1]) for x in X.glob('OW_ESS_V9_1_HANDOFF_*.zip')])+1
        path=X/f'OW_ESS_V9_1_HANDOFF_{num:06d}.zip'
        if p:
            m=active(p)
            if (p/'core.json').exists():validate_core(p)
            for file in files(p):
                if file.suffix not in ('.bin','.json','.jsonl','.csv','.sha256','.log','.tmp'):continue
                if file.suffix=='.tmp':continue
                dst=co/'work'/p.name/file.relative_to(p);dst.parent.mkdir(parents=True,exist_ok=True);shutil.copy2(file,dst)
        name=p.name if p else 'NO_RUN'
        cmd='python -B run.py resume '+name if p else 'python -B run.py preflight'
        state=dict(schema=1,version=P['version'],sequence=num,utc=utc(),run=name,source=release(),
            protocol=sha(ROOT/'protocol/protocol.json'),next=cmd,
            tasks=sorted(q.stem for q in (p/'tasks').glob('*.json')) if p else [],
            phase=get(p/'state.json') if p and (p/'state.json').exists() else 'READY_FOR_RESEARCHER')
        put(co/'HANDOFF/CURRENT.json',state)
        put(co/'HANDOFF/NEXT.md','# Portable continuation\n\nFirst run python -B run.py handoff-check. Then run '+cmd+
            ' only with the researcher’s authorization. See CURRENT.json and work/'+name+'/events.jsonl. A completed run can be rendered from its sealed core without repeating measurements. External historical files and Python wheels are not included.\n')
        put(co/'TRANSFER.json',manifest(co))
        archive(co,path)
        verify([str(path)])
        print('Portable snapshot:',path)
    return path
def verify(rest):
    if rest:
        z=Path(rest[0]);check(sha(z)==z.with_suffix('.sha256').read_text().split()[0],'handoff checksum')
        with zipfile.ZipFile(z) as f:
            key='OW_ESS_V9_1/TRANSFER.json';m=json.loads(f.read(key));names=f.namelist()
            check(len(names)==len(set(names)) and set(names)=={key}|{'OW_ESS_V9_1/'+x for x in m},'handoff file set')
            for x,h in m.items():check(dig(f.read('OW_ESS_V9_1/'+x))==h,'bad handoff member '+x)
    elif (ROOT/'exports').is_dir() and list((ROOT/'exports').glob('OW_ESS_V9_1_HANDOFF_*.zip')):
        return verify([str(sorted((ROOT/'exports').glob('OW_ESS_V9_1_HANDOFF_*.zip'))[-1])])
    elif (ROOT/'TRANSFER.json').exists():
        for x,h in get(ROOT/'TRANSFER.json').items():
            check((ROOT/x).exists() and sha(ROOT/x)==h,'Snapshot changed since transfer: '+x)
        cur=get(ROOT/'HANDOFF/CURRENT.json')
        check(cur['source']==release() and cur['protocol']==sha(ROOT/'protocol/protocol.json'),'Source or protocol mismatch')
        if cur['run']!='NO_RUN':
            from run import active,validate_core
            p=ROOT/'work'/cur['run'];active(p)
            check(cur['tasks']==sorted(f.stem for f in (p/'tasks').glob('*.json')),'Task list mismatch')
            if (p/'core.json').exists():validate_core(p)
        print('Next:',cur['next'])
    else:
        archives=sorted((ROOT/'exports').glob('OW_ESS_V9_1_HANDOFF_*.zip'))
        if archives:return verify([str(archives[-1])])
        print('Clean source only. No transferred run present.');release();return
    print('Verified handoff. See HANDOFF/NEXT.md or START_HERE.md.')
def compare_runs(left,right):
    from run import verify_result,paths
    from fractions import Fraction as F
    x,y=paths(left),paths(right)
    for folder in [left,right]:verify_result(folder)
    a,b=(get(r[1]/'run.json') for r in (x,y))
    check(a['protocol']==b['protocol'] and a['source']==b['source'] and a['mode']==b['mode'],'different cohorts or sources')
    comp={s:sha(x[1]/s)==sha(y[1]/s) for s in ('energy.csv','joint.csv','ties.csv','dp.csv','thresholds.csv')}
    for file in sorted((x[1]/'v9').glob('*.csv')):
        if file.stem not in ('product_trials','product_times'):
            comp['v9/'+file.name]=sha(file)==sha(y[1]/'v9'/file.name)
    vals=[]
    for i in [x,y]:
        vals.append({(v['n'],v['k'],v['measure']):v for v in read(i[7]/'paired.csv')})
    check(set(vals[0])==set(vals[1]),'comparison missing pair')
    rows=[dict(n=t[0],k=t[1],measure=t[2],family=f,first=vals[0][t][f],second=vals[1][t][f],
        ratio=str(F(vals[0][t][f])/F(vals[1][t][f])) if F(vals[1][t][f]) else 'NA') for t in vals[0] for f in ('G','U')]
    path=ROOT/'exports'/('comparison_'+token())
    put(path/'comparison.json',dict(hosts=[a['host'],b['host']],deterministic=comp,independent_hardware='REQUIRES_OPERATOR_CONFIRMATION'))
    table(path/'paired.csv',rows);print(path)
