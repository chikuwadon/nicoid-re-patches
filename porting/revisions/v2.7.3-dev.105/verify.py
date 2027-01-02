"""Verify actual current leaf and source owner scope, preserving all inherited regressions."""
import json,sys
from pathlib import Path
from compose import HERE,REV,ROOT,VERSION,prior103,prior104,module,run,owners
def main(parent,cache,candidate):
    _,_,stages,_,novel,_,_=owners()
    prior_add=set.union(*(x.additions for x in stages));new_add=set.union(*(x.additions for x in novel))
    verifier=module('integrated_regression105',REV/'v2.7.3-dev.102/verify_current.py')
    verifier.main(parent,cache,candidate,successor={
        'version':VERSION,'candidate':json.loads((HERE/'candidate.json').read_text()),
        'checkpoints':tuple(json.loads((REV/v/'candidate.json').read_text()) for v in ('v2.7.3-dev.103','v2.7.3-dev.104')),
        'additions':prior_add|{prior104.HELPER}|new_add,
        'registration_stages':(tuple(sorted(prior_add)),(prior104.HELPER,),tuple(sorted(new_add))),
        'scope_check':HERE/'tests/verify_successor_scope.py'})
    for check in ('verify_list_layout_parity.py','verify_modern_leaf_parity.py'):
        run(sys.executable,'-B',REV/'v2.7.3-dev.103/tests'/check,parent,candidate,cache,ROOT)
    run(sys.executable,'-B',REV/'v2.7.3-dev.104/tests/verify_related_glass.py',parent,candidate,cache,ROOT)
    for check in ('verify_selection_logic_parity.py','verify_modern_menu_parity.py'):
        run(sys.executable,'-B',HERE/'tests'/check,parent,candidate,cache,ROOT)
    print('PASS all 66 migrated leaf regressions, complete approved playback and related-list glass scope',flush=True)
if __name__=='__main__':main(*[Path(x).resolve() for x in sys.argv[1:]])
