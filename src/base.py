"""Storage, integrity checks and run-independent primitives."""
import csv, hashlib, json, os, platform, shutil, sys, time, zipfile, contextlib
from datetime import datetime,timezone
from pathlib import Path
ROOT=Path(__file__).resolve().parents[1]
def check(v,m):
    if not v: raise ValueError(m)
def utc():return datetime.now(timezone.utc).isoformat(timespec='seconds')
def pack(x):return json.dumps(x,sort_keys=True,separators=(',',':'),allow_nan=False,ensure_ascii=False).encode()
def dig(b):return hashlib.sha256(b).hexdigest()
def sha(p):
    with open(p,'rb') as f:return hashlib.file_digest(f,'sha256').hexdigest()
def put(p,value):
    p=Path(p);p.parent.mkdir(parents=True,exist_ok=True)
    b=value if isinstance(value,bytes) else value.encode('utf-8') if isinstance(value,str) else pack(value)
    tmp=p.with_name(p.name+'.pending')
    with tmp.open('wb') as f:f.write(b);f.flush();os.fsync(f.fileno())
    os.replace(tmp,p)
def get(p):return json.loads(Path(p).read_bytes())
def lines(p,rows):
    put(p,b''.join(pack(x)+b'\n' for x in rows))
def table(p,rows,cols=None):
    import io
    stream=io.StringIO(newline='')
    c=cols or list(rows[0])
    out=csv.DictWriter(stream,fieldnames=c,lineterminator='\n');out.writeheader()
    for x in rows:out.writerow({k:pack(v).decode() if isinstance(v,(list,dict,tuple)) else v for k,v in x.items()})
    put(p,stream.getvalue())
def read(p):
    with open(p,encoding='utf-8-sig',newline='') as f:return list(csv.DictReader(f))
def files(p):
    return sorted(x for x in p.rglob('*') if x.is_file() and '__pycache__' not in x.parts and not x.name.endswith(('.pending','.pyc')))
def manifest(p,exclude=()):
    return {x.relative_to(p).as_posix():sha(x) for x in files(p) if x.relative_to(p).as_posix() not in exclude}
def release():
    dest=ROOT/'SOURCE.json';m=get(dest)
    for name,h in m.items():
        p=ROOT/name
        check(p.is_file() and sha(p)==h,'Changed or missing source: '+name)
    for d in ('src','tests','protocol','docs','audit','templates'):
        for p in files(ROOT/d):check(p.relative_to(ROOT).as_posix() in m,'Extra file in sealed source: '+p.name)
    return sha(dest)
def token():return datetime.now(timezone.utc).strftime('%Y%m%d_%H%M%S_')+os.urandom(3).hex()
def host():
    ram=None;avail=None;power='UNOBSERVED';load='UNOBSERVED'
    if os.name=='nt':
        import ctypes as c
        mem=c.create_string_buffer(64);c.c_uint32.from_buffer(mem).value=64
        if c.windll.kernel32.GlobalMemoryStatusEx(mem):
            ram,avail=(c.c_uint64.from_buffer(mem,i).value for i in (8,16))
        power_info=c.create_string_buffer(12)
        if c.windll.kernel32.GetSystemPowerStatus(power_info):power='AC status '+str(power_info.raw[0])
    elif Path('/proc/meminfo').exists():
        m={a.split(':')[0]:int(a.split()[1])*1024 for a in Path('/proc/meminfo').read_text().splitlines()}
        ram,avail=m.get('MemTotal'),m.get('MemAvailable');load=os.getloadavg()[0]
    return dict(python=platform.python_version(),system=platform.platform(),cpu=platform.processor() or platform.machine(),cores=os.cpu_count(),ram=ram,available=avail,disk_free=shutil.disk_usage(ROOT).free,load_1m=load,power=power,clock_resolution_s=time.get_clock_info('perf_counter').resolution)
def memory_peak():
    if os.name=='nt':
        import tasks
        return tasks.rss() or 'NA'
    else:
        import resource
        return resource.getrusage(resource.RUSAGE_SELF).ru_maxrss*(1 if sys.platform=='darwin' else 1024)
    return 'NA'
@contextlib.contextmanager
def lock(p):
    p.parent.mkdir(exist_ok=True,parents=True)
    with p.open('a+b') as f:
        if not p.stat().st_size:f.write(b'0');f.flush()
        f.seek(0)
        try:
            if os.name=='nt':
                import msvcrt
                msvcrt.locking(f.fileno(),msvcrt.LK_NBLCK,1)
            else:
                import fcntl
                fcntl.flock(f,fcntl.LOCK_EX|fcntl.LOCK_NB)
        except OSError as e:raise RuntimeError('A writer is active. Keep the first session running.') from e
        yield
def event(out,key,**kw):
    record={"utc":utc(),"event":key,**kw}
    log=out/'events.jsonl'
    if log.exists():
        with log.open('rb') as fp:
            fp.seek(0,2);n=fp.tell()
            if n:fp.seek(-1,2)
            last=fp.read()
        if n and last!=b'\n':
            b=log.read_bytes();head,_,tail=b.rpartition(b'\n')
            try:json.loads(tail);put(log,b+b'\n')
            except ValueError:
                put(out/('interrupted_'+token()+'.log'),tail)
                put(log,head+b'\n' if head else b'')
    with log.open('ab') as f:f.write(pack(record)+b'\n');f.flush();os.fsync(f.fileno())
def cached(out,key,fn):
    p=out/'tasks'/(key+'.json')
    if p.exists():return checked(p,key)
    t=time.perf_counter();obj=fn()
    v=dict(task=key,body=obj,seconds=time.perf_counter()-t)
    put(p,dict(**v,sha256=dig(pack(v))))
    event(out,'commit',task=key,sha256=sha(p))
    return obj
def checked(p,key):
    a=get(p);h=a.pop('sha256')
    check(a['task']==key and dig(pack(a))==h,'Checkpoint mismatch '+key)
    return a['body']
def archive(folder,path):
    path.parent.mkdir(parents=True,exist_ok=True)
    tmp=path.with_suffix('.pending')
    with zipfile.ZipFile(tmp,'w',zipfile.ZIP_DEFLATED,compresslevel=5) as z:
        for f in files(folder):z.write(f,folder.name+'/'+f.relative_to(folder).as_posix())
    verify_zip(tmp,folder,committed_only=True)
    os.replace(tmp,path)
    put(path.with_suffix('.sha256'),sha(path)+'  '+path.name+'\n')
def verify_zip(path,folder=None,*,committed_only=False):
    with zipfile.ZipFile(path) as z:
        names=z.namelist()
        check(len(names)==len(set(names)) and all('..' not in Path(n).parts and not n.startswith('/') for n in names),'Bad ZIP member')
        if folder:
            # Checkpoints omit interrupted writes. A delivered result must match every file.
            members=files(folder) if committed_only else (x for x in folder.rglob('*') if x.is_file())
            check(set(names)=={folder.name+'/'+x.relative_to(folder).as_posix() for x in members},'ZIP listing mismatch')
            for n in names:
                with z.open(n) as stream:
                    check(hashlib.file_digest(stream,'sha256').hexdigest()==sha(folder/n.split('/',1)[1]),'ZIP mismatch '+n)
        else:check(z.testzip() is None,'ZIP CRC mismatch')
P=get(ROOT/'protocol/protocol.json')
