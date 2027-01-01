"""Review the additional and successor owner boundaries without an extra build."""
import json,sys,tempfile,unittest
from pathlib import Path
from zipfile import ZipFile
HERE=Path(__file__).resolve().parents[1];sys.path.insert(0,str(HERE))
from reproduce import ROOT,owners
from java_families import JavaFamilies
from java_fragments import JavaFragments
from runtime_leaves import RuntimeLeafSequence
sys.path.insert(0,str(ROOT/'.github/scripts'))
from verify_shorts_factories import SOURCE,POSITIONS,validate,source
class Tests(unittest.TestCase):
    def test_current(self):
        _,groups,seq,old,new=owners()
        self.assertEqual([len(g.defs) for g in groups],[26,35,53,7,14,4,1])
        self.assertEqual((len(old.defs),len(new.defs),len(seq.additions)),(32,16,6))
        self.assertEqual(sum(sum(map(len,s.data['methods'].values())) for s in seq.stages),26)
        self.assertEqual(set(groups[3].patches),{'Le/e/a/CommentSearchUi268$State;'})
        self.assertEqual(groups[3].patches['Le/e/a/CommentSearchUi268$State;']['kind'],'register-or-debug-normalization')
        self.assertEqual(groups[-1].patches['Le/e/a/SelectionSurface263;']['kind'],'historical-overlay-chain')
    def reject(self,filename,cls,edit):
        d=json.loads((HERE/(filename+'.json')).read_text());edit(d)
        with tempfile.TemporaryDirectory() as t:
            p=Path(t)/'m.json';p.write_text(json.dumps(d))
            with self.assertRaises(ValueError):cls(ROOT,p,parent=d['public_parent'],accepted=d['accepted_candidate'])
    def test_debug_scope(self):self.reject('comment-ui-ownership',JavaFamilies,lambda d:d.update(source_debug=True))
    def test_chain_scope(self):self.reject('selection-surface-ownership',JavaFamilies,lambda d:d.update(source_debug=False))
    def test_chain_missing_proof(self):self.reject('selection-surface-ownership',JavaFamilies,lambda d:d['generated_patches']['Le/e/a/SelectionSurface263;'].pop('proof'))
    def test_invalid_glyph_proof(self):self.reject('shorts-adapters',JavaFragments,lambda d:d['adapter_proof'].update(sha256='0'*64))
    def test_missing_predecessor(self):
        _,_,seq,_,_=owners()
        with self.assertRaises(ValueError):RuntimeLeafSequence((*seq.stages[:-2],seq.stages[-1]))
    def test_factory_extraction(self):
        raw=(ROOT/SOURCE).read_text()
        rows=[[SOURCE,str(l),str(c),str(l),str(c)] for l,c in POSITIONS]
        self.assertEqual(validate(rows,raw),16)
        for bad in (rows[:-1],rows+[rows[0]],[[SOURCE,'1','1','1','1']]+rows[1:]):
            with self.assertRaises(ValueError):validate(bad,raw)
        with tempfile.TemporaryDirectory() as t:
            db=Path(t)
            with ZipFile(db/'src.zip','w') as z:z.write(ROOT/SOURCE,SOURCE)
            self.assertEqual(source(ROOT,db,HERE/'shorts-browser-callbacks.json'),raw)
            with ZipFile(db/'src.zip','w') as z:z.writestr(SOURCE,'wrong')
            with self.assertRaises(ValueError):source(ROOT,db,HERE/'shorts-browser-callbacks.json')
if __name__=='__main__':unittest.main()
