"""Integer bounds, in unnormalised mass units. See docs/MATH.md."""
from bisect import bisect_left
from itertools import accumulate
from model import check
from dual import groups
from functools import lru_cache

def inputs(n,k,j,cap):
    left=2**k
    for tau,m in groups(n):
        if left<=m: break
        left-=m
    cols=groups(n-j)
    rows=[r for r in groups(j) if r[0]*cols[0][0]>tau]
    if cap:
        rows=sorted(sorted(rows,key=lambda r:(r[0]*r[1],r[0]),reverse=True)[:cap],reverse=True)
    return rows,cols,tau

def sums(items):
    return (list(accumulate((c for x,c in items),initial=0)),
            list(accumulate((x*c for x,c in items),initial=0)))

def t3(rows,cols,tau,widths):
    """Exact T3 via anti-Monge divide-and-conquer. leftmost maximizer."""
    R,X=sums(rows)
    C,Y=sums(cols)
    neg=[-y for y,_ in cols]
    m=len(rows)
    # Each cache entry represents a consecutive row block [i,j).
    # Bounded cache avoids a quadratic array of large integers.
    @lru_cache(maxsize=140000)
    def gain(i,j):
        a=X[j]-X[i]
        b=(R[j]-R[i])*tau
        t=bisect_left(neg,-(b//a))
        return a*Y[t]-b*C[t]
    try:
        exact=sum(gain(i,i+1) for i in range(m))
        if not m: return {w:0 for w in widths}
        last=[0]+[gain(0,j) for j in range(1,m+1)]
        peak=max(last)
        ans=[exact,exact-peak]
        for p in range(2,min(m,max(widths))+1):
            new=[-1]*(m+1)
            def solve(lo,hi,a,b):
                if lo>hi:return
                j=(lo+hi)//2
                mx=-1
                arg=a
                for i in range(a,min(j-1,b)+1):
                    v=last[i]+gain(i,j)
                    if v>mx: mx,arg=v,i
                new[j]=mx
                solve(lo,j-1,a,arg)
                solve(j+1,hi,arg,b)
            solve(p,m,p-1,m-1)
            last=new
            peak=max(peak,max(last))
            check(peak<=exact,'dual ceiling')
            ans.append(exact-peak)
            if peak==exact:break
        check(len(ans)>max(widths) or ans[-1]==0,'T3 termination')
        return {w:ans[min(w,len(ans)-1)] for w in widths}
    finally:
        gain.cache_clear()

def layer(rows,cols,tau,widths,n,levels):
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
    trail=[[0,count(0)]]
    penalties={w:0 for w in widths}
    for power in range(min(levels,4*n),0,-1):
        z=1<<(4*n-power)
        h=count(z)
        old,prev=trail[-1]
        check(prev>=h,'layer monotonicity')
        for w in widths:penalties[w]+=(z-old)*max(h-w,0)
        trail.append([z,h])
        if h<=min(widths):break
    return penalties,trail

def independent_layer(rows,cols,tau,trail,widths):
    """Reverse greedy, endpoint interpolation from opposite side."""
    neg=[-y for y,m in cols]
    C,M=sums(cols)
    D=[]
    for x,m in rows:
        i=bisect_left(neg,-(tau//x))
        D.append((x,m,i,x*M[i]-tau*C[i]))
    sums2={w:0 for w in widths}
    prev=0
    for z,target in trail:
        iv=[]
        for x,m,h,best in D:
            lev=best-z//m
            if lev<=0:continue
            def val(i):return x*M[i]-tau*C[i]
            a=bisect_left(range(h+1),lev,key=val)
            from bisect import bisect_right
            b=bisect_right(range(len(C)),-lev,lo=h,key=lambda l:-val(l))-1
            low=C[a]-(val(a)-lev)//(-x*neg[a-1]-tau)
            hi=C[-1] if b==len(neg) else C[b]+(val(b)-lev)//(tau+x*neg[b])
            iv.append((low,hi))
        last=C[-1]+1
        num=0
        for a,b in sorted(iv,reverse=True):
            if b<last:num+=1;last=a
        check(num==target,'reverse layer')
        for w in widths:sums2[w]+=(z-prev)*max(num-w,0)
        prev=z
    return sums2

def reverse_t3(rows,cols,tau,widths):
    """Independent suffix recurrence. For <=384 rows also use exhaustive DP."""
    from bisect import bisect_right
    m=len(rows)
    R,X=sums(rows)
    C,Y=sums(cols)
    ascending=list(reversed([y for y,_ in cols]))
    @lru_cache(maxsize=140000)
    def reward(i,j):
        v=X[j]-X[i]
        a=tau*(R[j]-R[i])
        end=len(cols)-bisect_right(ascending,a//v)
        return v*Y[end]-a*C[end]
    try:
        exact=[0]*(m+1)
        for i in range(m-1,-1,-1):
            exact[i]=reward(i,i+1)+exact[i+1]
        prev=[0]*(m+1)
        result={}
        for p in range(1,min(max(widths),m)+1):
            cur=exact.copy()
            stack=[(0,m-p-1,1,m)]
            while stack:
                lo,hi,lower,upper=stack.pop()
                if hi<lo:continue
                i=(lo+hi)//2
                # Largest argmax, unlike forward recurrence.
                v,j=max((reward(i,j)+prev[j],j) for j in range(max(lower,i+1),upper+1))
                cur[i]=v
                stack.extend([(lo,i-1,lower,j),(i+1,hi,j,upper)])
            prev=cur
            if p in widths:result[p]=exact[0]-prev[0]
            if prev[0]==exact[0]:break
        result={w:result.get(w,0) for w in widths}
        if m<=384 and m:
            from dual import partition
            ind,best=partition(rows,cols,tau,widths)
            check(result=={w:ind-best[w] for w in widths},'unpruned DP')
        return result
    finally:
        reward.cache_clear()
