"""Normalized, exact priority. Never read T3 or measured time."""
from math import isqrt,prod
from time import perf_counter_ns
def refine(count,n,widths,steps=30,fixed=False,clock=None):
    if clock is not None:
        start,log=clock
        original=count
        def count(z):
            v=original(z)
            log.append([perf_counter_ns()-start,z,v])
            return v
    if n<30:raise ValueError('REL needs n>=30')
    levels=[0]+[1<<(4*n-q) for q in list(range(120,60,-2))+list(range(60,0,-1))]
    trail=[[z,count(z)] for z in levels]
    if fixed:
        for q in range(61,120,2):
            z=1<<(4*n-q)
            trail.append([z,count(z)])
        trail.sort()
        steps=0
    for _ in range(steps):
        gaps=[]
        for i,((a,x),(b,y)) in enumerate(zip(trail,trail[1:])):
            if x<y:raise ValueError('H increased')
            if b-a>=2 and x>y and x>min(widths):
                gaps.append((i,[(b-a)*(max(x-w,0)-max(y-w,0)) for w in widths]))
        if not gaps:break
        sums=[sum(v) for v in zip(*(g for i,g in gaps))]
        common=prod(m for m in sums if m)
        weights=[common//m if m else 0 for m in sums]
        i=max(gaps,key=lambda q:sum(a*b for a,b in zip(weights,q[1])))[0]
        a,b=trail[i][0],trail[i+1][0]
        z=max(a+1,min(b-1,isqrt(a*b) if a else b//2))
        trail.insert(i+1,[z,count(z)])
    values={w:0 for w in widths}
    for (a,x),(b,y) in zip(trail,trail[1:]):
        if not (a<b and x>=y):raise ValueError('bad grid')
        for w in widths:values[w]+=(b-a)*max(y-w,0)
    return values,trail
