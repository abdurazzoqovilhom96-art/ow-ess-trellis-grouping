"""One child process for each mathematical job or timed method invocation."""
from pathlib import Path
import json,sys,time,os,hashlib
from fractions import Fraction as F
from sources import CBD2
from model import construct,check
from verify import verify
from constructive_code import _round_ratio_cbd2
from exact_topk import exact_topk
from interval import interval,inside
from itertools import product
import bounds,pilot

ROOT=Path(__file__).resolve().parents[1]
P=json.loads((ROOT/'plan.json').read_bytes())

def grid(smoke):
    return [[0,a,_round_ratio_cbd2(a)+d] for a in range(1,1+(1 if smoke else P['h1_max'])) for d in P['offsets']]

def rss():
    if os.name!='nt':
        import resource
        return resource.getrusage(resource.RUSAGE_SELF).ru_maxrss*(1 if sys.platform=='darwin' else 1024)
    import ctypes as c
    from ctypes import wintypes as w
    class PMC(c.Structure):
        _fields_=[('cb',w.DWORD),('PageFaultCount',w.DWORD)]+[(name,c.c_size_t) for name in
            ['PeakWorkingSetSize','WorkingSetSize','QuotaPeakPagedPoolUsage','QuotaPagedPoolUsage',
             'QuotaPeakNonPagedPoolUsage','QuotaNonPagedPoolUsage','PagefileUsage','PeakPagefileUsage']]
    proc=c.WinDLL('kernel32').GetCurrentProcess
    proc.restype=w.HANDLE
    get=c.WinDLL('psapi').GetProcessMemoryInfo
    get.argtypes=[w.HANDLE,c.POINTER(PMC),w.DWORD]
    get.restype=w.BOOL
    info=PMC()
    info.cb=c.sizeof(info)
    if not get(proc(),c.byref(info),info.cb):return None
    return info.PeakWorkingSetSize

def top_check(n,k):
    top=exact_topk(CBD2,n,2**k)
    tau,left=pilot.threshold(n,2**k)
    above=sum(m*x for x,m in pilot.classes(n).items() if x>tau)
    check(top.V==F(above+left*tau,16**n) and top.tau==F(tau,16**n),'Vstar')
    return top

def compute(job,smoke):
    tag=job[0]
    n,k=job[1:3]
    if tag=='WIDTH':
        top=top_check(n,k)
        result=pilot.study(n,k)
        result['Vstar']=str(top.V)
        result['cone']=interval(n,k,top)
        # Verify packed intervals from the multinomial formula, independent of pilot recursion.
        from bisect import bisect_left,bisect_right
        from itertools import accumulate
        j=result['certificate_cut']
        tau=result['tau_numerator']
        col=bounds.groups(n-j)
        neg=[-v for v,_ in col]
        sums=list(accumulate((m for x,m in col),initial=0))
        possible=dict(bounds.groups(j))
        right=0
        for x,a,b in result['disjoint']:
            check(x in possible and a>right and a==sums[bisect_left(neg,-(tau//x))]
                  and b==sums[bisect_right(neg,-((tau+x-1)//x))],'cut witness')
            right=b
        check(len(result['disjoint'])==result['lower'],'lower length')
        return result
    raise ValueError(tag)
