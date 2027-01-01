import copy,json,sys,tempfile,unittest
from pathlib import Path
HERE=Path(__file__).resolve().parents[1]
sys.path.insert(0,str(HERE))
from reproduce import ROOT,ui_owner,JavaFamilies,previous

class Owners(unittest.TestCase):
    def setUp(self):
        self.original=ui_owner()
    def rejected(self, change, competing=()):
        data=copy.deepcopy(self.original.data);change(data)
        with tempfile.TemporaryDirectory() as d:
            p=Path(d)/'manifest.json';p.write_text(json.dumps(data))
            with self.assertRaises((ValueError,FileNotFoundError)):
                JavaFamilies(ROOT,p,parent=self.original.data['public_parent'],
                    accepted=self.original.data['accepted_candidate'],competing=competing).verify_historical_batches(
                    {'CommentSearch268.java','ShortsCard274.java'})
    def test_owner_inventory(self):
        self.assertEqual(len(self.original.sources),5)
        self.assertEqual(len(self.original.defs),16)
        self.assertEqual(len(self.original.classes),14)
    def test_hash_drift(self):
        self.rejected(lambda d:d['sources']['IconMotion265']['source'].__setitem__('sha256','0'*64))
    def test_duplicate_owner(self):
        self.rejected(lambda d:None, competing=['Le/e/a/IconMotion265;'])
    def test_missing_historical_batch(self):
        self.rejected(lambda d:d['historical_batches'].pop('v2.7.1-dev.5'))
    def test_changed_historical_batch(self):
        self.rejected(lambda d:d['historical_batches']['v2.7.1-dev.5'].pop())
    def test_wrong_alias(self):
        self.rejected(lambda d:d['synthetic_aliases'].__setitem__('Le/e/a/IconMotion265$2;','Le/e/a/ControlChrome270$Tip$0;'))
    def test_competing_donor(self):
        with tempfile.TemporaryDirectory() as d:
            p=Path(d);f=p/'e/e/a/IconMotion265.smali';f.parent.mkdir(parents=True);f.touch()
            with self.assertRaisesRegex(ValueError,'competing Smali donor'):
                self.original.verify_donors([p])
    def test_definition_drift(self):
        with tempfile.TemporaryDirectory() as d:
            p=Path(d);f=p/'e/e/a/AppBarMotion273.smali';f.parent.mkdir(parents=True);f.write_text('not the actual DEX')
            with self.assertRaises((ValueError,FileNotFoundError)):self.original.verify_final(p)
    def test_illicit_historical_source(self):
        self.rejected(lambda d:d['historical_security_sources'].__setitem__('v2.7.1-dev.5',['IconMotion265.java']))
    def test_trace_boundary(self):
        # No production program may contain the javac-only marker; a trace
        # must contain its exact reviewed bytes, never an arbitrary class.
        with tempfile.TemporaryDirectory() as d:
            root=Path(d)
            for name in self.original.classes:
                p=root/name;p.parent.mkdir(parents=True,exist_ok=True);p.touch()
            self.original.verify_classes(root)
            with self.assertRaisesRegex(ValueError,'missing='):
                self.original.verify_classes(root,trace=True)
            for name in self.original.trace_only:(root/name).touch()
            with self.assertRaisesRegex(ValueError,'unexpected='):
                self.original.verify_classes(root)
            with self.assertRaisesRegex(ValueError,'trace-only synthetic definition drift'):
                self.original.verify_classes(root,trace=True)
    def test_trace_owner_collision(self):
        self.rejected(lambda d:d['trace_only_classes'].__setitem__('e/e/a/IconMotion265$1.class','0'*64))
    def test_parent_mismatch(self):
        self.rejected(lambda d:d['public_parent'].__setitem__('sha256','0'*64))
if __name__=='__main__':unittest.main()
