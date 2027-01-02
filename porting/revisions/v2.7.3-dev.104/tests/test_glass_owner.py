"""Validate the exact current UI-only source and old source-checkpoint contract."""
import json,sys,unittest
from pathlib import Path
HERE=Path(__file__).resolve().parents[1];sys.path.insert(0,str(HERE))
from glass_fix import load,OWNER,HELPER,ROOT,INSERT,ANCHOR
class Test(unittest.TestCase):
 def test_version_and_owners(self):
    d=load();lock=json.loads((HERE/'candidate.json').read_text());cfg=json.loads((ROOT/'porting/current-build.json').read_text())
    if cfg['source_owner']==d['version']:
        self.assertEqual(cfg['version'],d['version']);self.assertEqual(cfg['sha256'],lock['mpp'])
    else:
        self.assertIn(cfg['source_owner'],('2.7.3-dev.105','2.7.3-dev.106','2.7.3-dev.107','2.7.3-dev.108','2.7.3-dev.109','2.7.3-dev.110','2.7.3-dev.111','2.7.3-dev.112','2.7.3-dev.113','2.7.3-dev.114','2.7.3-dev.115','2.7.3-dev.116','2.7.3-dev.117','2.7.3-dev.118','2.7.3-dev.119'));self.assertEqual(cfg['version'],cfg['source_owner'])
        successor=json.loads((HERE.parent/'v2.7.3-dev.105/shorts-ui-ownership.json').read_text())
        self.assertEqual(successor['accepted_candidate'],lock['mpp'])
    self.assertEqual(cfg['public_parent'],d['public_parent'])
    self.assertEqual(set(lock['owners']),{OWNER,HELPER,'Le/e/a/PatchVersion237;'})
    self.assertEqual(lock['owners'][OWNER],{'before':d['before_owner'],'after':d['after_owner']})
    self.assertEqual(lock['owners'][HELPER],{'before':None,'after':d['generated_sha256']})
 def test_narrow_branch(self):
    self.assertEqual(INSERT.count('VideoTabInlineController248;->'),1)
    self.assertEqual(INSERT.count('RelatedTabGlass280;->visible'),1)
    self.assertNotIn('setVisibility',INSERT);self.assertNotIn('iput',INSERT)
    self.assertIn('MultiTabPlacement;->tabAtBottom',ANCHOR)
if __name__=='__main__':unittest.main()
