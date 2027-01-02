import json,sys,unittest
from pathlib import Path
H=Path(__file__).resolve().parents[1];sys.path.insert(0,str(H))
from compose import ROOT,REV,VERSION,ACCEPTED,mini_complete,inline,dialogs,selected_ui,typ,VER
class Current(unittest.TestCase):
 def test_current(self):
  a=json.loads((REV/'v2.7.3-dev.115/candidate.json').read_text());b=json.loads((H/'candidate.json').read_text())
  cfg=json.loads((ROOT/'porting/current-build.json').read_text());self.assertEqual((cfg['version'],cfg['source_owner'],cfg['sha256']),(VERSION,VERSION,b['mpp']))
  self.assertEqual(a['mpp'],ACCEPTED);self.assertEqual(a['scopes']['native'],b['scopes']['native'])
  self.assertEqual({t for t in a['owners'] if a['owners'][t]!=b['owners'][t]},{typ(VER)})
  self.assertEqual(a['owners'][typ(VER)]['before'],b['owners'][typ(VER)]['before'])
  self.assertEqual(len(mini_complete().full),2);self.assertEqual(len(inline().full),2);self.assertEqual(len(inline().data['methods']),133)
  self.assertEqual(len(dialogs().data['owners']),2);self.assertEqual(len(selected_ui().data['groups']),3)
  s=json.loads((H/'phase5-scope.json').read_text());self.assertEqual((s['summary']['phase5_new_complete'],s['summary']['remaining_partial'],s['summary']['phase5_remaining'],s['priority_method_counts']['new_selected'],s['priority_method_counts']['unproven_remaining']),(200,12,14,1315,209))
  self.assertEqual(s['priority_method_counts']['batch6_new_selected'],277);self.assertEqual(s['summary']['batch6_new_complete'],7)
  self.assertEqual(s['nested_cast_layer']['total_definitions'],9018)
if __name__=='__main__':unittest.main()
