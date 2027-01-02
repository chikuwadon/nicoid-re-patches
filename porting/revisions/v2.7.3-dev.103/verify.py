"""Verify the actual successor, with the accepted integration boundary frozen."""
import json,sys
from pathlib import Path
from compose import HERE,REV,ROOT,VERSION,old,module,owners,run
def main(parent,cache,candidate):
    _,seq,stages=owners()
    verifier=module('integrated_regression102',REV/'v2.7.3-dev.102/verify_current.py')
    verifier.main(parent,cache,candidate,successor={
        'version':VERSION,'candidate':json.loads((HERE/'candidate.json').read_text()),
        'additions':set.union(*(x.additions for x in stages)),
        'scope_check':HERE/'tests/verify_successor_scope.py'})
    for check in ('verify_list_layout_parity.py','verify_modern_leaf_parity.py'):
        run(sys.executable,'-B',HERE/'tests'/check,parent,candidate,cache,ROOT)
    print('PASS integrated playback scope and all 53 old/new leaf regressions',flush=True)
if __name__=='__main__':main(*[Path(x).resolve() for x in sys.argv[1:]])
