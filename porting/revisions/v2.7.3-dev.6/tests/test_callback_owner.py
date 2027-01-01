"""Fast strict-negative tests using a real canonical build's D8 projection."""
import copy, json, tempfile
from pathlib import Path
from callback_owner import CallbackOwner,canonical
from owner import need

def rejected(action):
    try:action()
    except ValueError:return 1
    raise AssertionError('invalid callback proof was accepted')

def check(root,manifest,reference,decoded):
    data=json.loads(manifest.read_text());ctor=lambda p,competitors=():CallbackOwner(root,p,parent=data['public_parent'],accepted=data['accepted_candidate'],competing=competitors)
    recipe=ctor(manifest); tests=0; keys=sorted(recipe.defs)
    def invalid(edit):
        with tempfile.TemporaryDirectory() as t:
            q=Path(t)/'m.json'; altered=copy.deepcopy(data); edit(altered);q.write_text(json.dumps(altered))
            return rejected(lambda:ctor(q))
    tests+=invalid(lambda d:d['sources'][0].update(sha256='f'*64))
    tests+=invalid(lambda d:d['sources'].reverse())
    tests+=invalid(lambda d:d['definitions'].pop(keys[0]))
    tests+=invalid(lambda d:d['definitions'][keys[0]].update(generated=d['definitions'][keys[1]]['generated']))
    tests+=invalid(lambda d:d.update(accepted_candidate='f'*64))
    tests+=rejected(lambda:ctor(manifest,{keys[0]}))
    # Lambda0 is a closure capturing four refs; compare implementation bytes,
    # not tests of self-reported generated/accepted manifest fingerprints.
    typ=keys[0]; row=recipe.defs[typ]; original=(reference/(typ[1:-1]+'.smali')).read_text(); oldname=typ.split('/')[-1][:-1]
    generated=(decoded/('e/e/a/'+row['generated']+'.smali')).read_text()
    def strict(s):need(canonical(s,row['generated'],oldname)[0]==original,'mutated callback body')
    strict(generated)
    for a,b in [('LambdaMethod;','Other;'),('method = "lambda$30"','method = "lambda$31"'),
                ('.registers 5','.registers 6'),('f$0:','f$9:'),('invoke-static {','invoke-direct {'),
                ('.implements Ljava/lang/Runnable;','.implements Ljava/lang/AutoCloseable;'),
                ('return-void','nop\n    return-void'),('.class public final synthetic ','.class public final '),
                ('.source "D8$$SyntheticClass"','.source "Unknown"')]:
        if a not in generated and a=='.registers 5':
            import re
            a=re.search(r'\.registers \d+',generated)[0];b='.registers 99'
        need(a in generated,'negative fixture missing'); tests+=rejected(lambda:strict(generated.replace(a,b,1)))
    print(f'PASS {tests} strict callback provenance/scope/metadata/ABI/opcode negatives')
    return tests
if __name__=='__main__':
    import sys
    check(*map(Path,sys.argv[1:]))
