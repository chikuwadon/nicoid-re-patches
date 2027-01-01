"""All previous actual-MPP regressions and two successive Java leaf owners."""
import sys
from pathlib import Path
from reproduce import ROOT,REV,HERE,VERSION,module,owners,run,previous
def main(parent,cache,candidate):
    _,_,leaves,_,_,_=owners()
    sys.modules['reproduce']=previous
    verifier=module('batch6_owner_verify',REV/'v2.7.3-dev.1/verify.py')
    verifier.main(parent,cache,candidate,version=VERSION,lock_path=HERE/'candidate.json',
                  extra_checks=(REV/'v2.7.3-dev.2/tests/verify_ui_owners.py',HERE/'tests/verify_batch6.py'),
                  extra_owners=leaves.replacements,extra_additions=leaves.additions)
    for check in (REV/'v2.7.3-dev.3/tests/verify_runtime_logic_parity.py',
                  REV/'v2.7.3-dev.5/tests/verify_catalog_logic_parity.py',
                  REV/'v2.7.3-dev.5/tests/verify_shorts_logic_parity.py',
                  REV/'v2.7.3-dev.6/tests/verify_catalog_order_parity.py',REV/'v2.7.3-dev.6/tests/verify_shorts_flow_parity.py',
                  REV/'v2.7.3-dev.7/tests/verify_shorts_view_parity.py',HERE/'tests/verify_shorts_list_parity.py'):
        run(sys.executable,'-B',check,parent,candidate,cache,ROOT)
if __name__=='__main__':main(*map(Path,sys.argv[1:]))
