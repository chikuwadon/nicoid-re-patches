"""Exercise the production baseline/recipe and reject unsafe fallbacks without a network."""
import hashlib
import os
import shutil
import runpy
import json
from pathlib import Path
import tempfile
import unittest
from unittest.mock import patch

import published_base as b

V = '2.6.6-dev.1'
DATA = b'fixture public parent'
RESULT = b'fixture source-derived candidate'
H = lambda data: hashlib.sha256(data).hexdigest()


class Contract(unittest.TestCase):
    def setUp(self):
        tmp = tempfile.TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        self.root = Path(tmp.name)
        self.cache = self.root/'inputs'
        self.rev = self.root/'porting/revisions'/('v'+V)
        self.rev.mkdir(parents=True)
        (self.root/'gradle.properties').write_text('version = '+V+'\n')
        for name in b.SCRIPTS:
            (self.rev/name).write_text('# fixture\n')
        self.info = {'public_parent': {'version': b.VERSION, 'sha256': H(DATA)}, 'mpp': H(RESULT)}
        self.save()
        pin = patch.multiple(b, SIZE=len(DATA), SHA=H(DATA))
        pin.start()
        self.addCleanup(pin.stop)

    def save(self):
        (self.rev/'candidate.json').write_text(json.dumps(self.info))

    def curl(self, args, **kwargs):
        self.assertEqual(args[-1], b.URL)
        self.assertIn('--disable', args)
        self.assertEqual(args[args.index('--proto-redir')+1], '=https')
        Path(args[args.index('-o')+1]).write_bytes(DATA)

    def test_input_download_reuse_and_tamper(self):
        with patch.object(b.subprocess,'run',side_effect=self.curl) as mock:
            path=b.get_base(self.cache)
            self.assertEqual(b.get_base(self.cache), path)
            self.assertEqual(mock.call_count, 1)
            for wrong in (b'x'*len(DATA), DATA[:-1], DATA+b'x'):
                path.write_bytes(wrong)
                with self.assertRaises(ValueError): b.get_base(self.cache)
            path.unlink()
            broken=self.root/'missing'
            path.symlink_to(broken)
            with self.assertRaises(ValueError): b.get_base(self.cache)
            self.assertEqual(mock.call_count, 1)

    def test_bad_download_never_staged(self):
        def wrong(args, **kwargs):
            self.curl(args, **kwargs)
            Path(args[args.index('-o')+1]).write_bytes(b'x'*len(DATA))
        with patch.object(b.subprocess,'run',side_effect=wrong), self.assertRaises(ValueError):
            b.get_base(self.cache)
        self.assertEqual(list(self.cache.iterdir()), [])

    def test_recipe_must_match(self):
        self.assertEqual(b.recipe(self.root,V), (self.rev, H(RESULT)))
        for v in ('../x','2.6.6','2.6.5-dev.19','2.6.6-dev.0','2.6.6-dev.01','2.6.6-dev.2'):
            with self.assertRaises(ValueError): b.recipe(self.root,v)
        self.info['public_parent']['version']='2.6.4'
        self.save()
        with self.assertRaises(ValueError): b.recipe(self.root,V)
        self.info['public_parent']['version']=b.VERSION
        self.save()
        (self.rev/'candidate.sha256').write_text('0'*64+'\n')
        with self.assertRaises((ValueError,RuntimeError)): b.recipe(self.root,V)
        (self.rev/'candidate.sha256').unlink()
        for name in b.SCRIPTS:
            (self.rev/name).unlink()
            with self.assertRaises(ValueError): b.recipe(self.root,V)
            (self.rev/name).touch()

    def exercise(self, failure=None, bad_result=False):
        self.cache.mkdir()
        (self.cache/b.NAME).write_bytes(DATA)
        calls = []
        out=self.root/'libs'/('patches-'+V+'.mpp')
        def fake(cmd, **kwargs):
            args=list(map(str, cmd))
            name=Path(args[2] if args[0]!='bash' else args[1]).name
            calls.append(name)
            if name==failure: raise RuntimeError('fixture failure')
            if name=='reproduce.py':
                self.assertEqual(Path(args[args.index('--base')+1]).read_bytes(), DATA)
                Path(args[args.index('--output')+1]).write_bytes(b'wrong' if bad_result else RESULT)
            if name=='test_maven_runtime.py' and failure=='mutate':
                (self.cache/b.NAME).write_bytes(b'changed')
        with patch.object(b.subprocess,'run',side_effect=fake):
            if failure or bad_result:
                with self.assertRaises((RuntimeError,ValueError)): b.build(self.root,self.cache,V,out)
                self.assertFalse(out.exists())
            else:
                b.build(self.root,self.cache,V,out)
                self.assertEqual(out.read_bytes(), RESULT)
                self.assertEqual(calls,['reproduce.py','verify_android_mpp.py','test_mpp_archive_checks.py',
                                        'verify_aggregate.py','test_current.sh','test_canary.py',
                                        'test_maven_runtime.py','test_current_eligible.py'])
                with self.assertRaises(ValueError): b.build(self.root,self.cache,V,out)

    def test_one_cumulative_recipe_all_gates(self): self.exercise()
    def test_bad_recipe_digest(self): self.exercise(bad_result=True)
    def test_failed_gate_no_output(self): self.exercise(failure='test_current.sh')
    def test_changed_parent_no_output(self): self.exercise(failure='mutate')


