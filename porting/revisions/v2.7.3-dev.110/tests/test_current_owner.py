import json,sys,unittest
from pathlib import Path
H=Path(__file__).resolve().parents[1];sys.path.insert(0,str(H))
from compose import owners,ROOT,REV,VERSION,ACCEPTED,prior107,modern_proof,phase5_owners
class Test(unittest.TestCase):
    def test_current_owner(self):
        old,surface,catalog=owners()
        lock=json.loads((H/'candidate.json').read_text());cfg=json.loads((ROOT/'porting/current-build.json').read_text())
        self.assertEqual((cfg['version'],cfg['source_owner'],cfg['sha256']),(VERSION,VERSION,lock['mpp']))
        self.assertEqual(json.loads((REV/'v2.7.3-dev.109/candidate.json').read_text())['mpp'],ACCEPTED)
        self.assertEqual(set(lock['owners']),{'Le/e/a/PatchVersion237;'})
        self.assertEqual(sum(sum(map(len,s.data['methods'].values())) for s in old[8].stages),71)
        self.assertEqual(len(surface.data['methods']),22)
        self.assertEqual(catalog.data['selected_method_count'],{'CatalogReorder98':46,'PlaylistCatalogD2':28})
        self.assertTrue(all(not r['unverified_accepted_methods'] for r in catalog.data['sources'].values()))
        self.assertEqual(len(prior107.ShortsComplete(old,prior107.shorts_proofs()).methods),43)
        modern=modern_proof();self.assertEqual((len(modern.data['actual_methods']),len(modern.data['adapters'])),(108,32))
        phase5=phase5_owners();scope=json.loads((H/'phase5-scope.json').read_text());self.assertEqual(scope['summary']['phase5_new_complete'],67);self.assertEqual(scope['summary']['phase5_remaining'],147);self.assertEqual(len(phase5[0].full),14)
if __name__=='__main__':unittest.main()
