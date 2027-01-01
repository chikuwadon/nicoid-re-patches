"""Check actual final DEX definitions for the promoted Java UI families."""
import sys
from pathlib import Path
from zipfile import ZipFile
sys.path.insert(0,str(Path(__file__).resolve().parents[1]))
from reproduce import ui_owner,previous,need
owner=ui_owner()
_,candidate,_,helper,*_=map(Path,sys.argv[1:])
owner.verify_final(helper)
with ZipFile(candidate) as z:
    types=list(previous.prior.bundle_definitions(z))
    need(all(types.count(t)==1 for t in owner.defs),'duplicated/missing Java family member')
