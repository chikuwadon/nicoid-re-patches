"""Fail closed on foreign owners and stale approved contract."""
import json,hashlib,sys,unittest
from pathlib import Path
HERE=Path(__file__).resolve().parents[1];ROOT=HERE.parents[2]
sys.path.insert(0,str(HERE))
from reproduce_ui import old
class Contract(unittest.TestCase):
 def test_current(self):
    pin=json.loads((HERE/'candidate.json').read_text())
    owner=json.loads((HERE/'integration-ownership.json').read_text())
    cfg=json.loads((ROOT/'porting/current-build.json').read_text())
    self.assertEqual(cfg['version'],cfg['source_owner'])
    self.assertEqual(cfg['sha256'],pin['mpp'])
    self.assertEqual(pin['mpp'],owner['approved_mpp'])
    self.assertEqual(cfg['public_parent']['sha256'],owner['public_parent'])
    self.assertEqual(hashlib.sha256((HERE/'java/e/e/a/PlaybackTabReturn.java').read_bytes()).hexdigest(),owner['source_sha256'])
    self.assertEqual(set(owner['owners']['helper']),{'L'+n+';' for n in (old.HELPER,old.RETURN,old.VER)}|old.ADDED)
    self.assertEqual(set(owner['owners']['native']),{'L'+n+';' for n in (old.NATIVE,old.READY,old.SERVICE)})
    self.assertEqual({n for n,r in owner['owners']['helper'].items() if r['before'] is None},old.ADDED)
    ui,groups,seq,callback,factory,lists=old.base.owners()
    owned=set(ui.defs)|{n for g in groups for n in g.defs}|seq.additions|seq.replacements|set(callback.defs)|set(factory.defs)|set(lists.defs)
    self.assertFalse(owned&set(owner['owners']['helper']))
if __name__=='__main__':unittest.main()
