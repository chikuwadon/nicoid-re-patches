"""Fast negative tests against actual compiler/D8 proof products."""
import copy,json,tempfile
from pathlib import Path
from zipfile import ZipFile
from owner import need
from shorts_factory_binding import ClassFile
from list_factory_binding import bind_list,corrected_sam,FACTORY,SAM,SUB
from list_callback_owner import canonical,ListCallbackOwner,live_definition,unreserved

def reject(f):
    try:f()
    except (ValueError,KeyError,IndexError):return 1
    raise AssertionError('wrong callback proof was accepted')

def check(root,manifest,reference,work,abi):
    spec=json.loads(manifest.read_text())
    ctor=lambda q,competing=():ListCallbackOwner(root,q,parent=spec['public_parent'],accepted=spec['accepted_candidate'],competing=competing)
    owner=ctor(manifest);types=sorted(owner.defs);n=0
    def bad(edit):
        with tempfile.TemporaryDirectory() as t:
            q=Path(t)/'m.json';m=copy.deepcopy(spec);edit(m);q.write_text(json.dumps(m));return reject(lambda:ctor(q))
    n+=bad(lambda m:m['definitions'].pop(types[0]))
    n+=bad(lambda m:m['definitions'][types[0]].update(generated=m['definitions'][types[1]]['generated']))
    n+=bad(lambda m:m['definitions'][types[0]].update(role=m['definitions'][types[1]]['role']))
    n+=bad(lambda m:m['source'].update(sha256='a'*64))
    n+=bad(lambda m:m['definitions'][types[0]]['binding'].update(target='Le/e/a/NicoidVideoFragment;->reserved()V'))
    n+=reject(lambda:ctor(manifest,{types[0]}))
    with ZipFile(abi) as z:
        sam,sub=z.read(SAM),z.read(SUB)
        n+=reject(lambda:corrected_sam(sam+b'\x00',sub))
        n+=reject(lambda:corrected_sam(sam,sub+b'\x00'))
    actual=(work/'program/e/e/a/ListCallbackFactories.class').read_bytes()
    _,ev=bind_list(actual);need(len(ev)==25,'binding fixture drift')
    n+=reject(lambda:bind_list(actual[:8]+b'\x00\x01'+actual[10:]))
    c=ClassFile(actual,factory=FACTORY)
    for name,proto in c.methods:
        if name.startswith('lambda$') and c.code(name,proto,flags=0x100a)[0][0]==0x2a:
            code,_=c.code(name,proto,flags=0x100a)
            if actual.count(code)==1:break
    need(actual.count(code)==1,'ambiguous actual lambda wrapper')
    n+=reject(lambda:bind_list(actual.replace(code,bytes([code[0]+1])+code[1:])))
    for t in types:
        row=owner.defs[t];b=row['binding'];target=b['target'];kind=b['handle_kind'];g=work/'decoded/e/e/a'/(row['generated']+'.smali')
        original=g.read_text();expected=(reference/(t[1:-1]+'.smali')).read_text()
        def strict(s):need(canonical(s,g.stem,t,target,kind)==expected,'wrong D8 definition')
        strict(original)
        call='invoke-static' if kind==6 else 'invoke-virtual';other='invoke-virtual' if kind==6 else 'invoke-static'
        n+=reject(lambda:strict(original.replace(call,other)))
        n+=reject(lambda:strict(original.replace(target,target.replace('lambda$','wrong$'))))
        n+=reject(lambda:strict(original.replace('return-','nop\n    return-')))
        n+=reject(lambda:live_definition(reference,target,5 if kind==6 else 6))
        n+=reject(lambda:strict(original+'\n# Le/e/a/PopupReturn244;'))
    n+=reject(lambda:unreserved('Le/e/a/VideoTabInlineController248$Child;'))
    print('PASS',n,'list callback/SAM/reserved negative cases',flush=True)
    return n
if __name__=='__main__':
    import sys
    check(*map(Path,sys.argv[1:]))
