"""Scoped proof for the four reconstructed adapters, preserving the accepted raw definitions.

Compare every observable call, object allocation, cast, field read/write and
return on every acyclic branch path, with symbolic input values. Reject unknown
instructions, loops, changed ABI or unlisted method bodies. The only library
canonicalization is D8's known Collections.emptyList -> EMPTY_LIST rewrite in
the source-pinned Cards constructor. Final output remains the original exact
definition, including debug data, access flags and compiler annotations.
"""
import re
from pathlib import Path
import importlib.util,hashlib

CARDS='Le/e/a/ShortsBrowser$Cards;'
ROWS='Le/e/a/ShortsBrowser$OrderRows;'
SCROLL='Le/e/a/ShortsBrowser$1;'
LABELS='Le/e/a/PlaylistCatalogD2$Labels;'
REORDER='Le/e/a/CatalogReorder98$1;'
CATALOG1='Le/e/a/PlaylistCatalogD2$1;'
CATALOG2='Le/e/a/PlaylistCatalogD2$2;'
CATALOG3='Le/e/a/PlaylistCatalogD2$3;'
CATALOG4='Le/e/a/PlaylistCatalogD2$4;'
MARK='Le/e/a/SelectionD4$Mark;'
TAIL='Le/e/a/PlaylistCatalogD2$Tail;'
ANCHOR='Le/e/a/SelectionD4$Anchor;'
STATE30='Le/e/a/SelectionD4$State30;'
TOOLS='Le/e/a/PlaylistCatalogD2$Tools;'
SCOPE={
 TOOLS:{'<init>','button','cell','fit','ht','loose','onLayout','onMeasure'},
 ANCHOR:{'<init>','clear','position','onLayoutChange'},
 STATE30:{'<clinit>','<init>','get','set'},
 TAIL:{'<init>','onApplyWindowInsets','onLayoutChange','update'},
 MARK:{'<init>','draw','getIntrinsicHeight','getIntrinsicWidth','getOpacity','setAlpha','setColorFilter'},
 CARDS:{'<init>','getCount','getItem','getItemId','getView'},
 ROWS:{'getCount','getItem','getItemId','getView'},
 SCROLL:{'onScroll'},
 LABELS:{'getView'},
 REORDER:{'onItemSelected'},
 CATALOG1:{'onClick'},
 CATALOG2:{'onTextChanged'},
 CATALOG3:{'onEditorAction'},
 CATALOG4:{'onClick'},
}
METHOD=re.compile(r'(?ms)^\.method [^\n]+\n.*?^\.end method$')
REG=r'[vp][0-9]+'
def need(ok,msg):
    if not ok:raise ValueError(msg)
def nd(text):
    return [s.strip() for s in text.splitlines() if s.strip() and not re.fullmatch(r'\s*\.line \d+',s)]
def normalized_abi(text,typ):
    if typ==REORDER:
        # Preserve preexisting compiler MethodParameters metadata for the
        # enclosing-instance constructor parameter. No declaration other
        # than this exact annotation may be normalized.
        anchor='.method constructor <init>(Le/e/a/CatalogReorder98;)V\n    .registers 2\n'
        annotation='    .annotation system Ldalvik/annotation/MethodParameters;\n        accessFlags = {\n            0x8010\n        }\n        names = {\n            null\n        }\n    .end annotation\n'
        need(text.count(anchor)==1 and 'Ldalvik/annotation/MethodParameters;' not in text,'reorder constructor metadata drift')
        return text.replace(anchor,anchor+annotation,1)
    if typ!=SCROLL:return text
    # Only these three capture flags and the compiler-only empty source
    # constructor signature differ. Keep the approved original metadata.
    for field,desc in [('home','Le/e/a/ModernShorts$Home;'),('host','Landroid/app/Activity;'),('state','Le/e/a/ModernShorts$State;')]:
        a='.field private final synthetic val$'+field+':'+desc
        b='.field final synthetic val$'+field+':'+desc
        need(text.count(a)==1 and text.count(b)==0,'anonymous capture metadata drift')
        text=text.replace(a,b,1)
    anchor='.method constructor <init>(Landroid/app/Activity;Le/e/a/ModernShorts$State;Le/e/a/ModernShorts$Home;)V\n    .registers 4\n'
    need(text.count(anchor)==1 and 'Ldalvik/annotation/Signature;' not in text,'anonymous constructor source annotation drift')
    return text.replace(anchor,anchor+'    .annotation system Ldalvik/annotation/Signature;\n        value = {\n            "()V"\n        }\n    .end annotation\n',1)

def methods(text):
    items={}
    for m in METHOD.findall(text):
        sig=m.splitlines()[0]
        need(sig not in items,'duplicate method')
        items[sig]=m
    return items

