"""Fail closed on new ownership collision and current accepted baseline drift."""
import json,sys,tempfile,unittest
from pathlib import Path
HERE=Path(__file__).resolve().parents[1];sys.path.insert(0,str(HERE))
from compose import owners,ROOT,REV,VERSION,ACCEPTED,PARENT,old
from runtime_leaves import RuntimeLeaves,RuntimeLeafSequence
from java_fragments import JavaFragments
class Test(unittest.TestCase):
 def test_current(self):
    inherited,seq,stages=owners()
    lock=json.loads((HERE/'candidate.json').read_text());cfg=json.loads((ROOT/'porting/current-build.json').read_text())
    old_pin=json.loads((REV/'v2.7.3-dev.102/candidate.json').read_text())
    self.assertEqual(old_pin['mpp'],ACCEPTED)
    if cfg['source_owner']==VERSION:
        self.assertEqual(cfg['version'],VERSION);self.assertEqual(cfg['sha256'],lock['mpp'])
    else:
        self.assertIn(cfg['source_owner'],('2.7.3-dev.104','2.7.3-dev.105','2.7.3-dev.106','2.7.3-dev.107','2.7.3-dev.108','2.7.3-dev.109','2.7.3-dev.110','2.7.3-dev.111','2.7.3-dev.112','2.7.3-dev.113','2.7.3-dev.114','2.7.3-dev.115','2.7.3-dev.116','2.7.3-dev.117','2.7.3-dev.118','2.7.3-dev.119'))
        self.assertEqual(cfg['version'],cfg['source_owner'])
        new=json.loads((REV/'v2.7.3-dev.104/glass-owner.json').read_text())
        self.assertEqual(new['accepted_source_checkpoint'],lock['mpp']);self.assertEqual(new['accepted_raw'],lock['raw'])
    self.assertEqual(cfg['public_parent'],PARENT);self.assertEqual([len(g.defs) for g in inherited[1]],[26,35,53,7,18,4,1,1])
    self.assertEqual(sum(sum(map(len,g.data['methods'].values())) for g in seq.stages),53)
    self.assertEqual(len(lock['owners']),7)
    playback=json.loads((REV/'v2.7.3-dev.102/integration-ownership.json').read_text())
    self.assertFalse((seq.replacements|seq.additions)&(set(playback['owners']['helper'])-{old.previous.VER}))
    self.assertEqual(set.union(*(g.additions for g in stages)),{'Le/e/a/ListLayout279;','Le/e/a/ModernShortsLogic279;'})
 def test_leaf_wrong_parent(self):
    data=json.loads((HERE/'list-layout.json').read_text());data['accepted_candidate']='0'*64
    with tempfile.TemporaryDirectory() as t:
        p=Path(t)/'bad.json';p.write_text(json.dumps(data))
        with self.assertRaises(ValueError):RuntimeLeaves(ROOT,p,parent=PARENT,accepted=ACCEPTED)
 def test_fragment_collision(self):
    with self.assertRaises(ValueError):JavaFragments(ROOT,HERE/'modern-glyph.json',parent=PARENT,accepted=ACCEPTED,competing={'Le/e/a/ModernShorts$1;'})
 def test_repeated_leaf(self):
    _,seq,stages=owners()
    with self.assertRaises(ValueError):RuntimeLeafSequence((*seq.stages,stages[0]))
if __name__=='__main__':unittest.main()
