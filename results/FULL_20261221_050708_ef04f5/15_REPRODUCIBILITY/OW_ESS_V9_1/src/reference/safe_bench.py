"""Checkpoint entire timing blocks. Restart only a partial or damaged block."""
import sys,os,subprocess,json,hashlib,shutil,platform
from pathlib import Path
from datetime import datetime,timezone
from bench import ROOT,P,check,utc,jobs,load,save,env,digest,widths

def sha(path):
    return hashlib.sha256(path.read_bytes()).hexdigest()

def valid(records,stamp,group):
    if not stamp.is_file():return False
    hashes=load(stamp)
    check(hashes=={f.name:sha(f) for f in records},'Raw timing changed after checkpoint. Keep this directory and start a new run.')
    for path,job in zip(records,group):
        check(load(path)['job']==job,'Wrong timing ID')
    return True

def run(mode,out):
    out.mkdir(exist_ok=True,parents=True)
    raw=out/'raw'
    seals=out/'checkpoints'
    for p in (raw,seals):p.mkdir(exist_ok=True)
    plan=list(jobs(mode))
    meta=out/'machine.json'
    config=dict(mode=mode,environment=env(),benchmark_hash=digest(),checkpoint_version=1)
    if meta.is_file():
        data=load(meta)
        check(all(data[k]==v for k,v in config.items()),'Runtime changed. Extract the ZIP into a new folder.')
    else:
        check(not any(raw.iterdir()) and not any(seals.iterdir()),'Raw data without environment')
        save(meta,dict(**config,started=utc()))
    # Fail closed on a missing checkpoint for an earlier, already completed block.
    todo=[];block=len(P['methods'])
    for i in range(0,len(plan),block):
        group=plan[i:i+block]
        paths=[raw/f'{j:04}.json' for j in range(i,i+block)]
        seal=seals/f'{i//block:04}.json'
        if valid(paths,seal,group):
            check(not todo,'Gap inside completed timing series')
        else:
            todo.append((i,paths,seal,group))
    if not todo:
        if not (out/'bench_end.json').exists():save(out/'bench_end.json',dict(completed=utc(),jobs=len(plan)))
        return
    check(not (out/'bench_end.json').exists(),'Missing completed block')
    history=out/'timing_sessions.json'
    info=load(history) if history.exists() else []
    info.append(dict(utc=utc(),first_job=todo[0][0],discarded_unsealed=sum(f.exists() for f in todo[0][1])))
    save(history,info)
    for i,paths,seal,group in todo:
        print(f'{i+1}/{len(plan)} n,k,j={group[0][1:4]} trial={group[0][-1]}',flush=True)
        for path,job in zip(paths,group):
            import time
            if path.exists():
                old=out/'interrupted'
                old.mkdir(exist_ok=True)
                path.rename(old/(str(time.time_ns())+'-'+path.name))
            started=time.perf_counter_ns()
            result=subprocess.run([sys.executable,'-E','-s','-B','-X','utf8',str(ROOT/'bench.py'),'child',json.dumps(job)],capture_output=True,timeout=P['timeout_seconds'])
            if result.returncode:raise RuntimeError(result.stderr.decode('utf8','replace'))
            v=json.loads(result.stdout)
            v['wall_ns']=time.perf_counter_ns()-started
            check(v['ns']>0 and len(v['values'])==len(widths(mode)),'Incomplete timing')
            save(path,dict(job=job,record=v,utc=utc()))
        save(seal,{f.name:sha(f) for f in paths})
    save(out/'bench_end.json',dict(completed=utc(),jobs=len(plan)))

if __name__=='__main__':
    check(len(sys.argv)==3 and sys.argv[1] in ('smoke','full'),'arguments')
    run(sys.argv[1],Path(sys.argv[2]))
