"""OW-ESS V9.1. All paths are relative to this project."""
from pathlib import Path
import sys,os
if not (3,11)<=sys.version_info[:2]<=(3,13) or sys.flags.optimize:
    raise SystemExit('Use Python 3.11 to 3.13 (64-bit) without -O.')
sys.dont_write_bytecode=True
ROOT=Path(__file__).resolve().parent
for d in ['.','src','audit','src/reference']:sys.path.insert(0,str(ROOT/d))
from base import *
import secrets,subprocess,traceback,datetime,shutil,tempfile
import energy8,threshold8,collect8,safe_bench,compare_grid,evaluation
from collect8 import paths
W=ROOT/'work';D=ROOT/'results';X=ROOT/'exports'
def probe():
    integrity=release()
    m=host();check(sys.maxsize>2**32,'64-bit Python is required')
    print('Version',m['python'],'| CPU',m['cpu'],'| free disk',m['disk_free']//(1024**2),'MiB')
    check(m['disk_free']>=1024**3,'Free at least 1 GiB before running')
    if m['available'] is not None:check(m['available']>400*1024**2,'Low available memory. Close unused applications and resume.')
    check(sha(ROOT/'src/reference/protocol.json')==P['historical_input_hash'],'reference protocol')
    from bench import tasks,P as rp
    from model import layout,ENVELOPE_LIMIT
    for n in rp['full_n']:
        for k in (2*n,2*n+n//32):
            for h in compare_grid.grid(False):
                for z in ['none','4']:
                    check(layout(tasks.CBD2,n,h,z,1<<k)[-1]<=ENVELOPE_LIMIT,'preallocation guard')
    for case in P['cases']:
        check(case['B']+case['D']<10000 and case['m']+case['B']==2**case['k'],'energy allocation')
    W.mkdir(exist_ok=True)
    with tempfile.TemporaryDirectory(dir=W) as name:put(Path(name)/'probe','OK')
    if (ROOT/'wheels').exists():
        check(manifest(ROOT/'wheels')==get(ROOT/'wheel_manifest.json'),'Offline wheel integrity error. Extract the clean starter again.')
    params=(ROOT/'requirements.lock').read_text().splitlines()
    check(len(params)==len(set(x.split('==')[0] for x in params)) and all('==' in x for x in params),'Check pinned dependencies')
    folder=ROOT/'.venv'
    if (folder/'OW8.lock').is_file() and (folder/'OW8.lock').read_text()==sha(ROOT/'requirements.lock'):
        print('The local environment has the expected lock. Installed versions are checked before rendering.')
    else:print('First launch will prepare the local environment for',len(params),'pinned packages.')
    print('Source and capacity checks passed. SHA-256',integrity)
    return m
def dependency_run(args):
    # Isolated rendering environment. Numeric code has no pip dependencies.
    if args[0] not in ('start','smoke','resume','render','rebuild'):return
    if os.environ.get('OW8_RENDER_ENV')=='1':
        check(Path(sys.prefix).resolve()==(ROOT/'.venv').resolve(),'Unexpected environment flag. Use the BAT launcher.')
        return
    folder=ROOT/'.venv';exe=folder/('Scripts/python.exe' if os.name=='nt' else 'bin/python')
    lockfile=ROOT/'requirements.lock'
    stamp=folder/'OW8.lock'
    test=['-I','-c',"import sys,numpy,matplotlib,openpyxl,PIL,importlib.metadata as md; pin=[x.split('==') for x in open(sys.argv[1]) if x.strip()];sys.exit(int(any(md.version(a)!=b.strip() for a,b in pin)))",str(lockfile)]
    def ready():
        try:return exe.exists() and stamp.exists() and stamp.read_text()==sha(lockfile) and subprocess.run([str(exe),*test],timeout=60).returncode==0
        except (OSError,subprocess.SubprocessError):return False
    if not ready():
        try:
            if not exe.exists():subprocess.run([sys.executable,'-m','venv',str(folder)],check=True,timeout=120)
            cmd=[str(exe),'-m','pip','--isolated','install','--no-input','--only-binary=:all:','--disable-pip-version-check','--retries','2','-r',str(lockfile)]
            if (ROOT/'wheels').exists() and sys.version_info[:2]==(3,13) and sys.platform=='win32' and platform.machine().upper() in ('AMD64','X86_64'):
                print('Using verified local wheels for Windows CPython 3.13 x64.',flush=True)
                cmd.extend(['--no-index','--find-links',str(ROOT/'wheels')])
            subprocess.run(cmd,check=True,timeout=570)
            subprocess.run([str(exe),*test],check=True,timeout=90)
            subprocess.run([str(exe),'-m','pip','check'],check=True,timeout=60)
            put(stamp,sha(lockfile))
        except (OSError,subprocess.SubprocessError) as e:
            print('Publication setup unavailable:',e)
            raise RuntimeError('Publication environment failed. Check Python and local wheels before continuing.') from e
    env=dict(os.environ,OW8_RENDER_ENV='1')
    raise SystemExit(subprocess.call([str(exe),'-I','-u','-B','-X','utf8',str(ROOT/'run.py'),*args],env=env))
def create(mode):
    p=W/(mode+'_'+token());p.mkdir(parents=True)
    m=dict(id=p.name,mode=mode,host=host(),created=utc(),source=release(),protocol=sha(ROOT/'protocol/protocol.json'),seed=P['seed'])
    put(p/'run.json',m);put(p/'run.sha256',sha(p/'run.json'));event(p,'new',run=p.name)
    return p
def active(p):
    m=get(p/'run.json')
    check(sha(p/'run.json')==(p/'run.sha256').read_text(),'run manifest changed')
    check(m['id']==p.name and m['source']==release() and m['protocol']==sha(ROOT/'protocol/protocol.json'),'Incompatible source, protocol or run ID. Restore matching source.')
    if (p/'events.jsonl').is_file():
        ev=(p/'events.jsonl').read_bytes().splitlines()
        for i,row in enumerate(ev):
            try: v=json.loads(row)
            except ValueError:
                if i==len(ev)-1: continue
                raise
            if v.get('event')=='commit':
                task=p/'tasks'/(v['task']+'.json')
                check(task.exists() and sha(task)==v['sha256'],'Committed task has changed: '+v['task'])
    for f in sorted((p/'tasks').glob('*.json')):checked(f,f.stem)
    return m
def mark(p,stage,**kwargs):
    state=dict(id=p.name,phase=stage,utc=utc(),**kwargs)
    put(p/'state.json',state);event(p,'stage',**state)
    put(p/'continuation.json',dict(state=state,verified_task_ids=sorted(x.stem for x in (p/'tasks').glob('*.json')),next_command='python -B run.py resume '+p.name if stage!='SEALED' else 'python -B run.py verify '+p.name))
    print('\n',stage,kwargs,flush=True)
def run_core(p):
    a=active(p);mode=a['mode'];quick=mode=='SMOKE'
    cases,etas,dp=collect8.design(mode)
    print('Run',a['id'],'|',mode,'| UTC start',utc(),flush=True)
    import science9,graph9
    mark(p,'ORDERED_GRAPHS')
    graph9.run(p,quick)
    mark(p,'PRODUCT_WITNESSES')
    science9.run(p,quick)
    mark(p,'ENERGY')
    for i,c in enumerate(cases,1):
        key=f"e{c['n']}_{c['k']}"
        print('Case',i,'/',len(cases),key,c['cohort'],flush=True)
        r=cached(p,key,lambda:energy8.solve(p,c))
        cached(p,key+'_timing',lambda:energy8.bench_code(r,p,quick))
    mark(p,'THRESHOLDS')
    for i,e in enumerate(etas,1):
        if i%5==1:print('Threshold family',i,'/',len(etas),flush=True)
        cached(p,'eta_'+'_'.join(map(str,e)),lambda:threshold8.case(*e))
    mark(p,'DP_REPLAY')
    for e in dp:cached(p,'dp_'+'_'.join(map(str,e)),lambda:threshold8.dp_case(*e))
    mark(p,'REFERENCE_TIMING')
    old=p/'legacy'
    safe_bench.run(mode.lower(),old)
    q=evaluation.evaluate(old,mode.lower())
    mark(p,'MATCHED_COMPARISONS')
    b=compare_grid.run(old,quick)
    put(p/'legacy_summary.json',dict(evaluation=q,matched=b))
    mark(p,'CORE_COMPLETE')
    put(p/'core.json',manifest_subset(p))
def manifest_subset(p):
    return {k:v for k,v in manifest(p).items() if k.split('/')[0] in ('tasks','binary','legacy','run.json','run.sha256','legacy_summary.json')}
def validate_core(p):
    check(get(p/'core.json')==manifest_subset(p),'Core seal mismatch. Recover a verified snapshot.')
def sourcecopy(dst):
    for f in list(get(ROOT/'SOURCE.json'))+['SOURCE.json']:
        a=dst/f;a.parent.mkdir(exist_ok=True,parents=True);shutil.copy2(ROOT/f,a)
def publish(p,rerender=False):
    m=active(p);validate_core(p)
    name=p.name+('_revision_'+token() if rerender else '')
    final=D/name
    check(not final.exists(),'A sealed result already exists. Use Verify or Rebuild.')
    mark(p,'VALIDATION')
    a=collect8.collect(p,m['mode'])
    print('V8 replay checks passed. Preparing appendix and V9 checks.',flush=True)
    D.mkdir(exist_ok=True)
    with tempfile.TemporaryDirectory(dir=D,prefix='.build_') as temp:
        stage=Path(temp)/name;y=paths(stage)
        for d in y.values():d.mkdir(exist_ok=True,parents=True)
        for key in ['tasks','binary','legacy']:
            shutil.copytree(p/key,y[1]/key,ignore=shutil.ignore_patterns('*.pending','*.pyc','__pycache__'))
        for key in ['run.json','run.sha256','core.json','events.jsonl','legacy_summary.json']:shutil.copy2(p/key,y[1]/key)
        collect8.write_raw(y,a);sourcecopy(y[15]/'OW_ESS_V9_1')
        from publication import render
        report=render(y,a,m)
        check(report!='MISSING_RENDERER','Missing publication dependencies. Restore them and resume.')
        import publish9
        decision=publish9.produce(y,a,m)
        put(y[21]/'RUN_STATUS.json',dict(primary=decision,appendix_tex=report,paper='00_PAPER/REPORT.html',run=m['id'],mode=m['mode'],publication='PDF_HTML_TEX_SOURCE',integrity='VALIDATED_BEFORE_SEAL',decision=a['report']['decision']))
        shutil.copy2(ROOT/'audit/verify_tree.py',y[22]/'verify_tree.py')
        put(y[22]/'SCOPE.md','# SHA-256 scope\n\nEvery regular file under this result except 22_CHECKSUMS/MANIFEST.json is covered. Verify the external ZIP digest before extraction. Use python -I -B verify_tree.py here for content checks and replay. Preserve the tree exactly.\n')
        put(y[21]/'INDEX.json',manifest(stage,['21_FINAL_REPORTS/INDEX.json']))
        put(y[22]/'MANIFEST.json',manifest(stage))
        verify_result(stage)
        os.replace(stage,final)
    mark(p,'SEALED',result=name)
    export_result(final)
    print('TECHNICAL CHECKS PASSED | V9 finite checks:',decision,'| V8 replication:',a['report']['decision'])
    detail=get(paths(final)[2]/'V9.json')
    print('Recorded discrepancies in all checks:',len(detail['issues']),flush=True)
    if detail['issues']:print('Review 12_COUNTEREXAMPLES before quoting any affected result.')
    print('Report:',final/'00_PAPER'/'REPORT.html')
    print('V9 report PDF:',final/'00_PAPER'/'REPORT.pdf')
    print('Optional TeX compilation for the V8 appendix:',report)
    print('To open the V9 report use 05_OPEN_RESULTS.bat. For the ZIP use 12_OPEN_EXPORTS.bat.')
    print('FULL is researcher-run only.' if m['mode']=='SMOKE' else 'Keep the full archive and its checksum for audit.')
def verify_result(path):
    check(path.is_dir(),'No finished result at '+str(path))
    y=paths(path)
    seal=y[22]/'MANIFEST.json'
    metadata=get(seal)
    names={f.relative_to(path).as_posix() for f in path.rglob('*') if f.is_file() and f!=seal}
    check(names==set(metadata) and all(sha(path/key)==h for key,h in metadata.items()),'Result file list or checksum changed')
    check(sha(y[1]/'run.json')==(y[1]/'run.sha256').read_text(),'run digest mismatch')
    validate_core(y[1])
    m=get(y[1]/'run.json')
    check(m['source']==release()==sha(y[15]/'OW_ESS_V9_1/SOURCE.json') and m['protocol']==sha(ROOT/'protocol/protocol.json'),'Source or protocol mismatch')
    check(m['mode'] in ('SMOKE','FULL') and m['id'].startswith(m['mode']+'_') and m['seed']==P['seed'],'Run identity')
    a=collect8.collect(y[1],m['mode'])
    state=get(y[21]/'RUN_STATUS.json')
    check(state['decision']==a['report']['decision'] and state['mode']==m['mode'] and state['run']==m['id'],'Run decision or ID mismatch')
    import science9
    science9.verify(y,a,m,state)
    for item in get(y[20]/'assets.json'):
        base=y[9 if item['id'].startswith('F') else 8]
        check(item['digest']==sha(base/item['file']),'Asset changed')
    check(a['report']==get(y[2]/'verified.json'),'raw summary replay')
    for num,key in [(1,'energy'),(1,'ties'),(1,'joint'),(1,'eta'),(1,'dp'),(1,'thresholds'),(2,'certificates'),(6,'controls'),(14,'timings'),(14,'storage'),(7,'paired')]:
        rr=read(y[num]/(key+'.csv'))
        check(len(rr)==len(a[key]) and all(all(x[k]==('' if v is None else (pack(v).decode() if isinstance(v,(list,dict,tuple)) else str(v))) for k,v in z.items()) for x,z in zip(rr,a[key])),key+' reduction')
    print('Verified sealed result:',path.name,flush=True)
def archive_files(path):
    z=X/(path.name+'.zip')
    return z,z.with_suffix('.sha256')

def verify_archive(path):
    z,d=archive_files(path)
    check(z.is_file() and d.is_file(),'Incomplete export. Use 06_EXPORT_RESULTS.bat to restore missing files.')
    record=d.read_text(encoding='ascii').strip().split()
    check(len(record)==2 and record[1]==z.name and record[0]==sha(z),'Archive digest or filename mismatch. Keep the original files for inspection.')
    verify_zip(z,path)
    print('Archive and checksum verified.',flush=True)

def export_result(path):
    z,d=archive_files(path)
    if z.exists():
        if not d.exists():
            verify_zip(z,path)
            put(d,sha(z)+'  '+z.name+'\n')
    elif d.exists():
        # Recreate the exact archive in isolation. A surviving digest is evidence.
        with tempfile.TemporaryDirectory(dir=X) as t:
            trial=Path(t)/z.name
            archive(path,trial)
            check(d.read_text().split()==[sha(trial),z.name],'Original checksum differs. Preserved it. Restore the matching ZIP or use 10_REBUILD_REPORT.bat for a separate revision.')
            os.replace(trial,z)
    else:archive(path,z)
    verify_archive(path)
    print('ZIP',z,flush=True)

def pending_export(p):
    dest=D/p.name
    return dest.is_dir() and not all(t.is_file() for t in archive_files(dest))

def resume_target(args):
    if args:return resolve(W,args)
    # A completed FULL core awaiting its export must take priority over older smoke jobs.
    candidates=[t for t in W.glob('*_*') if t.is_dir() and t.name.startswith(('SMOKE_','FULL_'))]
    full=[t for t in candidates if t.name.startswith('FULL_')]
    if full:
        current=max(full,key=lambda t:t.name)
        if (D/current.name).exists() and not pending_export(current):
            raise ValueError('Latest FULL is sealed and exported. Use 04_VERIFY.bat or provide an explicit unfinished run ID.')
        return current
    unfinished=[q for q in candidates if not (D/q.name).exists() or pending_export(q)]
    check(unfinished,'No incomplete run. Use 02_START.bat for a fresh FULL or 04_VERIFY.bat for a completed run.')
    return max(unfinished,key=lambda q:q.name)

def resolve(folder,args,unfinished=False):
    if args:
        check(Path(args[0]).name==args[0] and args[0].startswith(('SMOKE_','FULL_')),'Expected a run ID')
        opts=[folder/args[0]]
    else:
        opts=sorted([v for v in folder.glob('*_*') if v.is_dir() and v.name.startswith(('FULL_','SMOKE_')) and
                 (not unfinished or not (D/v.name).exists())],key=lambda v:(v.name.startswith('FULL_'),v.name),reverse=True)
    check(opts and opts[0].is_dir(),'No matching run. Use .\\02_START.bat for a new FULL run or .\\07_SMOKE_TEST.bat for a test.')
    print('Selected',opts[0].name);return opts[0]
def main(args):
    cmd,*rest=args or ['preflight']
    release()
    if cmd=='preflight':probe();return
    if cmd=='resume':
        prior=resume_target(rest)
        if (D/prior.name).is_dir():
            with lock(W/'.active.lock'):
                print('Rechecking a sealed result. No measurements will be repeated.')
                verify_result(D/prior.name)
                export_result(D/prior.name)
            return
    if cmd in ('start','smoke','resume','render','rebuild'):
        if os.environ.get('OW8_RENDER_ENV')!='1':probe()
        dependency_run(args)
    if cmd in ('start','smoke','resume','render','rebuild'):
        with lock(W/'.active.lock'):
            if cmd=='start':
                check(rest in ([],['fresh']),'Use 02_START.bat or 02_START.bat fresh.')
                existing=sorted(t for t in W.glob('FULL_*') if t.is_dir())
                if existing and not rest:
                    last=existing[-1]
                    check((D/last.name).exists() and not pending_export(last),'Unfinished FULL found. Use 03_RESUME.bat or explicitly use 02_START.bat fresh for an independent run.')
            if cmd in ('start','smoke'):p=create('FULL' if cmd=='start' else 'SMOKE')
            elif cmd=='resume':p=prior
            else:p=resolve(W,rest,cmd=='render')
            if not (p/'core.json').exists():
                check(cmd not in ('render','rebuild'),'Run is incomplete. Use Resume.')
                prev=active(p)['host'];now=host()
                check(all(prev[k]==now[k] for k in ['system','cpu','python','cores']),'Run environment changed. Keep timing sessions separate and resume with the original environment.')
                run_core(p)
            publish(p,cmd=='rebuild')
    elif cmd=='exports':
        check(X.is_dir(),'No exports yet. Complete a run first.')
        print(X)
        if sys.platform=='win32':os.startfile(str(X))
    elif cmd in ('verify','export','open'):
        if not rest and not any(D.glob('FULL_*')) and any(W.glob('FULL_*')):
            prior=resolve(W,rest)
            print('No sealed FULL results. Current stage:',get(prior/'state.json').get('phase') if (prior/'state.json').is_file() else 'created')
            raise ValueError('Use 03_RESUME.bat after the previous process stops. Smoke results cannot replace FULL.')
        if not rest and any(W.glob('FULL_*')):
            current=max(t.name for t in W.glob('FULL_*') if t.is_dir())
            if not (D/current).exists():
                raise ValueError('The latest FULL has no sealed output yet: '+current+'. Resume it or give an explicit earlier ID.')
        p=resolve(D,rest)
        if cmd=='open':
            print(p)
            if sys.platform=='win32':os.startfile(str(p/'00_PAPER'/'REPORT.html'))
        else:
            verify_result(p)
            if cmd=='export':
                with lock(W/'.active.lock'):export_result(p)
            else:verify_archive(p)
    elif cmd in ('handoff','handoff-check'):
        import portable
        if cmd=='handoff':portable.export(resolve(W,rest) if rest or any(f.is_dir() and f.name.startswith(('FULL_','SMOKE_')) for f in W.glob('*_*')) else None)
        else:portable.verify(rest)
    elif cmd=='test':
        import unittest
        suite=unittest.defaultTestLoader.discover(str(ROOT/'tests'))
        if not unittest.TextTestRunner(verbosity=2).run(suite).wasSuccessful():raise SystemExit(2)
    elif cmd=='compare':
        from portable import compare_runs
        compare_runs(*map(Path,rest))
    else:raise ValueError('Unknown command '+cmd)
if __name__=='__main__':
    try:main(sys.argv[1:])
    except KeyboardInterrupt:print('Interrupted. Keep this folder and run .\\03_RESUME.bat');sys.exit(130)
    except Exception as e:
        traceback.print_exc()
        print('Stopped:',e,flush=True)
        try:
            W.mkdir(exist_ok=True)
            put(W/('error_'+token()+'.log'),traceback.format_exc())
        except OSError:pass
        sys.exit(1)
