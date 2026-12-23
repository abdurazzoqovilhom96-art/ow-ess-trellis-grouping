"""V3 integer interval calculation on a refined right-endpoint grid."""
from bounds import sums, bisect_left, check

def grid(n):
    p=min(120,4*n-2)
    previous=1<<(4*n-p)
    yield previous
    for _ in range(p-1):
        for u in range(1,5):
            yield previous + u*(previous//4)
        previous *= 2

def fine(rows,cols,tau,widths,n,extra=None,clock=None):
    C,M=sums(cols)
    ys=[y for y,m in cols]
    neg=[-y for y in ys]
    data=[]
    for x,m in rows:
        a=bisect_left(neg,-(tau//x))
        b=a+int(a<len(ys) and x*ys[a]==tau)
        data.append((x,m,a,b,x*M[a]-tau*C[a]))
    def count(z):
        intervals=[]
        for x,m,a,b,g in data:
            target=g-z//m
            if target<=0:continue
            i,h=0,a
            while h-i>1:
                u=(i+h)//2
                if x*M[u]-tau*C[u]>=target:h=u
                else:i=u
            diff=x*ys[i]-tau
            left=C[i]+(target-x*M[i]+tau*C[i]+diff-1)//diff
            i,h=b,len(C)
            while h-i>1:
                u=(i+h)//2
                if x*M[u]-tau*C[u]>=target:i=u
                else:h=u
            right=C[i] if i==len(ys) else C[i]+(x*M[i]-tau*C[i]-target)//(tau-x*ys[i])
            check(0<left<=C[a]<=C[b]<=right<=C[-1],'layer endpoints')
            intervals.append((right,left))
        endpoint=total=0
        for r,l in sorted(intervals):
            if l>endpoint: endpoint=r;total+=1
        return total
    if isinstance(extra,str):
        from rel import refine
        return refine(count,n,widths,0 if extra=='DEEP90' else 30,extra=='FIX120',clock)
    trail=[[0,count(0)]]
    penalties={w:0 for w in widths}
    if extra is not None:
        for q in range(min(60,4*n),0,-1):
            z=1<<(4*n-q)
            trail.append([z,count(z)])
            if trail[-1][1]<=min(widths):break
        if trail[-1][1]>min(widths):trail.append([16**n,count(16**n)])
        def penalty(h):
            return sum(max(h-w,0) for w in widths)
        for _ in range(extra):
            gaps=[((b-a)*(penalty(x)-penalty(y)), -i) for i,((a,x),(b,y)) in enumerate(zip(trail,trail[1:])) if b-a>=2]
            if not gaps:break
            gap,i=max(gaps)
            if not gap:break
            i=-i
            a,b=trail[i][0],trail[i+1][0]
            # For an initial [0,2^s] move down 8 orders, otherwise bisect.
            z=b>>8 if a==0 and b>=256 else (a+b)//2
            trail.insert(i+1,[z,count(z)])
        for (a,x),(b,y) in zip(trail,trail[1:]):
            check(a<b and x>=y,'adaptive monotonicity')
            for w in widths:penalties[w]+=(b-a)*max(y-w,0)
        return penalties,trail
    for z in grid(n):
        h=count(z)
        old,prev=trail[-1]
        check(prev>=h,'layer monotonicity')
        for w in widths:penalties[w]+=(z-old)*max(h-w,0)
        trail.append([z,h])
        if h<=min(widths):break
    return penalties,trail

