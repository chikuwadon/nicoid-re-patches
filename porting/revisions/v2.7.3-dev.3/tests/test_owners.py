import copy,json,sys,tempfile,unittest
from pathlib import Path
HERE=Path(__file__).resolve().parents[1]
sys.path.insert(0,str(HERE))
from reproduce import ROOT,owners,JavaFamilies,RuntimeLeaves
class Owners(unittest.TestCase):
    def setUp(self):
        self.old,self.groups,self.leaves=owners()
    def test_actual_scope(self):
        self.assertEqual([len(g.defs) for g in self.groups],[26,35])
        self.assertEqual(sum(len(g.sources) for g in self.groups),3)
        self.assertEqual(len(self.leaves.replacements),3)
        self.assertEqual(sum(len(x) for x in self.leaves.data['methods'].values()),5)
    def reject_group(self,change):
        data=copy.deepcopy(self.groups[0].data);change(data)
        with tempfile.TemporaryDirectory() as t:
            p=Path(t)/'manifest.json';p.write_text(json.dumps(data))
            with self.assertRaises(ValueError):
                JavaFamilies(ROOT,p,parent=data['public_parent'],accepted=data['accepted_candidate'])
    def test_source_edits_missing(self):
        self.reject_group(lambda d:d['sources']['NgWidgets269']['edits'].pop())
    def test_source_edits_wrong_anchor(self):
        self.reject_group(lambda d:d['sources']['NgWidgets269']['edits'][0].__setitem__('before','not an actual anchor'))
    def test_wrong_trace_class(self):
        self.reject_group(lambda d:d['trace_only_classes'].__setitem__('e/e/a/NgWidgets269$1.class','0'*64))
    def reject_leaf(self,change,competing=()):
        data=copy.deepcopy(self.leaves.data);change(data)
        with tempfile.TemporaryDirectory() as t:
            p=Path(t)/'manifest.json';p.write_text(json.dumps(data))
            with self.assertRaises(ValueError):
                RuntimeLeaves(ROOT,p,parent=data['public_parent'],accepted=data['accepted_candidate'],competing=competing)
    def test_competing_leaf(self):
        self.reject_leaf(lambda d:None,competing=self.leaves.additions)
    def test_wrong_bridge_hash(self):
        self.reject_leaf(lambda d:d['methods']['Le/e/a/PlaylistCatalogD2;']['wraps(IIII)Z'].__setitem__('bridge','not bytecode'))
    def test_wrong_registry(self):
        self.reject_leaf(lambda d:d['new_registration'].clear())
    def test_source_drift(self):
        self.reject_leaf(lambda d:d['source'].__setitem__('sha256','0'*64))
if __name__=='__main__':unittest.main()
