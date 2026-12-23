"""Exact rational cone for tie-independent, unconstrained top-K coverage (CBD2)."""
from fractions import Fraction as F
from math import comb
from model import check

def interval(n,k,top):
    tau=int(top.tau*16**n)
    groups={'A':[],'B':[],'C':[]}
    partial=bool(top.tie_taken)
    for j in range(n+1):
        for i in range(n-j+1):
            p=6**(n-i-j)*4**i
            label='A' if p>tau or (p==tau and not partial) else ('B' if p==tau else 'C')
            groups[label].append((i,j))
    def extreme(label,op):
        row={}
        for i,j in groups[label]:
            row[j]=op(i,row.get(j,i))
        return [(i,j) for j,i in row.items()]
    lower,upper=F(1),None
    wlo=whi=None
    for a,b in ([('A','B'),('B','C')] if partial else [('A','C')]):
        for x,y in extreme(a,max):
            for u,v in extreme(b,min):
                if y==v:
                    check(x<u,'inconsistent equal slopes')
                    continue
                bound=F(u-x,y-v)
                if y<v and bound>lower:
                    lower,wlo=bound,[[x,y],[u,v]]
                if y>v and (upper is None or bound<upper):
                    upper,whi=bound,[[x,y],[u,v]]
    check(upper is None or upper>lower,'empty cone')
    for den in range(1,2*n+2):
        num=int(lower*den)+1
        if upper is None or F(num,den)<upper: break
    else: raise ValueError('no mediant')
    def robust(a,b):
        scores=[[a*i+b*j for i,j in groups[t]] for t in 'ABC' if groups[t]]
        return all(max(x)<min(y) for x,y in zip(scores,scores[1:]))
    check(robust(den,num),'cone witness')
    for h in [wlo,whi]:
        if h:
            (x,y),(u,v)=h
            q=F(u-x,y-v)
            check(not robust(q.denominator,q.numerator),'open boundary')
    return dict(n=n,k=k,partial=partial,lower=str(lower),upper=str(upper) if upper else None,
                lower_witness=wlo,upper_witness=whi,min_den=den,num=num)

def inside(data,h):
    r=F(h[2],h[1])
    return r>F(data['lower']) and (data['upper'] is None or r<F(data['upper']))
