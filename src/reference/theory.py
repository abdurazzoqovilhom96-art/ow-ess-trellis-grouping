import bench,study,backwards,solver,time,hashlib,struct,json,csv
from bench import check,P,save,load
from experiments import write
from shells import cached
from direct import get_profile
from math import comb
def read(out,name):
    with (out/(name+'.csv')).open(encoding='utf-8-sig',newline='') as f:return list(csv.DictReader(f))
