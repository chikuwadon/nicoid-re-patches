"""Compare Tail's exact finite layout/Insets effects. API26 is minimum.
Only the old API23 branch is removed before symbolic comparison; no other
field reads, ordered operations or API calls may be eliminated."""
from pathlib import Path
import re
T='Le/e/a/PlaylistCatalogD2$Tail;'
M=re.compile(r'(?ms)^\.method [^\n]+\n.*?^\.end method$')
def need(ok,msg):
    if not ok:raise ValueError(msg)
def norm(s):return [x.strip() for x in s.splitlines() if x.strip() and not re.fullmatch(r'\s*\.line \d+',x)]
def methods(s):
    d={}
    for m in M.findall(s):
        sig=m.splitlines()[0];need(sig not in d,'duplicate method');d[sig]=m
    return d
def simplify_old_sdk(body):
    # D8 --min-api 26 provably eliminates this exact guard on API23 method.
    # Preserve all calls/insets null handling on the reachable branch.
    pattern=r'(?m)^    sget (v\d+), Landroid/os/Build\$VERSION;->SDK_INT:I\n\n    const/16 (v\d+), 0x17\n\n    if-lt \1, \2, (:[a-z]+_[0-9a-f]+)\n\n'
    p=re.search(pattern,body);need(p is not None and body.count(p[0])==1,'SDK gate drift')
    # the discarded conditional goes to the same null-insets continuation.
    need(re.search(r'(?m)^    if-eqz v\d+, '+re.escape(p[3])+'$',body[p.end():]),'continuation drift')
    return body.replace(p[0],'',1)
def trace(body):
    rows=norm(body);need(re.fullmatch(r'\.registers \d+',rows[1]),'register directive')
    ins=[];labels={}
    for l in rows[2:-1]:
        if l.startswith(':'):need(l not in labels,'label duplication');labels[l]=len(ins)
        else:
            need(not l.startswith(('.','#')),'unexpected metadata')
            ins.append(l.split('    #',1)[0])
    args=rows[0].split('(',1)[1].split(')',1)[0]
    ps=re.findall(r'\[*L[^;]+;|\[+[ZBSCIF]|[ZBSCIF]',args);need(''.join(ps)==args,'arg decode')
    e={'p'+str(i):('argument',i) for i in range(len(ps)+1)}
    stack=[(0,e,(),None,())];result=set()
    while stack:
        pc,e,events,pending,seen=stack.pop()
        need(pc<len(ins) and pc not in seen and len(seen)<180,'loop/fallthrough')
        e=dict(e);events=list(events);seen=seen+(pc,)
        op,_,s=ins[pc].partition(' ');a=s.split(', ');n=pc+1
        def g(r):need(r in e,'uninitialized register '+r+' '+ins[pc]);return e[r]
        def put(r,v):e[r]=v
        def emit(*ev):events.append(tuple(ev))
        def branch(cond,label,when):
            need(label in labels,'unknown branch')
            stack.append((labels[label],dict(e),tuple(events)+(('branch',cond,when),),None,seen))
            stack.append((n,dict(e),tuple(events)+(('branch',cond,not when),),None,seen))
        if op.startswith('move-result'):
            need(pending is not None and op==('move-result-object' if pending[-1].startswith(('L','[')) else 'move-result'),'result kind')
            put(s,pending);pending=None
        else:
            pending=None
            if op.startswith('invoke-'):
                m=re.fullmatch(r'\{([^{}]*)\}, (L[^ ]+;->[^ ]+)',s);need(m is not None and '/range' not in op,'invoke syntax')
                target=m[2];vals=tuple(g(k) for k in m[1].split(', ') if k)
                emit('call',op,target,vals)
                ret=target.split(')')[-1]
                if ret!='V':pending=('ret',len(events)-1,ret)
            elif op in ('iget','iget-object'):
                dst,obj,f=a;emit('read',op,g(obj),f);put(dst,('field',len(events)-1,f))
            elif op in ('iput','iput-object'):
                src,obj,f=a;emit('write',op,g(obj),f,g(src))
            elif op in ('const','const/4','const/16','const/high16'):
                dst,v=a;put(dst,('constant',int(v,0)))
            elif op in ('move','move-object'):
                put(a[0],g(a[1]))
            elif op=='new-array':
                dst,size,desc=a;emit('array',g(size),desc);put(dst,('array',len(events)-1,desc))
            elif op=='aget':
                dst,arr,i=a;emit('array-read',g(arr),g(i));put(dst,('element',len(events)-1))
            elif op=='instance-of':
                dst,obj,typ=a;emit('instance-of',g(obj),typ);put(dst,('instance-test',len(events)-1))
            elif op=='check-cast':
                obj,typ=a;emit('cast',g(obj),typ)
            elif op in ('add-int/2addr','sub-int/2addr'):
                put(a[0],(op.split('/')[0],g(a[0]),g(a[1])))
            elif op=='add-int' or op=='sub-int':
                put(a[0],(op,g(a[1]),g(a[2])))
            elif op in ('if-eq','if-ne'):
                branch(('equal',g(a[0]),g(a[1])),a[2],op=='if-eq');continue
            elif op in ('if-eqz','if-nez'):
                branch(('zero',g(a[0])),a[1],op=='if-eqz');continue
            elif op in ('if-lez','if-gtz'):
                branch(('signed-le-zero',g(a[0])),a[1],op=='if-lez');continue
            elif op in ('goto','goto/16'):
                need(s in labels,'goto label');n=labels[s]
            elif op in ('return','return-void','return-object'):
                emit('return',op,g(s) if s else None);result.add(tuple(events));continue
            else:raise ValueError('unsupported '+op)
        stack.append((n,e,tuple(events),pending,seen))
        need(len(stack)<32 and len(result)<128,'path limit')
    return result
def verify(generated,accepted,typ=T):
    need(typ==T,'scope mismatch')
    g=Path(generated).read_text();a=Path(accepted).read_text()
    need(norm(M.sub('',g))==norm(M.sub('',a)),'class ABI mismatch')
    gm=methods(g);am=methods(a);need(gm.keys()==am.keys() and len(gm)==4,'method ABI mismatch')
    count=0
    for sig in gm:
        ams=am[sig]
        if sig=='.method update()V':ams=simplify_old_sdk(ams)
        x,y=trace(gm[sig]),trace(ams)
        need(x==y,'ordered action mismatch '+sig)
        count+=len(x)
    print('PASS Tail constructor, Insets registration and geometry calls:',count,'paths',flush=True)
if __name__=='__main__':
    import sys
    verify(*sys.argv[1:])
