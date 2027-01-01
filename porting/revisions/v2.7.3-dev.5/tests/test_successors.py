"""Reject shared-owner conflicts and unsupported compile-only inputs."""
import copy,json,sys,tempfile,unittest
from pathlib import Path
HERE=Path(__file__).resolve().parents[1];sys.path.insert(0,str(HERE))
from reproduce import ROOT,owners
from runtime_leaves import RuntimeLeaves,RuntimeLeafSequence
class Tests(unittest.TestCase):
    def stages(self):return owners()[2].stages
    def test_current_contract(self):
        ui,groups,seq=owners()
        self.assertEqual([len(g.defs) for g in groups],[26,35,53,7,7])
        self.assertEqual(set(groups[-2].patches),{'Le/e/a/CommentSearchUi268$State;'})
        self.assertEqual(len(seq.additions),3)
        self.assertEqual(len(seq.replacements),4)
        self.assertEqual(sum(sum(map(len,s.data['methods'].values())) for s in seq.stages),14)
    def test_shared_owner_before(self):
        stages=self.stages();second=copy.deepcopy(stages[1])
        typ=next(iter(second.replacements&stages[0].replacements));second.data['owners'][typ]['before']='0'*64
        with self.assertRaises(ValueError):RuntimeLeafSequence((stages[0],second))
    def test_shared_method(self):
        stages=self.stages();second=copy.deepcopy(stages[1])
        typ=next(iter(second.replacements&stages[0].replacements))
        sig,row=next(iter(stages[0].data['methods'][typ].items()));second.data['methods'][typ][sig]=row
        with self.assertRaises(ValueError):RuntimeLeafSequence((stages[0],second))
    def test_added_type_collision(self):
        stages=self.stages()
        with self.assertRaises(ValueError):RuntimeLeafSequence((stages[0],stages[0]))
    def check_bad_abi(self,update):
        d=json.loads((HERE/'shorts-logic.json').read_text());update(d)
        with tempfile.TemporaryDirectory() as t:
            p=Path(t)/'bad.json';p.write_text(json.dumps(d))
            with self.assertRaises(ValueError):RuntimeLeaves(ROOT,p,parent=d['public_parent'],accepted=d['accepted_candidate'])
    def test_bad_abi(self):self.check_bad_abi(lambda d:d['compile_only_abi'].append('Ljava/lang/String;'))
    def test_duplicate_abi(self):self.check_bad_abi(lambda d:d['compile_only_abi'].append(d['compile_only_abi'][0]))
    def test_self_abi(self):self.check_bad_abi(lambda d:d['compile_only_abi'].append(d['owner']))
if __name__=='__main__':unittest.main()
