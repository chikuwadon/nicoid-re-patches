"""Fail-closed ownership contracts for pinned generated overlays and nested fragments."""
import copy,json,sys,tempfile,unittest
from pathlib import Path
HERE=Path(__file__).resolve().parents[1];sys.path.insert(0,str(HERE))
from reproduce import ROOT,owners
from java_families import JavaFamilies
from java_fragments import JavaFragments

class OwnershipTests(unittest.TestCase):
    def load(self,name):
        return json.loads((HERE/name).read_text())
    def reject(self,name,mutate,cls=JavaFamilies):
        d=self.load(name);mutate(d)
        with tempfile.TemporaryDirectory() as t:
            p=Path(t)/'owner.json';p.write_text(json.dumps(d))
            with self.assertRaises(ValueError):
                cls(ROOT,p,parent=d['public_parent'],accepted=d['accepted_candidate'])
    def test_actual_manifests(self):
        ui,groups,leaves=owners()
        self.assertEqual([len(g.defs) for g in groups],[26,35,53,7,4])
        self.assertEqual(len(groups[-3].patches),1)
        self.assertEqual(len(groups[-2].patches),2)
        self.assertEqual(len(groups[-2].supplemental_classes),3)
        self.assertEqual(len(groups[-1].shells),3)
    def test_outside_family_patch(self):
        def mutate(d):d['generated_patches']['Le/e/a/RuntimeLogic274;']=next(iter(d['generated_patches'].values()))
        self.reject('bookmark-ownership.json',mutate)
    def test_bad_patch_hash(self):
        def mutate(d):next(iter(d['generated_patches'].values()))['patch']['sha256']='0'*64
        self.reject('comment-ui-ownership.json',mutate)
    def test_unreviewed_patch_kind(self):
        def mutate(d):next(iter(d['generated_patches'].values()))['kind']='unreviewed'
        self.reject('bookmark-ownership.json',mutate)
    def test_register_normalization_needs_independent_proof(self):
        self.reject('bookmark-ownership.json',lambda d:next(iter(d['generated_patches'].values())).pop('proof'))
    def test_bad_register_proof_hash(self):
        self.reject('bookmark-ownership.json',lambda d:next(iter(d['generated_patches'].values()))['proof'].update(sha256='0'*64))
    def test_supplemental_cannot_be_program(self):
        self.reject('comment-ui-ownership.json',lambda d:d['supplemental_classes'].append(d['program_classes'][0]))
    def test_supplemental_source_hash(self):
        self.reject('comment-ui-ownership.json',lambda d:d['supplemental_sources'][0].update(sha256='0'*64))
    def test_fragment_shell_drift(self):
        self.reject('data-fragments.json',lambda d:d['shell_classes'].pop(),JavaFragments)
    def test_fragment_requires_nested_type(self):
        def mutate(d):d['definitions']['Le/e/a/ModernShorts;']=next(iter(d['definitions'].values()))
        self.reject('data-fragments.json',mutate,JavaFragments)
    def test_fragment_synthetic_flag_scope(self):
        def mutate(d):d['definitions']['Le/e/a/CatalogReorder98$Item;']['synthetic_constructor']='(Le/e/a/ModernShorts$Feed;)V'
        self.reject('data-fragments.json',mutate,JavaFragments)
    def test_fragment_debug_normalization_strict(self):
        a='.method x()V\n    .line 7\n    return-void\n.end method\n'
        b=a.replace('.line 7','.line 9')
        self.assertEqual(JavaFragments.non_debug(a),JavaFragments.non_debug(b))
        c=b.replace('return-void','return v0')
        self.assertNotEqual(JavaFragments.non_debug(a),JavaFragments.non_debug(c))
        self.assertNotEqual(JavaFragments.non_debug(a),JavaFragments.non_debug(a.replace('.method x','.method private x')))

if __name__=='__main__':unittest.main()