def partition(body):
    """Exact metadata plus acyclic executable lines; no other directives."""
    header=[];ins=[];labels={};annotation=0
    for line in nd(body)[1:-1]:
        if line.startswith('.registers '):continue
        if line.startswith('.annotation '):annotation+=1
        if annotation:
            header.append(line)
            if line=='.end annotation':annotation-=1
            continue
        if line.startswith('#'):header.append(line);continue
        if line.startswith(':'):
            need(line not in labels,'duplicate label');labels[line]=len(ins);continue
        need(not line.startswith('.'),'unsupported instruction metadata '+line)
        ins.append(line.split('    #',1)[0])
    need(annotation==0,'incomplete annotation')
    return header,ins,labels

def trace(body,typ):
    header,ins,labels=partition(body)
    declared=body.splitlines()[0];name=declared.rsplit(' ',1)[-1].split('(')[0]
    # An input register is initialized only for declared arguments (this +
    # descriptor words). No use of undefined local or wide continuation.
    args=declared.split('(',1)[1].split(')',1)[0]
    types=re.findall(r'\[*L[^;]+;|\[+[ZBSCIJFD]|[ZBSCIJFD]',args)
    need(''.join(types)==args,'bad descriptor')
    env={'p0':('param',0)};i=1
    for t in types:
        env['p'+str(i)]=('param',i);i+=1
        if t in ('J','D'):env['p'+str(i)]=('word2',i);i+=1
    stack=[(0,env,(),None,())];results=set()
    while stack:
        pc,e,events,pending,visited=stack.pop()
        need(pc<len(ins) and pc not in visited and len(visited)<80,'loop/fallthrough')
        e=dict(e);events=list(events);visited=visited+(pc,)
        line=ins[pc];op,_,arg=line.partition(' ');nextpc=pc+1
        def get(r):
            need(r in e,'uninitialized register '+r+' '+line);return e[r]
        def put(r,v):e[r]=v
        def ev(*a):events.append(tuple(a))
        def parts():return arg.split(', ')
        def branch(condition,t,f):
            need(t in labels,'unknown branch label')
            stack.append((labels[t],dict(e),tuple(events)+(('branch',condition,True),),None,visited))
            stack.append((f,dict(e),tuple(events)+(('branch',condition,False),),None,visited))
        if op.startswith('move-result'):
            need(pending is not None,'missing invoke result');value,kind=pending
            need(op==('move-result-object' if kind=='object' else 'move-result-wide' if kind=='wide' else 'move-result'),'invoke result type drift')
            put(arg,value);pending=None
        else:
            pending=None
            if op.startswith('invoke-'):
                m=re.fullmatch(r'\{([^{}]*)\}, (L[^ ]+;->[^ ]+)',arg)
                need(m is not None and '/range' not in op,'unsupported invoke')
                regs,target=m.groups();argv=tuple(get(x) for x in regs.split(', ') if x)
                if typ==CARDS and name=='<init>' and op=='invoke-static' and target=='Ljava/util/Collections;->emptyList()Ljava/util/List;' and not argv:
                    ev('empty-list');pending=(('empty-list',),'object')
                else:
                    ev('call',op,target,argv)
                    ret=target.split(')')[-1]
                    if ret!='V':
                        pending=(('result',len(events)-1),'object' if ret.startswith(('L','[')) else 'wide' if ret in ('J','D') else 'scalar')
            elif op.startswith('iget'):
                dst,obj,field=parts();value=('field',get(obj),field)
                ev('read',op,get(obj),field);put(dst,value)
            elif op.startswith('iput'):
                src,obj,field=parts();ev('write',op,get(obj),field,get(src))
            elif op=='sget-object' and typ==CARDS and name=='<init>' and parts()[1]=='Ljava/util/Collections;->EMPTY_LIST:Ljava/util/List;':
                ev('empty-list');put(parts()[0],('empty-list',))
            elif op=='new-instance':
                dst,desc=parts();v=('new',desc,len(events));ev('allocate',desc);put(dst,v)
            elif op=='check-cast':
                r,desc=parts();ev('cast',get(r),desc)
            elif op=='instance-of':
                dst,src,desc=parts();put(dst,('instance-of',get(src),desc))
            elif op=='int-to-long':
                dst,src=parts();put(dst,('widen-signed-int',get(src)))
            elif op.startswith('const/4') or op.startswith('const/16') or op in ('const','const/high16'):
                dst,raw=parts();put(dst,('constant',int(raw,0)))
            elif op=='add-int/2addr':
                dst,src=parts();put(dst,('add32',get(dst),get(src)))
            elif op=='add-int/lit8':
                dst,src,raw=parts();put(dst,('add32',get(src),('constant',int(raw,0))))
            elif op in ('if-eqz','if-nez'):
                r,lab=parts();cond=('zero',get(r))
                if op=='if-eqz':branch(cond,lab,nextpc)
                else:
                    need(lab in labels,'unknown label')
                    stack.append((labels[lab],dict(e),tuple(events)+(('branch',cond,False),),None,visited))
                    stack.append((nextpc,dict(e),tuple(events)+(('branch',cond,True),),None,visited))
                continue
            elif op in ('if-eq','if-ne'):
                a,b,lab=parts();cond=('equal',get(a),get(b))
                if op=='if-eq':branch(cond,lab,nextpc)
                else:
                    need(lab in labels,'unknown label')
                    stack.append((labels[lab],dict(e),tuple(events)+(('branch',cond,False),),None,visited))
                    stack.append((nextpc,dict(e),tuple(events)+(('branch',cond,True),),None,visited))
                continue
            elif op=='if-lt':
                a,b,lab=parts();branch(('signed-lt',get(a),get(b)),lab,nextpc);continue
            elif op in ('goto','goto/16','goto/32'):
                need(arg in labels,'unknown goto');nextpc=labels[arg]
            elif op in ('return','return-object','return-wide','return-void'):
                ev('return',op,get(arg) if arg else None);results.add(tuple(events));continue
            else:raise ValueError('unsupported adapter operation '+line)
        stack.append((nextpc,e,tuple(events),pending,visited))
        need(len(stack)<=16 and len(results)<=16,'adapter path limit')
    need(results,'no returning path')
    return header,results

