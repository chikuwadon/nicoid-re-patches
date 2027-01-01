"""New owner scope, ABI, shell and shared-class successor rejection contracts."""
import copy,json,sys,tempfile,unittest
from zipfile import ZipFile
from pathlib import Path
HERE=Path(__file__).resolve().parents[1];sys.path.insert(0,str(HERE))
from reproduce import ROOT,owners
from runtime_leaves import RuntimeLeafSequence
from java_fragments import JavaFragments
sys.path.insert(0,str(ROOT/'.github/scripts'))
from verify_captured_callbacks import SOURCE,SUPPORT,EXPECTED,validate,sources
class Tests(unittest.TestCase):
    def test_actual(self):
        _,groups,seq,callback=owners()
        self.assertEqual([len(g.defs) for g in groups],[26,35,53,7,9,3])
        self.assertEqual(len(callback.defs),32)
        self.assertEqual(len(seq.additions),5)
        self.assertEqual(sum(sum(map(len,s.data['methods'].values())) for s in seq.stages),21)
    def reject(self,edit):
        d=json.loads((HERE/'shorts-adapters.json').read_text());edit(d)
        with tempfile.TemporaryDirectory() as t:
            p=Path(t)/'bad.json';p.write_text(json.dumps(d))
            with self.assertRaises(ValueError):JavaFragments(ROOT,p,parent=d['public_parent'],accepted=d['accepted_candidate'])
    def test_unknown_shell(self):self.reject(lambda d:d['extra_shell_classes'].append('e/e/a/ShortsBrowser$1.class'))
    def test_bad_proof(self):self.reject(lambda d:d['adapter_proof'].update(sha256='0'*64))
    def test_unreviewed_adapter(self):self.reject(lambda d:d['definitions'].update({'Le/e/a/ShortsBrowser$Card;':next(iter(d['definitions'].values()))}))
    def test_unsupported_trace_kind(self):self.reject(lambda d:next(iter(d['definitions'].values())).update(comparison='unchecked'))
    def test_missing_prior_stage(self):
        _,_,seq,_=owners()
        with self.assertRaises(ValueError):RuntimeLeafSequence((seq.stages[0],seq.stages[-1]))
    def test_captured_actual_source_contract(self):
        source=(ROOT/SOURCE).read_text()
        rows=[[SOURCE,str(line),str(col),str(line),str(col)] for line,col in EXPECTED.items()]
        self.assertEqual(validate(rows,source),32)
        changed=copy.deepcopy(rows);changed[0][1]=str(int(changed[0][1])+1)
        for invalid in (rows[:-1],rows+[rows[0]],changed,[[SOURCE,'260','99999','260','99999']]+rows[1:]):
            with self.assertRaises(ValueError):validate(invalid,source)
        with tempfile.TemporaryDirectory() as t:
            db=Path(t);archive=db/'src.zip'
            with ZipFile(archive,'w') as z:
                z.write(ROOT/SOURCE,SOURCE);z.write(ROOT/SUPPORT,SUPPORT)
            self.assertEqual(sources(ROOT,db,HERE/'shorts-callbacks.json'),source)
            with ZipFile(archive,'w') as z:
                z.write(ROOT/SOURCE,SOURCE);z.writestr(SUPPORT,b'wrong source')
            with self.assertRaises(ValueError):sources(ROOT,db,HERE/'shorts-callbacks.json')
if __name__=='__main__':unittest.main()
