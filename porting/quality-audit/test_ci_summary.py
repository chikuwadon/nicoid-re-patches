import copy
import unittest
from urllib.parse import parse_qs, urlsplit
from ci_summary import CODEQL, DEPENDENCIES, DEV, PRIVATE, items, live

SHA = 'b' * 40


class Api:
    def __init__(self):
        self.runs, self.jobs = [], {}
        for n, w in enumerate((PRIVATE, CODEQL), 1):
            self.add(n, w)

    def add(self, n, w):
        filename, names = DEV[w]
        r = dict(id=n, run_attempt=1, workflow_id=w, name=filename,
                 path='.github/workflows/'+filename, status='completed', conclusion='success',
                 html_url='https://github.com/example/actions/runs/'+str(n), event='push',
                 head_sha=SHA, head_branch='dev', run_number=n)
        self.runs.append(r)
        self.jobs[n, 1] = [dict(id=n*100+i, run_id=n, run_attempt=1, head_sha=SHA,
                         name=name, status='completed', conclusion='success')
                         for i, name in enumerate(names)]
        return r

    def __call__(self, url):
        addr = urlsplit(url)
        parts = addr.path.split('/')
        if addr.query:
            page = int(parse_qs(addr.query)['page'][0])
            if len(parts) == 2:
                key, rows = 'workflow_runs', self.runs
            else:
                key, rows = 'jobs', self.jobs[int(parts[2]), int(parts[4])]
            return {key: rows[100*(page-1):100*page], 'total_count': len(rows)}
        return next(r for r in self.runs if r['id'] == int(parts[2]))


class Status(unittest.TestCase):
    def test_live_scope(self):
        api = Api()
        self.assertTrue(live(api, SHA, False)['project_checks_verified'])
        self.assertFalse(live(api, SHA, False)['required_checks_verified'])
        self.assertFalse(live(api, SHA)['project_checks_verified'])
        api.add(3, DEPENDENCIES)
        self.assertTrue(live(api, SHA)['project_checks_verified'])
        api.jobs[3, 1] = []
        with self.assertRaisesRegex(ValueError, 'no job evidence'):
            live(api, SHA)
        api.runs.clear()
        self.assertEqual(live(api, SHA, False)['missing_workflows'], sorted((PRIVATE, CODEQL)))

    def test_pagination_latest_run_and_scope(self):
        api = Api()
        for i in range(3, 105):
            api.add(i, CODEQL)
        api.runs[1]['conclusion'] = 'failure'
        r = live(api, SHA, False)
        self.assertTrue(r['project_checks_verified'])
        self.assertEqual(r['runs'][-1]['id'], 104)
        for state, result in [('queued', None), ('in_progress', None), ('completed', 'failure'),
                              ('completed', 'cancelled'), ('completed', 'skipped')]:
            api.runs[-1].update(status=state, conclusion=result)
            self.assertFalse(live(api, SHA, False)['project_checks_verified'])

    def test_partial_attempt(self):
        api = Api()
        old = api.jobs[1, 1][0]
        api.runs[0]['run_attempt'] = 2
        new = dict(old, run_attempt=2, id=9999)
        api.jobs[1, 2] = [new]
        old['conclusion'] = 'failure'
        self.assertTrue(live(api, SHA, False)['project_checks_verified'])
        old['conclusion'] = 'success'
        for state in ['failure', 'skipped', 'cancelled']:
            new['conclusion'] = state
            self.assertFalse(live(api, SHA, False)['project_checks_verified'])
        api.jobs[1, 1].pop()
        self.assertTrue(live(api, SHA, False)['runs'][0]['missing_jobs'])

    def test_job_and_run_binding(self):
        for where, field, value in [('job', 'run_id', 22), ('job', 'run_attempt', 2),
                ('job', 'head_sha', 'x'), ('run', 'head_sha', 'x'), ('run', 'event', 'schedule'),
                ('run', 'head_branch', 'another'), ('run', 'path', 'substitute')]:
            api = Api()
            (api.runs[0] if where == 'run' else api.jobs[1, 1][0])[field] = value
            with self.subTest(field=field), self.assertRaises(ValueError):
                live(api, SHA, False)
        api = Api()
        api.jobs[1, 1].append(dict(api.jobs[1, 1][0], id=777))
        with self.assertRaisesRegex(ValueError, 'ambiguous job'):
            live(api, SHA, False)

    def test_denial_gap_and_changed_observation(self):
        def denied(_):
            raise PermissionError('403')
        with self.assertRaises(PermissionError):
            live(denied, SHA)
        with self.assertRaises(ValueError):
            items(lambda _: {'total_count': 101, 'jobs': []}, 'jobs', 'jobs')
        api = Api()
        def moving(url):
            result = copy.deepcopy(api(url))
            if '?' not in url:
                result['run_attempt'] += 1
            return result
        with self.assertRaisesRegex(ValueError, 'changed'):
            live(moving, SHA)


if __name__ == '__main__':
    unittest.main()
