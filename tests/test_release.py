"""Isolated engineering tests. No extension results are consumed or generated."""
import sys,unittest,tempfile,random,itertools,zipfile,os
from pathlib import Path
import run,energy8 as en,threshold8 as th,recheck
from base import *
from collections import Counter
from unittest.mock import patch
class Tests(unittest.TestCase):
    def test_source(self):
        self.assertEqual(len(release()),64)
        self.assertEqual(Counter(c['cohort'] for c in P['cases']),{'control':1,'extension':6,'replication':24,'stress':2})
        self.assertEqual(len({(x['n'],x['k']) for x in P['cases']}),33)
    def test_windows(self):
        dirs=list(ROOT.glob('*.bat'));self.assertEqual(len(dirs),12)
        for p in dirs:
            b=p.read_bytes();self.assertIn(b'pushd "%~dp0"',b);self.assertIn(b'exit /b %OW8_RC%',b)
            self.assertNotIn(b'\n',b.replace(b'\r\n',b''));self.assertNotIn(b'COMMAND',b)
    def test_index(self):
        for c in range(2,9):
            for q in range(c+1):
                for i,l in enumerate(itertools.combinations(range(c),q)):
                    self.assertEqual(en.position(c,q,i),list(l))
    def test_infeasible(self):
        self.assertEqual(list(en.groups([[1,2],[3,4]],3)),[])
    def test_small_reference(self):
        from fractions import Fraction
        with tempfile.TemporaryDirectory() as w:
            for z in [x for x in P['cases'] if x['cohort']=='replication' and x['U']<1500 and x['n']<=7]:
                B,D,G=en.data(z)
                x=en.solve(Path(w),z,chunk=13,progress=False)
                h=Counter()
                for chosen in itertools.combinations(D,z['m']):
                    a=recheck.profile(B+list(chosen));h[max(a),sum(a)]+=1
                self.assertEqual(h,{(i,j):c for i,j,c in x['U_fit']['joint']})
                self.assertEqual(x['U_fit']['intersection'],h[min(v[0] for v in h),min(v[1] for v in h)])
    def test_resume_after_interruption(self):
        z=next(z for z in P['cases'] if (z['n'],z['k'])==(3,5))
        with tempfile.TemporaryDirectory(prefix='check (1) ž ') as work:
            root=Path(work);p=root/'one';p.mkdir()
            with self.assertRaises(InterruptedError):en.solve(p,z,chunk=12,stop=3,progress=False)
            (p/'tasks/e3_5_U_36.json.pending').write_text('partial')
            archive(p,root/'a.zip')
            with zipfile.ZipFile(root/'a.zip') as bag:bag.extractall(root/'new')
            a=en.solve(root/'new/one',z,chunk=12,progress=False)
            b=en.solve(root/'fresh',z,chunk=12,progress=False)
            a['certificate'].pop('seconds',None);b['certificate'].pop('seconds',None)
            self.assertEqual(a,b)
            f=p/'tasks/e3_5_U_0.json';q=get(f);q['body']['count']+=1;put(f,q)
            with self.assertRaises(ValueError):en.solve(p,z,chunk=12,progress=False)
    def test_threshold(self):
        a=th.case(8,3,3);self.assertTrue(recheck.eta(a))
        self.assertEqual([(a['cases'][m-1]['lower'],a['cases'][m-1]['upper']) for m in [54,58]],[(9,9),(6,6)])
        self.assertEqual(a['summary']['t_bound_witness'],4)
    def test_nonmonotonicity(self):
        a=th.dp_case(4,2,3)['rows']
        self.assertEqual([a[x]['Wstar'] for x in [4,5,7]],[3,4,3])
    def test_known_witnesses(self):
        for n,k,t,words,width in [(4,7,10,'1537 1573 3715 3751 5137 5173 7315 7351',5),(5,9,12,'11177 17711 55711 71711 77111',7)]:
            B,D,_=en.data(next(z for z in P['cases'] if (z['n'],z['k'])==(n,k)))
            C=[en.chars(z) for z in B]+[en.chars(z) for z in D if (en.chars(z) in words.split())==(n==4)]
            self.assertEqual(len(C),1<<k);self.assertEqual(max(recheck.profile(C)),width)
    def test_capacity(self):
        with patch('run.host',return_value=dict(python='test',cpu='test',disk_free=5)):
            with self.assertRaises(ValueError):run.probe()
    def test_safe_missing(self):
        with tempfile.TemporaryDirectory() as w:
            with self.assertRaises(ValueError):run.resolve(Path(w),[])
    def test_lock(self):
        with tempfile.TemporaryDirectory() as w:
            p=Path(w)/'lock'
            with lock(p):
                with self.assertRaises(RuntimeError):
                    with lock(p):pass
            with lock(p):pass
    def test_guard(self):
        from bench import tasks
        with self.assertRaises(ValueError):tasks.construct(tasks.CBD2,32,[0,1000000,2500000],'none',2**64)
    def test_zip_mismatch(self):
        with tempfile.TemporaryDirectory() as w:
            x=Path(w);a=x/'sub';a.mkdir()
            put(a/'hello','hello');archive(a,x/'out.zip');put(a/'hello','other')
            with self.assertRaises(ValueError):verify_zip(x/'out.zip',a)

    def test_disjoint_families(self):
        from collect8 import design
        cases,etas,dps=design('FULL')
        self.assertEqual(len(set(map(tuple,etas))),76)
        self.assertEqual(sum(2**(e[0]-1)-1 for e in etas),52278)
        self.assertEqual(len(set(map(tuple,dps))),15)
        self.assertEqual(sum(50000 if c['cohort']=='stress' else c['U'] for c in cases),96091464)
        self.assertTrue(all(c['cohort'] in ('replication','control') for c in design('SMOKE')[0]))
    def test_partial_is_unpaired(self):
        row=dict(next(x for x in P['cases'] if (x['n'],x['k'])==(4,6)),cohort='stress')
        with tempfile.TemporaryDirectory() as z,patch.dict(P,stress_limit=23):
            f=Path(z)
            val=en.solve(f,row,chunk=12,progress=False)
            self.assertEqual(val['status'],'PARTIAL')
            self.assertEqual(val['U_fit']['count'],23)
            self.assertIsNone(val['delta'])
            en.bench_code(val,f,True)
            recheck.energy(val,f)
    def test_reference_denominator(self):
        with tempfile.TemporaryDirectory() as z:
            f=Path(z)
            table(f/'timings.csv',[dict(n=1,k=1,j=1,method=x,trial=1,ns=y) for x,y in [('T3',9),('REL120',4)]])
            table(f/'bounds.csv',[dict(T3_num=0,REL120_num=9)])
            self.assertEqual(recheck.rel(f),dict(Q=None,speed='9/4',eligible=0))
    def test_corruption_of_commit(self):
        with tempfile.TemporaryDirectory() as z,patch('run.W',Path(z)):
            p=run.create('SMOKE')
            cached(p,'demo',lambda:17)
            run.active(p)
            (p/'tasks/demo.json').write_bytes(b'{}')
            with self.assertRaisesRegex(ValueError,'Committed task has changed'):run.active(p)
    def test_torn_tail(self):
        with tempfile.TemporaryDirectory() as z:
            p=Path(z);event(p,'one')
            with (p/'events.jsonl').open('ab') as fp:fp.write(b'{"broken":')
            event(p,'two')
            self.assertEqual([json.loads(x)['event'] for x in (p/'events.jsonl').read_bytes().splitlines()],['one','two'])
            self.assertTrue(list(p.glob('interrupted_*.log')))
