"""Small tests of separate computation paths. No production experiment is launched."""
from base import *
from collections import Counter
from itertools import permutations,combinations
import unittest,tempfile,graph9 as g,shapes as sh,science9 as s,energy8 as e
from unittest.mock import patch
class GraphChecks(unittest.TestCase):
    def test_direct_rows_all_small(self):
        for n in (3,4,5):
            for x in range(1<<len(sh.edges(n))):
                a=g.adj(n,x)
                self.assertEqual(g.encode(a),x)
                self.assertEqual(g.widths(a),list(sh.profile(sh.lang(n,x))))
    def test_deletion_and_local(self):
        parents=[0]
        for n in range(2,6):
            q=g.extend_all(n,parents);parents=q['masks']
            if n<3:continue
            u=g.all_graphs(n)
            self.assertEqual(parents,u['accepted'])
            self.assertEqual(set(parents),set(sh.classes(n)))
            self.assertEqual(Counter(x.bit_count() for x in parents),Counter(sh.terms(n)))
            if n==4:good=set(parents)
            if n>=4:
                r=g.local(n,good)
                self.assertEqual(parents,r['accepted'])
                self.assertEqual(len(parents)+r['pruned'],1<<len(sh.edges(n)))
    def test_group_orders(self):
        for r in g.by_group(4,4)['orders']:
            code=sh.lang(4,g.encode(g.grouped(4,int(r['endpoints'],16))))
            peaks=[max(sh.profile([''.join(x[i] for i in p) for x in code])) for p in permutations(range(4))]
            self.assertEqual((r['best'],r['worst'],r['natural']),(min(peaks),max(peaks),peaks[0]))
    def test_disagreement_is_retained(self):
        with tempfile.TemporaryDirectory() as root:
            p=Path(root);g.run(p,True)
            data,issues=g.reduce(p,True)
            self.assertFalse(issues)
            old=sh.terms
            with patch.object(sh,'terms',lambda n:list(old(n))+[0]):
                _,issues=g.reduce(p,True)
                self.assertTrue(any(x['test']=='B coefficient' and x['key']=='0' for x in issues))
    def test_strata_shard_and_lexicographic_example(self):
        for n,k in P['graph']['conditioned']:
            c=next(x for x in P['cases'] if (x['n'],x['k'])==(n,k))
            b,d,_=e.data(c)
            for start in [0,c['U']//2,c['U']-17]:
                part=e.shard(b,d,n,6,e.engine(b,d,n,False),start,17)
                hist=Counter();best={}
                for j in range(start,start+17):
                    ids=e.position(len(d),6,j)
                    words=[d[i] for i in ids];v=sh.profile(b+words)
                    key=(sum(3 in x for x in words),sum(x.count(1)==4 for x in words))
                    val=(max(v),sum(v),ids);hist[key+val[:2]]+=1
                    best[key]=min(best.get(key,val),val)
                self.assertEqual(part['pooled'],[[*t,c] for t,c in sorted(hist.items())])
                self.assertEqual(part['witnesses'],[[*t,*v] for t,v in sorted(best.items())])
    def test_product_codecs(self):
        n,c=s.pair(3)
        self.assertEqual(Counter(''.join(map(e.chars,c['G']))),Counter(''.join(map(e.chars,c['U']))))
        for C in c.values():
            raw,rank,unrank,_=e.codec_bytes(C,n)
            self.assertEqual([rank(unrank(i)) for i in range(len(C))],list(range(len(C))))
            self.assertEqual(len(raw),12+4*n+32*(1+sum(sh.profile(C))))
    def test_graph_partition_record_corruption(self):
        with tempfile.TemporaryDirectory() as root:
            p=Path(root);g.run(p,True)
            f=p/'tasks/extend_4.json';t=get(f);t['body']['masks'].pop();put(f,t)
            with self.assertRaises(ValueError):g.reduce(p,True)
