"""Enumeration with sparse changes to actual residual bit sets. No predictions in search."""
from bench import P,check,save,load,utc
from experiments import write
from direct import layer,get_profile,all_l
from itertools import combinations,islice
from collections import Counter,defaultdict
from math import comb
from time import perf_counter
import hashlib,json
def cached(path,compute):
    if path.exists():
        v=load(path)
        check(hashlib.sha256(json.dumps(v['body'],sort_keys=True).encode()).hexdigest()==v['sha256'],'checkpoint changed '+str(path))
        return v['body']
    result=compute()
    save(path,dict(body=result,sha256=hashlib.sha256(json.dumps(result,sort_keys=True).encode()).hexdigest()))
    return result
