"""Full inherited runtime suite on candidate, plus both targeted host regressions."""
import json,sys,hashlib
from pathlib import Path
from compose import HERE,ROOT,REV,VERSION,prior,run,need

def main(parent,cache,candidate):
    old,_,_=prior.owners();_,_,stages,_,pn,_,_,_,_,novel=old
    a=set.union(*(x.additions for x in stages));b=set.union(*(x.additions for x in pn));c=set.union(*(x.additions for x in novel));glass=prior.prior106.prior104.HELPER
    verifier=prior.module('integrated_regression113',REV/'v2.7.3-dev.113/verify_integrated.py')
    verifier.main(parent,cache,candidate,successor={
      'version':VERSION,'candidate':json.loads((HERE/'candidate.json').read_text()),
      'checkpoints':tuple(json.loads((REV/f'v2.7.3-dev.{v}'/'candidate.json').read_text()) for v in range(103,113)),
      'additions':a|{glass}|b|c,'registration_stages':(tuple(sorted(a)),(glass,),tuple(sorted(b)),tuple(sorted(c))),
      'scope_check':HERE/'tests/verify_scope.py'})
    for rev,checks in [('103',('verify_list_layout_parity.py','verify_modern_leaf_parity.py')),('104',('verify_related_glass.py',)),('105',('verify_selection_logic_parity.py','verify_modern_menu_parity.py')),('106',('verify_catalog_data_parity.py','verify_shorts_metadata_parity.py'))]:
        for check in checks:run(sys.executable,'-B',REV/f'v2.7.3-dev.{rev}/tests'/check,parent,candidate,cache,ROOT)
    # Compare all DEX inventory data after accounting for exactly two new Java
    # bridge methods and one private field. Prior source proof types unchanged.
    inventory=prior.module('inventory113',REV/'v2.7.3-dev.110/phase5_scope.py');rows,members,categories=inventory.census(candidate)
    lock=json.loads((REV/'v2.7.3-dev.112/phase5-scope.json').read_text());name='Le/e/a/PlaybackTabReturn;';need(rows[name]['methods']==18 and rows[name]['fields']==3,'bridge exact ABI count')
    rows[name]={**rows[name],'methods':16,'fields':2};normalized=hashlib.sha256(json.dumps(rows,sort_keys=True,separators=(',',':')).encode()).hexdigest()
    need(normalized==lock['all_inventory_sha256'] and members==lock['members'] and categories==lock['categories'],'only reviewed inventory advancement')
    sys.path.insert(0,str(ROOT/'porting/tests'));from current_runtime_regression import test_inputs,CACHE_MANIFEST
    projector=test_inputs(cache,json.loads(CACHE_MANIFEST.read_text()))
    for t in ('run_backup.py','run_playback.py'):run(sys.executable,'-B',REV/'v2.7.3-dev.113/tests'/t,candidate,projector,cache)
    run(sys.executable,'-B',HERE/'phase5_scope.py',candidate)
    from coverage_audit import verify as verify_coverage
    verify_coverage(candidate,parent,json.loads((HERE/'phase5-scope.json').read_text()))
    print('PASS all inherited source and runtime gates, both new actual-DEX host regressions',flush=True)
if __name__=='__main__':main(*[Path(x).resolve() for x in sys.argv[1:]])
