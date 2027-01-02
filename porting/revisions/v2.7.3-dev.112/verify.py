"""Actual version-only successor plus every inherited regression."""
import json,sys
from pathlib import Path
from compose import HERE,ROOT,REV,VERSION,prior106,module,owners,run
def main(parent,cache,candidate):
    old,_,_=owners();_,_,stages,_,pn,_,_,_,_,novel=old
    a=set.union(*(x.additions for x in stages));b=set.union(*(x.additions for x in pn));c=set.union(*(x.additions for x in novel))
    glass=prior106.prior104.HELPER
    verifier=module('integrated_regression112',REV/'v2.7.3-dev.102/verify_current.py')
    verifier.main(parent,cache,candidate,successor={
      'version':VERSION,'candidate':json.loads((HERE/'candidate.json').read_text()),
      'checkpoints':tuple(json.loads((REV/f'v2.7.3-dev.{v}'/'candidate.json').read_text()) for v in (103,104,105,106,107,108,109,110,111)),
      'additions':a|{glass}|b|c,
      'registration_stages':(tuple(sorted(a)),(glass,),tuple(sorted(b)),tuple(sorted(c))),
      'scope_check':HERE/'tests/verify_current_scope.py'})
    for rev,checks in [('103',('verify_list_layout_parity.py','verify_modern_leaf_parity.py')),('104',('verify_related_glass.py',)),('105',('verify_selection_logic_parity.py','verify_modern_menu_parity.py')),('106',('verify_catalog_data_parity.py','verify_shorts_metadata_parity.py'))]:
        for check in checks:run(sys.executable,'-B',REV/f'v2.7.3-dev.{rev}/tests'/check,parent,candidate,cache,ROOT)
    run(sys.executable,'-B',HERE/'phase5_scope.py',candidate)
    print('PASS all 71 migrated leaf regressions and current source owners; complete approved playback and related-list glass scope',flush=True)
if __name__=='__main__':main(*[Path(x).resolve() for x in sys.argv[1:]])
