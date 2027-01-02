"""Verify actual current MPP, all inherited regressions and new exact data/metadata leaves."""
import json,sys
from pathlib import Path
from compose import HERE,REV,ROOT,VERSION,prior105,prior104,module,run,owners
def main(parent,cache,candidate):
    _,_,stages,_,prior_novel,_,_,_,_,novel=owners()
    a=set.union(*(x.additions for x in stages));b=set.union(*(x.additions for x in prior_novel));c=set.union(*(x.additions for x in novel))
    verifier=module('integrated_regression106',REV/'v2.7.3-dev.102/verify_current.py')
    verifier.main(parent,cache,candidate,successor={
        'version':VERSION,'candidate':json.loads((HERE/'candidate.json').read_text()),
        'checkpoints':tuple(json.loads((REV/v/'candidate.json').read_text()) for v in ('v2.7.3-dev.103','v2.7.3-dev.104','v2.7.3-dev.105')),
        'additions':a|{prior104.HELPER}|b|c,
        'registration_stages':(tuple(sorted(a)),(prior104.HELPER,),tuple(sorted(b)),tuple(sorted(c))),
        'scope_check':HERE/'tests/verify_successor_scope.py'})
    for rev,checks in [('103',('verify_list_layout_parity.py','verify_modern_leaf_parity.py')),('104',('verify_related_glass.py',)),('105',('verify_selection_logic_parity.py','verify_modern_menu_parity.py'))]:
        for check in checks:run(sys.executable,'-B',REV/f'v2.7.3-dev.{rev}/tests'/check,parent,candidate,cache,ROOT)
    for check in ('verify_catalog_data_parity.py','verify_shorts_metadata_parity.py'):
        run(sys.executable,'-B',HERE/'tests'/check,parent,candidate,cache,ROOT)
    print('PASS all 71 migrated leaf regressions, full Selection source owners, complete approved playback and related-list glass scope',flush=True)
if __name__=='__main__':main(*[Path(x).resolve() for x in sys.argv[1:]])
