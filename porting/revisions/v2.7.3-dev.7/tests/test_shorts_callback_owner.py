"""Focused fail-closed cases for generated callbacks and Java bootstrap binding."""
import copy,json,re,tempfile
from pathlib import Path
from owner import need
from shorts_factory_binding import bind,ClassFile,ROLES
from shorts_callback_owner import canonical,ShortsCallbackOwner,live_definition

def reject(f):
    try:f()
    except (ValueError,KeyError,IndexError):return 1
    raise AssertionError('wrong callback proof was accepted')

def check(root,manifest,reference,work):
    spec=json.loads(manifest.read_text());ctor=lambda q,competing=():ShortsCallbackOwner(root,q,parent=spec['public_parent'],accepted=spec['accepted_candidate'],competing=competing)
    owner=ctor(manifest);types=sorted(owner.defs);n=0
    def bad(edit):
        with tempfile.TemporaryDirectory() as t:
            q=Path(t)/'m.json';m=copy.deepcopy(spec);edit(m);q.write_text(json.dumps(m));return reject(lambda:ctor(q))
    n+=bad(lambda m:m['definitions'].pop(types[0]))
    n+=bad(lambda m:m['definitions'][types[0]].update(generated=m['definitions'][types[1]]['generated']))
    n+=bad(lambda m:m['definitions'][types[0]].update(role=m['definitions'][types[1]]['role']))
    n+=bad(lambda m:m['source'].update(sha256='a'*64))
    n+=reject(lambda:ctor(manifest,{types[0]}))
    actual=(work/'program/e/e/a/ShortsCallbackFactories.class').read_bytes()
    transformed,ev=bind(actual);need(len(ev)==16,'bad binding test fixture')
    n+=reject(lambda:bind(actual[:8]+b'\x00\x01'+actual[10:]))
    # Mutate an actual ECJ lambda wrapper's first local-load instruction.
    c=ClassFile(actual)
    for name,proto in c.methods:
        if name.startswith('lambda$') and c.code(name,proto,flags=0x100a)[0][0] in (0x2a,0x1e):
            code,_=c.code(name,proto,flags=0x100a);break
    need(actual.count(code)==1,'ambiguous actual wrapper code')
    n+=reject(lambda:bind(actual.replace(code,bytes([code[0]+1])+code[1:])))
    for t in types:
        row=owner.defs[t];b=row['binding'];target=b['target'];kind=b['handle_kind'];g=work/'decoded/e/e/a'/(row['generated']+'.smali')
        original=g.read_text()
        expected=(reference/(t[1:-1]+'.smali')).read_text()
        def strict(s):
            need(canonical(s,g.stem,t,target,kind)==expected,'wrong D8 definition')
        strict(original)
        # Each 16 adapters tests a mismatched invoke kind and method metadata.
        call='invoke-static' if kind==6 else 'invoke-virtual'
        other='invoke-virtual' if kind==6 else 'invoke-static'
        n+=reject(lambda:strict(original.replace(call,other)))
        n+=reject(lambda:strict(original.replace(target,target.replace('lambda$','wrong$'))))
        n+=reject(lambda:strict(original.replace('return-','nop\n    return-')))
        n+=reject(lambda:live_definition(reference,target,5 if kind==6 else 6))
    print('PASS',n,'shorts callback fail-closed negative cases',flush=True)
    return n
if __name__=='__main__':
    import sys
    check(*map(Path,sys.argv[1:]))
