"""Maintain all accepted actual-MPP tests and verify exact new source owners."""
import sys
from pathlib import Path
from reproduce import ROOT,REV,HERE,VERSION,module,owners,run,previous

def main(parent,cache,candidate):
    _,_,leaves=owners()
    sys.modules['reproduce']=previous
    verifier=module('composite_owner_verify',REV/'v2.7.3-dev.1/verify.py')
    verifier.main(parent,cache,candidate,version=VERSION,lock_path=HERE/'candidate.json',
                  extra_checks=(REV/'v2.7.3-dev.2/tests/verify_ui_owners.py',HERE/'tests/verify_batch2.py'),
                  extra_owners=leaves.replacements,extra_additions=leaves.additions)
    run(sys.executable,'-B',REV/'v2.7.3-dev.3/tests/verify_runtime_logic_parity.py',parent,candidate,cache,ROOT)
if __name__=='__main__':main(*map(Path,sys.argv[1:]))
