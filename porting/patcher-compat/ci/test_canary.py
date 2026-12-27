import json
import tempfile
import unittest
from pathlib import Path
from unittest.mock import patch
from zipfile import ZipFile
import canary as c
from candidate_pin import pin


class MatrixTests(unittest.TestCase):
    def test_future_candidate_identity_cannot_be_skipped(self):
        with tempfile.TemporaryDirectory() as tmp:
            r=Path(tmp); h='b'*64
            self.assertEqual(pin(r,'2.6.4-dev.21'),'')
            self.assertEqual(pin(r,'2.7.0'),'')
            with self.assertRaises(ValueError): pin(r,'2.7.0-dev.2')
            (r/'candidate.json').write_text(json.dumps({'mpp':h}))
            self.assertEqual(pin(r,'2.6.5-rc.1'),h)
            (r/'candidate.sha256').write_text(h+'  patches-2.7.0-dev.2.mpp')
            self.assertEqual(pin(r,'2.7.0-dev.2'),h)
            (r/'candidate.sha256').write_text('c'*64)
            with self.assertRaises(ValueError): pin(r,'2.7.0-dev.2')

    def test_fixed_inputs(self):
        self.assertEqual(set(c.PINS), {'2.5.0','2.8.2','2.9.0','2.9.1','2.9.2-dev.3'})
        for engine, (desktop, digest) in c.PINS.items():
            c.version(engine); c.version(desktop); c.digest(digest)

    def test_channels_select_published_not_history(self):
        def rel(v, t, pre=True, draft=False):
            return {'tag_name': 'v'+v, 'published_at': t, 'prerelease': pre, 'draft': draft}
        stable = rel('2.9.1','2026-12-20',False)
        rows = [rel('2.9.3-dev.4','2026-12-30',True,True), rel('2.9.1-dev.2','2026-12-29'),
                rel('2.9.2-dev.2','2026-12-23'), rel('2.9.2-dev.3','2026-12-24')]
        with patch.object(c, 'metadata', side_effect=[stable,rows]): self.assertEqual(c.channels(c.PATCH), [stable,rows[-1]])
        with patch.object(c, 'metadata', side_effect=[stable,[stable]]): self.assertEqual(c.channels(c.PATCH), [stable])

    def test_current_targets_follow_official_channels(self):
        def release(v, pre=False, draft=False):
            return dict(tag_name='v'+v, published_at='2026-12-25', prerelease=pre, draft=draft)
        for stable, previous, preview in [('2.9.1','2.9.0','2.9.2-dev.3'), ('2.10.1','2.10.0','2.11.0-dev.1')]:
            rows=[release('2.5.0'),release(stable),release(previous),release(preview,True),release('9.0.0',draft=True)]
            with patch.object(c,'channels',return_value=[release(stable),release(preview,True)]), patch.object(c,'metadata',return_value=rows):
                self.assertEqual(c.current_targets(),[stable,previous,preview])
        with patch.object(c,'channels',return_value=[release('2.9.1')]), patch.object(c,'metadata',return_value=[]):
            with self.assertRaisesRegex(ValueError,'UNTESTED'): c.current_targets()

    def test_untrusted_inputs(self):
        for bad in ('2.0.0;date','/tmp/2.0.0','1.0','v2.5.0','../../escape','01.0.0'):
            with self.subTest(bad=bad), self.assertRaises(ValueError): c.version(bad)
        url = 'https://github.com/MorpheApp/morphe-desktop/releases/download/v2.5.0/example.jar'
        a = dict(name='example.jar', state='uploaded', browser_download_url=url, digest='sha256:'+'a'*64)
        r = dict(tag_name='v2.5.0',assets=[a])
        self.assertEqual(c.asset(r,c.DESK,'example.jar'), (url,'a'*64))
        for k,v in [('digest',None),('digest','sha1:'+'0'*40),('browser_download_url','https://other.com/a'),('state','open')]:
            with self.subTest(k=k), self.assertRaises(ValueError): c.asset(dict(r,assets=[dict(a,**{k:v})]),c.DESK,'example.jar')
        with self.assertRaises(ValueError): c.asset(dict(r,assets=[a,a]),c.DESK,'example.jar')

    def test_cache_metadata_and_digest(self):
        with tempfile.TemporaryDirectory() as tmp:
            p=Path(tmp)/'x.jar'
            with ZipFile(p,'w') as z:
                z.writestr('app/morphe/patcher/version.properties','version=2.9.2-dev.3\r\n')
                z.writestr('META-INF/MANIFEST.MF','Version: 2.6.4\r\nPatcher-Version: 2.5.0\r\n')
            self.assertEqual(c.host_version(p),'2.9.2-dev.3')
            self.assertEqual(c.manifest(p),('2.6.4','2.5.0'))
            with patch.object(c.subprocess,'run',side_effect=AssertionError('network must not run')):
                self.assertEqual(c.fetch(p.parent,p.name,'url',c.sha(p),10000),p)
                with self.assertRaises(ValueError): c.fetch(p.parent,p.name,'url','b'*64,10000)
                with self.assertRaises(ValueError): c.fetch(p.parent,'../file','url',c.sha(p),10000)
            with ZipFile(p,'w') as z:
                z.writestr('app/morphe/patcher/version.properties','version=1.0.0\nversion=1.0.1\n')
                z.writestr('META-INF/MANIFEST.MF','Version: 2.6.4\nVersion: 2.1.0\n')
            with self.assertRaises(ValueError): c.host_version(p)
            with self.assertRaises(ValueError): c.manifest(p)

    def test_witness_only_exact_complete_tuple(self):
        m='a'*64; e=c.PIN_STABLE
        with tempfile.TemporaryDirectory() as tmp:
            p=Path(tmp)/'witness.json'
            self.assertFalse(c.witnessed(p,m,[e]))
            row=dict(stock_apply='pass',applied_sha256='a'*64,host_jar_sha256=c.PINS[e][1])
            obj=dict(mpp_sha256=m,stock_sha256=c.STOCK,hosts={e:row})
            p.write_text(json.dumps(obj)); self.assertTrue(c.witnessed(p,m,[e]))
            self.assertFalse(c.witnessed(p,'b'*64,[e])); self.assertFalse(c.witnessed(p,m,[e,'3.0.0']))
            for k in row:
                p.write_text(json.dumps(dict(obj,hosts={e:dict(row,**{k:'unknown'})})))
                self.assertFalse(c.witnessed(p,m,[e]))

    def test_absent_new_engine_never_alias(self):
        with tempfile.TemporaryDirectory() as tmp, patch.object(c,'channels',return_value=[]):
            with self.assertRaisesRegex(ValueError,'UNTESTED'): c.hosts(Path(tmp),['3.0.0'])


if __name__=='__main__': unittest.main()
