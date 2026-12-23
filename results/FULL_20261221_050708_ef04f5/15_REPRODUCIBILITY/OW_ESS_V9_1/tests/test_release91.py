"""Regression checks on temporary fixtures only. No FULL calculation is started."""
import tempfile
import unittest
from copy import deepcopy
from pathlib import Path
from unittest.mock import patch

import run
import collect8
import science9
from base import P, put, sha


class ExportRecovery(unittest.TestCase):
    def setUp(self):
        tmp = tempfile.TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        top = Path(tmp.name)
        dirs = patch.multiple(run, W=top/'work', D=top/'results', X=top/'exports')
        dirs.start()
        self.addCleanup(dirs.stop)
        self.job = run.W/'FULL_20260102'
        self.job.mkdir(parents=True)
        (run.W/'SMOKE_20260101').mkdir()
        self.dest = run.D/self.job.name
        put(self.dest/'sample', 'archive test')
        self.z, self.d = run.archive_files(self.dest)

    def test_resume_export_without_new_measurements(self):
        self.assertEqual(run.resume_target([]), self.job)
        with patch.object(run, 'verify_result') as verify, patch.object(run, 'run_core') as core:
            run.main(['resume'])
            verify.assert_called_once_with(self.dest)
            core.assert_not_called()
        run.verify_archive(self.dest)
        with self.assertRaisesRegex(ValueError, 'Latest FULL'):
            run.resume_target([])

    def test_verify_rejects_incomplete_export(self):
        with patch.object(run, 'verify_result'):
            with self.assertRaisesRegex(ValueError, 'Incomplete export'):
                run.main(['verify'])
            run.export_result(self.dest)
            self.d.unlink()
            with self.assertRaisesRegex(ValueError, 'Incomplete export'):
                run.main(['verify'])

    def test_restore_either_missing_file(self):
        run.export_result(self.dest)
        digest, record = sha(self.z), self.d.read_bytes()
        self.d.unlink()
        run.export_result(self.dest)
        self.assertEqual(self.d.read_bytes(), record)
        self.z.unlink()
        run.export_result(self.dest)
        self.assertEqual(sha(self.z), digest)

    def test_conflicting_evidence_preserved(self):
        run.export_result(self.dest)
        put(self.d, sha(self.z)+'  other.zip')
        original = self.d.read_bytes()
        with self.assertRaisesRegex(ValueError, 'filename mismatch'):
            run.export_result(self.dest)
        self.z.unlink()
        with self.assertRaisesRegex(ValueError, 'Original checksum differs'):
            run.export_result(self.dest)
        self.assertFalse(self.z.exists())
        self.assertEqual(self.d.read_bytes(), original)

    def test_unexpected_member_rejected(self):
        run.export_result(self.dest)
        put(self.dest/'extra.pending', 'unexpected')
        with self.assertRaisesRegex(ValueError, 'listing mismatch'):
            run.verify_archive(self.dest)


class MeasurementChecks(unittest.TestCase):
    def setUp(self):
        self.case = dict(n=4, k=3, G_fit=dict(profile=[2]*3), U_fit=dict(profile=[2]*3))
        self.code = dict(
            storage=[dict(n=4, k=3, family=f, words=8, file=f'4_3_{f}.bin', bytes=252) for f in 'GU'],
            timings=[dict(n=4, k=3, family=f, words=256, trial=t, order=j, warmup=int(t<=0),
                          build_ns=3, rank_ns=4, unrank_ns=5, wall_ns=12)
                     for t in range(1-P['warmups'], 4)
                     for j, f in enumerate('GU' if t%2==0 else 'UG')])
        collect8.check_trials(self.case, self.code, 'SMOKE')

    def test_reject_duplicate_measurement(self):
        ts = self.code['timings']
        ts.append(ts[-1].copy())
        with self.assertRaisesRegex(ValueError, 'duplicate'):
            collect8.paired(ts)
        with self.assertRaisesRegex(ValueError, 'duplicate'):
            collect8.check_trials(self.case, self.code, 'SMOKE')

    def test_reject_missing_observation_or_storage(self):
        for group in ('timings','storage'):
            code = deepcopy(self.code)
            code[group].pop()
            with self.subTest(group=group), self.assertRaisesRegex(ValueError, 'missing'):
                collect8.check_trials(self.case, code, 'SMOKE')

    def test_reject_invalid_metadata(self):
        for field in ('warmup','wall_ns','order','words','n'):
            code = deepcopy(self.code)
            code['timings'][-1][field] += 1
            with self.subTest(field=field), self.assertRaises(ValueError):
                collect8.check_trials(self.case, code, 'SMOKE')


class CrossChecks(unittest.TestCase):
    def test_planned_overlap(self):
        rows = [x for x in P['cases'] if x['T']==2 and 3<=x['n']<=17]
        smoke = [x for x in rows if x['n']<=6 and [x['n'],x['k']] in P['smoke']]
        self.assertEqual(len(rows), 14)
        self.assertEqual(len(smoke), 1)

    def test_each_mismatch_reported(self):
        row = dict(n=4, m=3, K=8, N_observed=8, G_codes=2, W_G=2, W_U=2)
        case = dict(n=4, k=3, m=3, T=2, G_fit=dict(count=2, score=[2]),
                    U_fit=dict(score=[2], joint=[[2,5,8]], exact=True))
        for field in (None,'N_observed','G_codes','W_G','W_U'):
            test = row.copy()
            if field:
                test[field] += 1
            issues = []
            out = science9.crosscheck({'coefficients':[test]}, {'allcases':[case]}, issues)
            self.assertEqual(out[0]['agreement'], field is None)
            self.assertEqual(len(issues), int(field is not None))
