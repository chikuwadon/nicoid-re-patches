import json,sys,unittest
from pathlib import Path
H=Path(__file__).resolve().parents[1];sys.path.insert(0,str(H))
from compose import ROOT,REV,VERSION,ACCEPTED,playback,inline,dialogs,ui,typ,VER
class Current(unittest.TestCase):
 def test_current(self):
  a=json.loads((REV/'v2.7.3-dev.117/candidate.json').read_text());b=json.loads((H/'candidate.json').read_text())
  sys.path.insert(0,str(ROOT/'porting/patcher-compat/ci'));from current_build import load
  cfg,recipe,owner=load(ROOT);self.assertEqual((cfg['version'],cfg['source_owner'],cfg['sha256']),(VERSION,VERSION,b['mpp']))
  self.assertEqual(owner,H);self.assertEqual(a['mpp'],ACCEPTED);self.assertEqual(a['scopes']['native'],b['scopes']['native'])
  self.assertEqual({t for t in a['owners'] if a['owners'][t]!=b['owners'][t]},{typ(VER)})
  self.assertEqual(a['owners'][typ(VER)]['before'],b['owners'][typ(VER)]['before'])
  self.assertEqual(len(playback().full),1);self.assertEqual(len(inline().data['methods']),204);self.assertEqual(len(dialogs().data['methods']),169)
  self.assertTrue(ui().review['owners']['Review181']['complete']);self.assertTrue(ui().page['owners']['MyPageLayout298']['complete'])
  s=json.loads((H/'phase5-scope.json').read_text())
  self.assertEqual((s['summary']['phase5_new_complete'],s['summary']['remaining_partial'],s['summary']['phase5_remaining'],s['priority_method_counts']['new_selected'],s['priority_method_counts']['unproven_remaining']),(206,7,8,1498,26))
  self.assertEqual((s['priority_method_counts']['batch8_new_selected'],s['summary']['batch8_new_complete']),(76,4))
  self.assertEqual(s['nested_cast_layer']['total_definitions'],9018)
if __name__=='__main__':unittest.main()
