"""Verify all inherited and new actual emitted owners and adapter scopes."""
import sys
from pathlib import Path
from zipfile import ZipFile
sys.path.insert(0,str(Path(__file__).resolve().parents[1]))
from reproduce import owners,previous,need,sha
_,groups,leaves,callback,factory,lists=owners()
callbacks={**callback.defs,**factory.defs,**lists.defs}
_,candidate,cache,helper,material,native=map(Path,sys.argv[1:])
for group in groups:group.verify_final(helper)
leaves.verify_final(helper)
for n,row in callbacks.items():
    need(sha(helper/(n[1:-1]+'.smali'))==row['sha256'],'final callback body drift')
with ZipFile(candidate) as z:
    types=list(previous.prior.bundle_definitions(z))
    need(all(types.count(t)==1 for t in leaves.additions|{t for group in groups for t in group.defs}|set(callbacks)),
         'absent/duplicate current phase-4 owner')
    # This D8 annotation has one legitimate definition in the published
    # parent. Never add the temporary callback-generator debug definition.
    stable=cache/'patches-2.7.2.mpp'
    need(sha(stable)==previous.BASE,'callback parent pin drift')
    with ZipFile(stable) as old:old_types=list(previous.prior.bundle_definitions(old))
    need(not {'Le/e/a/ShortsCallbackFactories;','Le/e/a/ListCallbackFactories;'}&set(types),'compile-only factory leaked to payload')
    annotation='Lcom/android/tools/r8/annotations/LambdaMethod;'
    need(types.count(annotation)==old_types.count(annotation)==1,'new callback debugger annotation leaked to payload')
print('PASS all 73 final callback definitions and existing source owner scopes',flush=True)

from verify_reserved_scope import verify as reserved_verify
reserved_verify(candidate,cache,helper,native,helper.parent.parent/'root-1',Path(__file__).with_name('baseline-receipt.json'))
