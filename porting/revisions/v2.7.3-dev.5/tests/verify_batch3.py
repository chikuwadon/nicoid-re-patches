"""Check actual final definitions, including all unchanged inherited phase-4 owners."""
import sys
from pathlib import Path
from zipfile import ZipFile
sys.path.insert(0,str(Path(__file__).resolve().parents[1]))
from reproduce import owners,previous,need
_,groups,leaves=owners()
_,candidate,_,helper,*_=map(Path,sys.argv[1:])
for group in groups:group.verify_final(helper)
leaves.verify_final(helper)
with ZipFile(candidate) as z:
    types=list(previous.prior.bundle_definitions(z))
    need(all(types.count(t)==1 for t in leaves.additions|{t for group in groups for t in group.defs}),
         'absent/duplicate current phase-4 owner')
