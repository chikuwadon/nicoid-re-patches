import json,sys,tempfile,unittest
from pathlib import Path
H=Path(__file__).resolve().parents[1];sys.path.insert(0,str(H))
from compose import owners,ROOT,REV,VERSION,ACCEPTED,PARENT,prior104
from runtime_leaves import RuntimeLeafSequence
from lifecycle_owner import LifecycleOwner
class Test(unittest.TestCase):
 def test_approved_chain(self):
    data,_,_,seq,novel,life,cards=owners()
    lock=json.loads((H/'candidate.json').read_text());cfg=json.loads((ROOT/'porting/current-build.json').read_text())
    if cfg['source_owner']==VERSION:self.assertEqual((cfg['version'],cfg['source_owner'],cfg['sha256']),(VERSION,VERSION,lock['mpp']))
    else:
        self.assertIn(cfg['source_owner'],('2.7.3-dev.106','2.7.3-dev.107','2.7.3-dev.108','2.7.3-dev.109','2.7.3-dev.110','2.7.3-dev.111','2.7.3-dev.112','2.7.3-dev.113','2.7.3-dev.114','2.7.3-dev.115','2.7.3-dev.116','2.7.3-dev.117','2.7.3-dev.118','2.7.3-dev.119'));self.assertEqual(cfg['version'],cfg['source_owner'])
        new=json.loads((REV/'v2.7.3-dev.106/catalog-data.json').read_text());self.assertEqual(new['accepted_candidate'],lock['mpp'])
    self.assertEqual(json.loads((REV/'v2.7.3-dev.104/candidate.json').read_text())['mpp'],ACCEPTED)
    self.assertEqual(sum(sum(map(len,s.data['methods'].values())) for s in seq.stages),66)
    self.assertEqual([len(g.defs) for g in data[1]],[26,35,53,7,19,4,1,1])
    self.assertEqual(len(cards.data['outer_methods']),14);self.assertEqual(len(life.defs),1)
    self.assertEqual(len(lock['owners']),7)
    self.assertEqual(set.union(*(l.additions for l in novel)),{'Le/e/a/SelectionLogic280;','Le/e/a/ModernShortsMenu280;'})
    self.assertNotIn(prior104.HELPER,seq.additions|seq.replacements)
 def test_duplicate_leaf(self):
    _,_,_,seq,novel,_,_=owners()
    with self.assertRaises(ValueError):RuntimeLeafSequence((*seq.stages,novel[0]))
 def test_lifecycle_collision(self):
    with self.assertRaises(ValueError):LifecycleOwner(ROOT,H/'modern-lifecycle.json',parent=PARENT,accepted=ACCEPTED,competing={'Le/e/a/ModernShorts$2;'})
if __name__=='__main__':unittest.main()
