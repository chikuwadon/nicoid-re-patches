"""Verify actual current related-list glass patch and all inherited gates."""
import json,sys
from pathlib import Path
from compose import HERE,REV,ROOT,VERSION,prior103,module,run
from glass_fix import HELPER
def main(parent,cache,candidate):
    _,seq,stages=prior103.owners()
    prior_add=set.union(*(x.additions for x in stages))
    verifier=module('integrated_regression104',REV/'v2.7.3-dev.102/verify_current.py')
    verifier.main(parent,cache,candidate,successor={
        'version':VERSION,'candidate':json.loads((HERE/'candidate.json').read_text()),
        'checkpoints':(json.loads((REV/'v2.7.3-dev.103/candidate.json').read_text()),),
        'additions':prior_add|{HELPER},
        'registration_stages':(tuple(sorted(prior_add)),(HELPER,)),
        'scope_check':HERE/'tests/verify_successor_scope.py'})
    for check in ('verify_list_layout_parity.py','verify_modern_leaf_parity.py'):
        run(sys.executable,'-B',REV/'v2.7.3-dev.103/tests'/check,parent,candidate,cache,ROOT)
    run(sys.executable,'-B',HERE/'tests/verify_related_glass.py',parent,candidate,cache,ROOT)
    print('PASS all 53 migrated leaf regressions, accepted playback scope and related-list glass correction',flush=True)
if __name__=='__main__':main(*[Path(x).resolve() for x in sys.argv[1:]])
