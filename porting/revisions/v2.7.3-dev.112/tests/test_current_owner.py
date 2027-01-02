import json,sys,unittest
from pathlib import Path
H=Path(__file__).resolve().parents[1];sys.path.insert(0,str(H))
from compose import owners,ROOT,REV,VERSION,ACCEPTED,prior107,modern_proof,phase5_owners
class Test(unittest.TestCase):
    def test_current_owner(self):
        old,surface,catalog=owners()
        lock=json.loads((H/'candidate.json').read_text());cfg=json.loads((ROOT/'porting/current-build.json').read_text())
        if cfg['source_owner']==VERSION:self.assertEqual((cfg['version'],cfg['source_owner'],cfg['sha256']),(VERSION,VERSION,lock['mpp']))
        else:
            self.assertIn(cfg['source_owner'],('2.7.3-dev.113','2.7.3-dev.114','2.7.3-dev.115','2.7.3-dev.116','2.7.3-dev.117','2.7.3-dev.118','2.7.3-dev.119'))
            next_pin=json.loads((REV/'v2.7.3-dev.113/candidate.json').read_text())
            self.assertEqual((cfg['version'],cfg['sha256']),(cfg['source_owner'],json.loads((REV/('v'+cfg['source_owner'])/'candidate.json').read_text())['mpp']))
            self.assertEqual(next_pin['owners']['Le/e/a/PatchVersion237;']['before'],lock['owners']['Le/e/a/PatchVersion237;']['after'])
        self.assertEqual(json.loads((REV/'v2.7.3-dev.111/candidate.json').read_text())['mpp'],ACCEPTED)
        self.assertEqual(set(lock['owners']),{'Le/e/a/PatchVersion237;'})
        self.assertEqual(sum(sum(map(len,s.data['methods'].values())) for s in old[8].stages),71)
        self.assertEqual(len(surface.data['methods']),22)
        self.assertEqual(catalog.data['selected_method_count'],{'CatalogReorder98':46,'PlaylistCatalogD2':28})
        self.assertTrue(all(not r['unverified_accepted_methods'] for r in catalog.data['sources'].values()))
        self.assertEqual(len(prior107.ShortsComplete(old,prior107.shorts_proofs()).methods),43)
        modern=modern_proof();self.assertEqual((len(modern.data['actual_methods']),len(modern.data['adapters'])),(108,32))
        phase5=phase5_owners();scope=json.loads((H/'phase5-scope.json').read_text());self.assertEqual(scope['summary']['phase5_new_complete'],161);self.assertEqual(scope['summary']['phase5_remaining'],53);self.assertEqual(len(phase5[0].full),37);self.assertEqual(scope['summary']['batch3_new_complete'],56);self.assertEqual(scope['priority_method_counts']['new_selected'],785);self.assertEqual(scope['priority_method_counts']['unproven_remaining'],739);self.assertEqual((scope['nested_cast_layer']['total_definitions'],scope['nested_cast_layer']['distinct_combined_descriptors']),(9018,20105));self.assertEqual(len(phase5[1].defs),10);self.assertEqual(len(phase5[2].defs),51)
if __name__=='__main__':unittest.main()
