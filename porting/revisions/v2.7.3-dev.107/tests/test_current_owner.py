import json,sys,unittest
from pathlib import Path
H=Path(__file__).resolve().parents[1];sys.path.insert(0,str(H))
from compose import owners,ROOT,REV,VERSION,ACCEPTED,ShortsComplete,shorts_proofs
class Test(unittest.TestCase):
    def test_current_owner(self):
        old,surface,catalog=owners()
        lock=json.loads((H/'candidate.json').read_text());cfg=json.loads((ROOT/'porting/current-build.json').read_text())
        self.assertEqual((cfg['version'],cfg['source_owner'],cfg['sha256']),(VERSION,VERSION,lock['mpp']))
        self.assertEqual(json.loads((REV/'v2.7.3-dev.106/candidate.json').read_text())['mpp'],ACCEPTED)
        self.assertEqual(set(lock['owners']),{'Le/e/a/PatchVersion237;'})
        self.assertEqual(sum(sum(map(len,s.data['methods'].values())) for s in old[8].stages),71)
        self.assertEqual(len(surface.data['methods']),22);self.assertEqual(sum(catalog.data['selected_method_count'].values()),58);self.assertEqual(len(ShortsComplete(old,shorts_proofs()).methods),43)
if __name__=='__main__':unittest.main()
