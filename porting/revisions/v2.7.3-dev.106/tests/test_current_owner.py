import json,sys,unittest
from pathlib import Path
H=Path(__file__).resolve().parents[1];sys.path.insert(0,str(H))
from compose import owners,ROOT,REV,VERSION,ACCEPTED,PARENT
from runtime_leaves import RuntimeLeafSequence,exact_bridge_calls
class Test(unittest.TestCase):
 def test_approved_chain(self):
    _,_,_,_,_,_,cards,header,seq,novel=owners()
    lock=json.loads((H/'candidate.json').read_text());cfg=json.loads((ROOT/'porting/current-build.json').read_text())
    if cfg['source_owner']==VERSION:self.assertEqual((cfg['version'],cfg['source_owner'],cfg['sha256']),(VERSION,VERSION,lock['mpp']))
    else:
        self.assertIn(cfg['source_owner'],('2.7.3-dev.107','2.7.3-dev.108','2.7.3-dev.109','2.7.3-dev.110','2.7.3-dev.111','2.7.3-dev.112','2.7.3-dev.113','2.7.3-dev.114','2.7.3-dev.115','2.7.3-dev.116','2.7.3-dev.117','2.7.3-dev.118','2.7.3-dev.119'));self.assertEqual(cfg['version'],cfg['source_owner'])
        self.assertEqual(json.loads((REV/'v2.7.3-dev.107/surface-ownership.json').read_text())['accepted_candidate'],lock['mpp'])
    self.assertEqual(json.loads((REV/'v2.7.3-dev.105/candidate.json').read_text())['mpp'],ACCEPTED)
    self.assertEqual(sum(sum(map(len,s.data['methods'].values())) for s in seq.stages),71)
    self.assertEqual(len(header.data['outer_methods']),36);self.assertEqual(len(header.defs),2)
    self.assertEqual(len(lock['owners']),6)
 def test_duplicate_leaf(self):
    *_,seq,novel=owners()
    with self.assertRaises(ValueError):RuntimeLeafSequence((*seq.stages,novel[0]))
 def test_exact_calls(self):
    *_,seq,novel=owners()
    rows=[(l.owner,t,s,r['bridge']) for l in seq.stages for t,methods in l.data['methods'].items() for s,r in methods.items()]
    self.assertEqual(len(rows),71);self.assertTrue(all(exact_bridge_calls(*x) for x in rows))
    for pred in (lambda r:r[2]=='onMeasure(II)V',lambda r:r[2].startswith('commitCatalog('),lambda r:r[2].startswith('date(')):
        row=next(x for x in rows if pred(x))
        self.assertFalse(exact_bridge_calls(*row[:3],row[3].replace('    return-void','    invoke-static {}, Le/e/a/Unexpected;->x()V\n    return-void')))
if __name__=='__main__':unittest.main()
