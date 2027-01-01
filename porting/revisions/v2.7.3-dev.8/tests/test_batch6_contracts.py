"""New explicit owner/ABI and no reserved scope migration contracts."""
import json,sys,tempfile,unittest
from pathlib import Path
from zipfile import ZipFile
HERE=Path(__file__).resolve().parents[1];sys.path.insert(0,str(HERE))
from reproduce import ROOT,owners
from java_fragments import JavaFragments
from list_callback_owner import ListCallbackOwner,RESERVED
from runtime_leaves import RuntimeLeafSequence
sys.path.insert(0,str(ROOT/'.github/scripts'))
from verify_list_factories import SOURCE,POSITIONS,validate,source
class Tests(unittest.TestCase):
    def test_current(self):
        ui,groups,seq,old,new,lists=owners()
        self.assertEqual([len(g.defs) for g in groups],[26,35,53,7,16,4,1])
        self.assertEqual((len(old.defs),len(new.defs),len(lists.defs),len(seq.additions)),(32,16,25,7))
        self.assertEqual(sum(sum(map(len,s.data['methods'].values())) for s in seq.stages),35)
        self.assertTrue({'Le/e/a/SelectionD4$Mark;','Le/e/a/PlaylistCatalogD2$Tail;'}<=groups[4].defs.keys())
        stage=seq.stages[-1]
        self.assertEqual(stage.replacements,{'Le/e/a/ShortsBrowser;','Le/e/a/ShortsBrowser$OrderRow;'})
        scope=set(ui.defs)|{t for g in groups for t in g.defs}|seq.additions|seq.replacements|set(old.defs)|set(new.defs)|set(lists.defs)
        self.assertFalse(any(v in n for v in RESERVED for n in scope))
        self.assertFalse(any(v in stage.source.read_text() for v in RESERVED))
    def reject(self,filename,cls,edit):
        d=json.loads((HERE/(filename+'.json')).read_text());edit(d)
        with tempfile.TemporaryDirectory() as t:
            p=Path(t)/'m.json';p.write_text(json.dumps(d))
            with self.assertRaises(ValueError):cls(ROOT,p,parent=d['public_parent'],accepted=d['accepted_candidate'])
    def test_new_fragment_proof(self):self.reject('data-fragments',JavaFragments,lambda d:d['adapter_proof'].update(sha256='0'*64))
    def test_reserved_target(self):self.reject('list-callbacks',ListCallbackOwner,lambda d:next(iter(d['definitions'].values()))['binding'].update(target='Le/e/a/MiniSession225;->reserved()V'))
    def test_unknown_scope(self):self.reject('list-callbacks',ListCallbackOwner,lambda d:d['definitions'].pop(next(iter(d['definitions']))))
    def test_missing_predecessor(self):
        _,_,seq,_,_,_=owners()
        with self.assertRaises(ValueError):RuntimeLeafSequence((*seq.stages[:1],seq.stages[-1]))
    def test_factory_extraction(self):
        raw=(ROOT/SOURCE).read_text();rows=[[SOURCE,str(l),str(c),str(l),str(c)] for l,c in POSITIONS]
        self.assertEqual(validate(rows,raw),25)
        for bad in (rows[:-1],rows+[rows[0]],[[SOURCE,'1','1','1','1']]+rows[1:]):
            with self.assertRaises(ValueError):validate(bad,raw)
        with tempfile.TemporaryDirectory() as t:
            db=Path(t)
            with ZipFile(db/'src.zip','w') as z:z.write(ROOT/SOURCE,SOURCE)
            self.assertEqual(source(ROOT,db,HERE/'list-callbacks.json'),raw)
            with ZipFile(db/'src.zip','w') as z:z.writestr(SOURCE,'wrong')
            with self.assertRaises(ValueError):source(ROOT,db,HERE/'list-callbacks.json')
if __name__=='__main__':unittest.main()