def verify(generated,accepted,typ):
    need(typ in SCOPE,'unapproved adapter type')
    if typ==TOOLS:
        proof=Path(__file__).with_name('verify_tools_trace.py')
        need(hashlib.sha256(proof.read_bytes()).hexdigest()=='65bab5c32a182ca99c6b9b78e87946ecbad3e0763c18aaa92680228bd5924e68','Tools proof SHA')
        spec=importlib.util.spec_from_file_location('exact_tools_trace',proof)
        module=importlib.util.module_from_spec(spec);spec.loader.exec_module(module)
        module.verify(generated,accepted,typ);return
    if typ==ANCHOR:
        proof=Path(__file__).resolve().parents[2]/'v2.7.3-dev.103/tests/verify_anchor_trace.py'
        need(hashlib.sha256(proof.read_bytes()).hexdigest()=='435474e785f3edb99e4483d4119638fb611a6a15fc357ee0b0496f5245e4876a','ANCHOR proof SHA')
        spec=importlib.util.spec_from_file_location('exact_anchor_trace',proof)
        module=importlib.util.module_from_spec(spec);spec.loader.exec_module(module)
        module.verify(generated,accepted,typ);return

    if typ==STATE30:
        proof=Path(__file__).resolve().parents[2]/'v2.7.3-dev.103/tests/verify_state30_trace.py'
        need(hashlib.sha256(proof.read_bytes()).hexdigest()=='44ffd812c00aeb820fd932453d582a7a9018b0e53830b995626368ab54a53799','STATE30 proof SHA')
        spec=importlib.util.spec_from_file_location('exact_state30_trace',proof)
        module=importlib.util.module_from_spec(spec);spec.loader.exec_module(module)
        module.verify(generated,accepted,typ);return
    if typ==TAIL:
        proof=Path(__file__).resolve().parents[2]/'v2.7.3-dev.103/tests/verify_tail_trace.py'
        need(hashlib.sha256(proof.read_bytes()).hexdigest()=='fea2057a7368d69ee2d3a3030677c41e5a9f7f3f943f884749f869bd6378f8e3','Tail proof SHA')
        spec=importlib.util.spec_from_file_location('exact_tail_trace',proof)
        module=importlib.util.module_from_spec(spec);spec.loader.exec_module(module)
        module.verify(generated,accepted,typ);return
    if typ==MARK:
        proof=Path(__file__).resolve().parents[2]/'v2.7.3-dev.103/tests/verify_mark_trace.py'
        need(hashlib.sha256(proof.read_bytes()).hexdigest()=='7e68427a81b44d6c327f52833686e97e854a329bb1c4ba04601b2af56763e600','Mark proof SHA')
        spec=importlib.util.spec_from_file_location('exact_mark_trace',proof)
        module=importlib.util.module_from_spec(spec);spec.loader.exec_module(module)
        module.verify(generated,accepted,typ);return
    g=normalized_abi(Path(generated).read_text(),typ);a=Path(accepted).read_text()
    need(typ in g.splitlines()[0] and typ in a.splitlines()[0],'wrong adapter class')
    gm,am=methods(g),methods(a);need(gm.keys()==am.keys(),'method ABI drift')
    need(nd(METHOD.sub('',g))==nd(METHOD.sub('',a)),'class/field/annotation ABI drift')
    paths=0
    for sig,m in gm.items():
        n=sig.rsplit(' ',1)[-1].split('(')[0]
        if n not in SCOPE[typ]:
            need(nd(m)==nd(am[sig]),'unreviewed adapter method '+sig)
        else:
            x,y=trace(m,typ),trace(am[sig],typ)
            need(x==y,'observed adapter semantics differ '+sig)
            paths+=len(x[1])
    print('PASS exact adapter symbolic calls/fields/branches/returns and preserved binary metadata',typ,paths,'paths',flush=True)
if __name__=='__main__':
 import sys
 verify(*sys.argv[1:])
