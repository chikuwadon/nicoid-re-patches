"""Fail-closed projection/AST fixtures; only temporary copies are modified."""
import copy,json,sys,tempfile
from pathlib import Path
from modern_complete_trace_projection import contract,derive,validate_ast
original=Path(sys.argv[1]);derived=Path(sys.argv[2]);manifest=Path(sys.argv[3])
spec,raw=contract(original,manifest);assert raw==derived.read_bytes();validate_ast(derived,spec)
def reject(name,fn):
    try:fn()
    except (ValueError,AssertionError):print('PASS reject',name)
    else:raise AssertionError('accepted '+name)
with tempfile.TemporaryDirectory() as td:
    tmp=Path(td);m=tmp/'manifest.json';x=tmp/'ModernShorts.java'
    for title,change in [
        ('aliased declaration name',lambda q:q['aliases'][0].update(alias='wrongAlias')),
        ('AST shifted method offset',lambda q:q['aliases'][0].update(name_start=q['aliases'][0]['name_start']+1)),
        ('wrong forwarding argument order',lambda q:next(r for r in q['aliases'] if r['arity']>=2)['arguments'].reverse()),
        ('missing natural lambda',lambda q:q['lambda_spans'].pop()),
        ('missing forwarding edge',lambda q:q['edges'].pop())]:
        bad=copy.deepcopy(spec);change(bad);m.write_text(json.dumps(bad))
        if title in ('missing natural lambda','missing forwarding edge'):
            reject(title,lambda:validate_ast(derived,bad))
        else:reject(title,lambda:contract(original,m,parser=Path(__file__).with_name('ModernCompleteAst.java')))
    x.write_bytes(original.read_bytes().replace(b'private static boolean registered;',b'private static boolean registered=true;',1))
    reject('original body drift',lambda:contract(x,manifest))
