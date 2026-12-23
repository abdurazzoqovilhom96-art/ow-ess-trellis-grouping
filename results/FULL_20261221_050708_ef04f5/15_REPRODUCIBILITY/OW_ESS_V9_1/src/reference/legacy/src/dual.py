"""Fixed-multiplier one-cut upper bound. No floating-point decisions."""
from math import comb
from itertools import accumulate
from bisect import bisect_right
from fractions import Fraction as F
from model import check

def groups(n):
    return sorted(((6**(n-i-j)*4**i,comb(n,i)*comb(n-i,j)*2**(i+j))
                   for i in range(n+1) for j in range(n-i+1)),reverse=True)

def partition(rows,cols,price,widths):
    # Every selected row type is offered a common menu of <=w column prefixes plus zero.
    # Equal-weight copies choose the same best prefix in the relaxed problem.
    rcount=list(accumulate((c for x,c in rows),initial=0))
    rmass=list(accumulate((x*c for x,c in rows),initial=0))
    ccount=list(accumulate((c for x,c in cols),initial=0))
    cmass=list(accumulate((x*c for x,c in cols),initial=0))
    neg=[-x for x,c in cols]
    m=len(rows)
    gains=[[]]
    for j in range(1,m+1):
        cur=[]
        for i in range(j):
            a=rmass[j]-rmass[i]
            b=price*(rcount[j]-rcount[i])
            l=bisect_right(neg,-(b//a+1))
            cur.append(a*cmass[l]-b*ccount[l])
        gains.append(cur)
    # best score on first j rows with exactly p nonempty groups (zero length allowed).
    # Remaining tail can always choose the empty prefix without using the menu.
    last=[0]+[-1]*m
    scores=[0]
    for p in range(1,min(m,max(widths))+1):
        new=[-1]*(m+1)
        for j in range(p,m+1):
            line=gains[j]
            new[j]=max(last[i]+line[i] for i in range(p-1 if p>1 else 0,j if p>1 else 1))
        last=new
        scores.append(max(scores[-1],max(new)))
    individual=sum(gains[j][j-1] for j in range(1,m+1))
    return individual,{w:scores[min(m,w)] for w in widths}

def certificate(n,k,top,widths,cut,cap):
    rows=groups(cut)
    cols=groups(n-cut)
    den=16**n
    price=int(top.tau*den)
    check(top.tau*den==price and price>0,'price')
    # Fixed subset choice by row mass, filtered to positive surplus.
    pool=[(x,c) for x,c in rows if x*cols[0][0]>price]
    selected=sorted(sorted(pool,key=lambda t:(t[0]*t[1],t[0]),reverse=True)[:cap],reverse=True)
    indiv,best=partition(selected,cols,price,widths)
    out={}
    for w,v in best.items():
        penalty=indiv-v
        U=top.V-F(penalty,den)
        check(0<=U<=top.V,'dual range')
        out[str(w)]=dict(U=str(U),penalty_num=penalty,relaxed_score=v)
    return dict(cut=cut,n=n,k=k,price=price,rows_total=len(rows),rows_active=len(pool),
                selected=selected,individual=indiv,bounds=out)

def second_check(cert,top,widths):
    # Enumerate optimal column prefix by a moving threshold per segment,
    # DP from the opposite end, using min regret and free zero tail.
    rows=cert['selected']
    m=len(rows)
    cols=groups(cert['n']-cert['cut'])
    price=cert['price']
    table=[]
    for i in range(m):
        p=q=0
        a=b=0
        end=0
        line=[]
        for j in range(i,m):
            x,c=rows[j]
            a+=x*c
            b+=c*price
            if i==j:
                while end<len(cols) and a*cols[end][0]>b:
                    y,d=cols[end]
                    p+=y*d
                    q+=d
                    end+=1
            while end and a*cols[end-1][0]<=b:
                end-=1
                y,d=cols[end]
                p-=y*d
                q-=d
            line.append(a*p-b*q)
        table.append(line)
    prev=[0]*(m+1)
    total=sum(line[0] for line in table)
    check(total==cert['individual'],'dual sum')
    for w in range(1,min(max(widths),m)+1):
        nxt=[0]*(m+1)
        for i in reversed(range(m)):
            row=table[i]
            if m-i<=w:
                nxt[i]=row[0]+nxt[i+1]
            else:
                nxt[i]=max(v+prev[i+t+1] for t,v in enumerate(row))
        prev=nxt
        if w in widths:
            check(prev[0]==cert['bounds'][str(w)]['relaxed_score'],'dual recurrence')
    for w in widths:
        v=cert['bounds'][str(w)]
        check(F(v['U'])==top.V-F(total-v['relaxed_score'],16**cert['n'])
              and (w<m or v['relaxed_score']==total),'dual check')
