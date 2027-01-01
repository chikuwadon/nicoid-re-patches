"""Retain all actual-MPP regressions of the previous approved candidate."""
import sys
from pathlib import Path
from reproduce import ROOT,REV,HERE,VERSION,module,ui_owner

def main(parent,cache,candidate):
    ui_owner()
    # The imported verifier's bare reproduce import must refer to its original
    # mixed-source implementation. No historical source is re-authored.
    previous=module('mixed_verify_repro',REV/'v2.7.3-dev.1/reproduce.py')
    sys.modules['reproduce']=previous
    verifier=module('mixed_verify',REV/'v2.7.3-dev.1/verify.py')
    verifier.main(parent,cache,candidate,version=VERSION,lock_path=HERE/'candidate.json',
                  extra_checks=(HERE/'tests/verify_ui_owners.py',))
if __name__=='__main__':main(*map(Path,sys.argv[1:]))