class ParallelContract(unittest.TestCase):
    def test_shared_job_joins_both_tools_and_removes_failed_output(self):
        # Use real child processes and a rendezvous, not a timing threshold.
        with tempfile.TemporaryDirectory() as t:
            root=Path(t)
            scripts=root/'.github/scripts'
            scripts.mkdir(parents=True)
            for f in ('build-canonical-parallel.py','build-private-parallel.py'):
                shutil.copyfile(b.ROOT/'.github/scripts'/f, scripts/f)
            job=runpy.run_path(str(scripts/'build-canonical-parallel.py'))['run']
            (root/'gradle.properties').write_text('version = '+V+'\n')
            helpers=root/'porting/patcher-compat/ci'
            helpers.mkdir(parents=True)
            jdk=root/'jdk'
            (jdk/'bin').mkdir(parents=True)
            (jdk/'bin/java').touch()
            out=root/'patches/build/libs'/('patches-'+V+'.mpp')
            out.parent.mkdir(parents=True)
            gradle=root/'gradlew'
            gradle.write_text('#!/bin/sh\nset -eu\n'
                              'test "$1" = :patches:compileJava; test "$2" = :patches:compileKotlin\n'
                              'touch gradle-started; i=0; while ! test -f candidate-finished; do '
                              'i=$((i+1)); test "$i" -lt 50; sleep .05; done\n'
                              'test ! -e should-fail\n')
            gradle.chmod(0o755)
            script=helpers/'published_base.py'
            script.write_text("from pathlib import Path\nimport os,sys,time\n"
                              "assert os.environ['JAVA_HOME']==str(Path('jdk').resolve())\n"
                              "assert sys.argv[1:3]==['--candidate','"+V+"']\n"
                              "for _ in range(50):\n"
                              " if Path('gradle-started').is_file(): break\n"
                              " time.sleep(.05)\n"
                              "else: raise ValueError('Gradle was not concurrent')\n"
                              "Path('"+str(out)+"').write_bytes(b'fixture')\n"
                              "Path('candidate-finished').touch()\n")
            with patch.dict(os.environ, JAVA_HOME_21_X64=str(jdk),RUNNER_TEMP=t):
                job(V)
                self.assertEqual(out.read_bytes(),b'fixture')
                for path in (out,root/'candidate-finished',root/'gradle-started'): path.unlink()
                (root/'should-fail').touch()
                with self.assertRaises(RuntimeError): job(V)
                self.assertFalse(out.exists())
                self.assertTrue((root/'candidate-finished').is_file())
                for bad in ('2.6.5','2.6.6-dev.0','2.6.6-dev.2'):
                    with self.assertRaises(ValueError): job(bad)


if __name__=='__main__':
    unittest.main()
