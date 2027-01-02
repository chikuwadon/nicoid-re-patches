import json,sys,unittest
from pathlib import Path
H=Path(__file__).resolve().parents[1];sys.path.insert(0,str(H))
from compose import ROOT,REV,VERSION,ACCEPTED,typ,VER
class Current(unittest.TestCase):
 def test_current(self):
  a=json.loads((REV/'v2.7.3-dev.118/candidate.json').read_text());b=json.loads((H/'candidate.json').read_text())
  sys.path.insert(0,str(ROOT/'porting/patcher-compat/ci'));from current_build import load
  cfg,recipe,owner=load(ROOT);self.assertEqual((cfg['version'],cfg['source_owner'],cfg['sha256']),(VERSION,VERSION,b['mpp']));self.assertEqual(owner,H)
  self.assertEqual(a['mpp'],ACCEPTED);self.assertEqual(a['scopes']['native'],b['scopes']['native']);self.assertEqual({t for t in a['owners'] if a['owners'][t]!=b['owners'][t]},{typ(VER)});self.assertEqual(a['owners'][typ(VER)]['before'],b['owners'][typ(VER)]['before'])
  sys.path.insert(0,str(H));from priority_final_owner import selected_methods
  x=selected_methods();self.assertEqual(sum(map(len,x.values())),23);self.assertEqual(len(x),6)
  s=json.loads((H/'phase5-scope.json').read_text());self.assertEqual((s['summary']['phase5_new_complete'],s['summary']['remaining_partial'],s['summary']['phase5_remaining'],s['priority_method_counts']['new_selected'],s['priority_method_counts']['unproven_remaining'],s['priority_method_counts']['live_unproven_remaining']),(212,1,2,1521,3,1));self.assertEqual(s['nested_cast_layer']['total_definitions'],9018)
  self.assertEqual(s['remaining_priority_types'],['Le/e/a/MiniSession225$SurfaceKeeper$$ExternalSyntheticLambda0;','Le/e/a/PlayerIcons$Icon;']);self.assertEqual(s['priority_method_counts']['unproved_historical_orphan_methods'],2)
  c=json.loads((H/'coverage-audit.json').read_text());self.assertEqual(c['priority']['methods'],1562);self.assertEqual(c['priority']['normalized_original_methods'],1560);self.assertEqual(c['complete_type_provenance']['types'],479);self.assertEqual(c['broader_named_app_unclassified']['types'],2942)
  self.assertEqual(json.loads((H/'inline-final-ownership.json').read_text())['trace']['outer_declarations'],207);self.assertEqual(len(json.loads((H/'inline-final-ownership.json').read_text())['trace']['declarations']),221)
  self.assertEqual(json.loads((H/'dialogs-complete-trace.json').read_text())['body_count'],215);self.assertEqual(json.loads((H/'ui-trace-successor.json').read_text())['counts'],[25,1,305]);self.assertTrue(json.loads((H/'state-trace-successor.json').read_text())['natural_popup_bindings_moved'])
if __name__=='__main__':unittest.main()
