"""One worker per timing. Never reuse a timing process."""
from pathlib import Path
import sys, json, subprocess, time, hashlib, platform, os
from datetime import datetime, timezone
ROOT=Path(__file__).resolve().parent
sys.path.insert(0,str(ROOT/'legacy'/'src'))
import tasks, bounds, fine
P=json.loads((ROOT/'protocol.json').read_text(encoding='utf8'))
def check(ok,msg):
    if not ok:raise ValueError(msg)
def utc():return datetime.now(timezone.utc).isoformat()
def save(path,data):
    tmp=path.with_suffix('.tmp')
    tmp.write_text(json.dumps(data,ensure_ascii=False,sort_keys=True,indent=1),encoding='utf8')
    tmp.replace(path)
def load(path):return json.loads(path.read_bytes())
def env():
    cpu=platform.processor() or platform.machine()
    try:
        if sys.platform.startswith('linux'):
            cpu=next(t.split(':',1)[1].strip() for t in Path('/proc/cpuinfo').read_text().splitlines() if t.startswith('model name'))
        elif os.name=='nt':
            import winreg
            with winreg.OpenKey(winreg.HKEY_LOCAL_MACHINE,r'HARDWARE\DESCRIPTION\System\CentralProcessor\0') as k:
                cpu=winreg.QueryValueEx(k,'ProcessorNameString')[0].strip()
    except (OSError,StopIteration,IndexError):pass
    return dict(os=platform.platform(),cpu=cpu,python=sys.version,cores=os.cpu_count(),architecture=platform.machine(),clock=time.get_clock_info('perf_counter').resolution)
def batches(mode):
    return [(n,2*n+d,j) for n in P[mode+'_n'] for d in (0,n//32) for j in (3*n//8,n//2)]
def widths(mode):return P['widths' if mode=='full' else 'smoke_widths']
def measured(mode,n,k,j,method):
    ws=widths(mode)
    cpu=time.process_time_ns()
    start=time.perf_counter_ns()
    args=bounds.inputs(n,k,j,0)
    trail=[];stamps=[]
    if method=='T3':result=bounds.t3(*args,ws)
    elif method=='INT60':result,trail=bounds.layer(*args,ws,n,60)
    elif method=='AD12':result,trail=fine.fine(*args,ws,n,P['extra_points'])
    elif method=='INT120x4':result,trail=fine.fine(*args,ws,n)
    elif method in ('REL120','DEEP90','FIX120'):result,trail=fine.fine(*args,ws,n,method,(start,stamps) if method!='DEEP90' else None)
    else:raise ValueError(method)
    ns=time.perf_counter_ns()-start
    peak=tasks.rss()
    return dict(ns=ns,cpu_ns=time.process_time_ns()-cpu,stamps=stamps,points=(len(trail)-1) if trail else None,trail=trail,rss=peak,values=[result[w] for w in ws],rows=len(args[0]),digest=hashlib.sha256(str(args).encode()).hexdigest())
def jobs(mode):
    for i,(n,k,j) in enumerate(batches(mode)):
        for rep in range(P[mode+'_repeats']+P['warmup']):
            a=(P['seed']+i+rep)%len(P['methods'])
            order=P['methods'][a:]+P['methods'][:a]
            if (i+rep)//len(P['methods'])%2:order=order[::-1]
            for tag in order:yield [mode,n,k,j,tag,rep+1-P["warmup"]]
def digest():
    h=hashlib.sha256()
    for f in ['protocol.json','fine.py','rel.py','bench.py']+sorted('legacy/src/'+p.name for p in (ROOT/'legacy/src').glob('*.py')):
        h.update((ROOT/f).read_bytes())
    return h.hexdigest()
if __name__=='__main__':
    if sys.argv[1]=='child':print(json.dumps(measured(*json.loads(sys.argv[2])[:-1])))
