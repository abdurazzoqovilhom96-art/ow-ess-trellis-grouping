"""Independent forward mass/count transfer and reverse residual equivalence.
No import from the construction or the trellis implementation.
"""
from fractions import Fraction
from math import isqrt

def verify(src,n,K,r):
    h=r['h']
    weights=src.weights
    classes=sorted(set(weights),reverse=True)
    cost=[h[classes.index(w)] for w in weights]
    den=sum(weights)
    mu=sum(w*x for w,x in zip(weights,cost))
    var=den*sum(w*x*x for w,x in zip(weights,cost))-mu**2
    step={'q2':2,'q4':4}.get(r['mode'],1)
    bounds=[]
    for rem in reversed(range(n)):
        if rem and r['z']!='none':
            z=Fraction(r['z'])
            num=z.numerator**2*var*rem
            div=(z.denominator*den)**2
            d=isqrt(num//div)
            d+=int(d*d*div<num)
            lower=max(0,mu*rem//den-d)
            upper=(mu*rem+den-1)//den+d if r['mode']=='band' else None
        else: lower,upper=0,None
        bounds.append((lower,upper))
    th=r['theta']
    beta=r['beta']
    if (len(beta)!=n if r['take'] else beta!=[]): return False
    def move(t,a,d):
        if d is None: return None
        v=d-cost[a]
        if t==n-1: return 1 if v>=1 else None
        lo,hi=bounds[t]
        if v<lo: return None
        return min(v,hi) if hi is not None else (v//step)*step
    # Simultaneous full lower/upper automata, persistent comparison -1,0,1.
    def edge(t,state,a):
        x,y,rel=state
        if rel==0: rel=(a>beta[t])-(a<beta[t])
        return move(t,a,x),move(t,a,y),rel
    root=(th,th+1,0 if beta else 1)
    cur={root:(1,1)}
    layers=[]
    eq=root
    for t in range(n):
        layers.append(list(cur))
        nxt={}
        if beta: eq=edge(t,eq,beta[t])
        for s,(cnt,mass) in cur.items():
            for a,w in enumerate(weights):
                key=edge(t,s,a)
                c,m=nxt.get(key,(0,0))
                nxt[key]=c+cnt,m+mass*w
        cur=nxt
    if beta and eq!=(None,1,0): return False
    base=upper=size=mass=0
    cls={}
    for s,(cnt,v) in cur.items():
        x,y,rel=s
        if x and not y: return False
        if x: base+=cnt
        if y: upper+=cnt
        if x or (y and rel<=0):
            size+=cnt
            mass+=v
            cls[s]=0
    width=0
    for t in reversed(range(n)):
        tab={}
        ids={}
        for s in layers[t]:
            sig=tuple(cls.get(edge(t,s,a),-1) for a in range(len(weights)))
            if max(sig)>=0: ids[s]=tab.setdefault(sig,len(tab))
        if t: width=max(width,len(tab))
        cls=ids
    if r['plateau']:
        if not (bounds[0][1] is not None and th>=bounds[0][1]+max(cost)
                and base==upper==size<=K): return False
    elif not (base<=K<upper and size==K): return False
    return (base==r['base'] and upper==r['upper'] and size==r['size']
            and size-base==r['take'] and K-size==r['slack'] and width==r['W']
            and Fraction(mass,den**n)==Fraction(r['V']))
