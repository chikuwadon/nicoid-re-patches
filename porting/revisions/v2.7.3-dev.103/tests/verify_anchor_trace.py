"""Strict path/effect proof of SelectionD4.Anchor; own final-field reads
are pure, constructor writes/arrays and every external read/call retained.
Only equal constants can prune unreachable branch decisions.
"""
from pathlib import Path
import re
T='Le/e/a/SelectionD4$Anchor;'
FIELDS={T+'->'+n+':'+d for n,d in [('a','[I'),('b','[I'),('img','Le/e/a/SelectionD4$Mark;'),('oldState','Ljava/lang/CharSequence;'),('row','Landroid/view/View;'),('target','Landroid/view/View;'),('wasSelected','Z')]}
M=re.compile(r'(?ms)^\.method [^\n]+\n.*?^\.end method$')
def need(ok,msg):
    if not ok:raise ValueError(msg)
def nd(s):return [x.strip() for x in s.splitlines() if x.strip() and not re.fullmatch(r'\s*\.line \d+',x)]
def methods(s):
    ms={}
    for m in M.findall(s):
        sig=m.splitlines()[0];need(sig not in ms,'duplicate method');ms[sig]=m
    return ms
def trace(body):
    rows=nd(body);need(re.fullmatch(r'\.registers \d+',rows[1]),'register directive')
    ins=[];labels={}
    for l in rows[2:-1]:
        if l.startswith(':'):need(l not in labels,'duplicate label');labels[l]=len(ins)
        else:
            need(not l.startswith(('.','#')),'unexpected metadata')
            ins.append(l.split('    #',1)[0])
    args=rows[0].split('(',1)[1].split(')',1)[0]
    ps=re.findall(r'L[^;]+;|[IZ]',args);need(''.join(ps)==args,'arg decode')
    e={'p0':('this',),**{'p'+str(i):('arg',i) for i in range(1,len(ps)+1)}}
    ctor=' <init>(' in rows[0]
    stack=[(0,e,{},(),None,())];result=set()
    while stack:
        pc,e,fields,events,pending,seen=stack.pop()
        need(pc<len(ins) and pc not in seen and len(seen)<160,'loop/fallthrough')
        e=dict(e);fields=dict(fields);events=list(events);seen=seen+(pc,)
        op,_,s=ins[pc].partition(' ');a=s.split(', ');n=pc+1
        def g(r):need(r in e,'uninitialized '+r+' '+ins[pc]);return e[r]
        def put(r,v):e[r]=v
        def emit(*v):events.append(tuple(v))
        def branch(cond,label,when):
            need(label in labels,'unknown branch')
            concrete=None
            if cond[0]=='zero' and cond[1][0]=='constant':concrete=cond[1][1]==0
            if cond[0]=='equal' and cond[1][0]=='constant' and cond[2][0]=='constant':concrete=cond[1]==cond[2]
            if concrete is not None:
                stack.append((labels[label] if concrete==when else n,e.copy(),fields.copy(),tuple(events),None,seen));return
            stack.append((labels[label],e.copy(),fields.copy(),tuple(events)+(('branch',cond,when),),None,seen))
            stack.append((n,e.copy(),fields.copy(),tuple(events)+(('branch',cond,not when),),None,seen))
        if op.startswith('move-result'):
            need(pending is not None and op==('move-result-object' if pending[-1].startswith(('L','[')) else 'move-result'),'result kind')
            put(s,pending);pending=None
        else:
            pending=None
            if op.startswith('invoke-'):
                m=re.fullmatch(r'\{([^{}]*)\}, (L[^ ]+;->[^ ]+)',s);need(m is not None and '/range' not in op,'invoke')
                target=m[2];vals=tuple(g(k) for k in m[1].split(', ') if k)
                emit('call',op,target,vals);ret=target.split(')')[-1]
                if ret!='V':pending=('ret',len(events)-1,ret)
            elif op in ('iget','iget-object','iget-boolean'):
                dst,obj,f=a;v=g(obj)
                if f in FIELDS:
                    need(v==('this',) and (not ctor or f in fields),'own final read')
                    put(dst,fields.get(f,('final',f)))
                else:emit('read',op,v,f);put(dst,('field',len(events)-1,f))
            elif op in ('iput','iput-object','iput-boolean'):
                src,obj,f=a;need(ctor and g(obj)==('this',) and f in FIELDS and f not in fields,'unexpected own final store')
                fields[f]=g(src);emit('write',op,f,fields[f])
            elif op=='sget':
                dst,f=a;emit('static-read',f);put(dst,('static',len(events)-1,f))
            elif op in ('const','const/4','const/16','const/high16'):
                dst,v=a;put(dst,('constant',int(v,0)))
            elif op in ('move','move-object'):
                put(a[0],g(a[1]))
            elif op=='new-array':
                dst,size,desc=a;emit('array',g(size),desc);put(dst,('array',len(events)-1,desc))
            elif op=='new-instance':
                dst,desc=a;emit('allocate',desc);put(dst,('new',len(events)-1,desc))
            elif op=='aget':
                dst,arr,i=a;emit('array-read',g(arr),g(i));put(dst,('element',len(events)-1))
            elif op in ('add-int/2addr','sub-int/2addr'):
                put(a[0],(op.split('/')[0],g(a[0]),g(a[1])))
            elif op in ('add-int','sub-int'):
                put(a[0],(op,g(a[1]),g(a[2])))
            elif op in ('if-eq','if-ne'):
                branch(('equal',g(a[0]),g(a[1])),a[2],op=='if-eq');continue
            elif op in ('if-eqz','if-nez'):
                branch(('zero',g(a[0])),a[1],op=='if-eqz');continue
            elif op=='if-lt':
                branch(('signed-lt',g(a[0]),g(a[1])),a[2],True);continue
            elif op in ('if-lez','if-gtz'):
                branch(('signed-le-zero',g(a[0])),a[1],op=='if-lez');continue
            elif op in ('goto','goto/16'):
                need(s in labels,'invalid goto');n=labels[s]
            elif op=='return-void':
                need(not ctor or set(fields)==FIELDS,'incomplete constructor')
                emit('return');result.add(tuple(events));continue
            else:raise ValueError('unsupported '+op)
        stack.append((n,e,fields,tuple(events),pending,seen))
        need(len(stack)<32 and len(result)<64,'path limit')
    return result
def verify(generated,accepted,typ=T):
    need(typ==T,'scope mismatch')
    g=Path(generated).read_text();a=Path(accepted).read_text()
    need(nd(M.sub('',g))==nd(M.sub('',a)),'class metadata mismatch')
    need({T+'->'+s for s in re.findall(r'(?m)^\.field final (.+)$',a)}==FIELDS,'final field scope')
    gm,am=methods(g),methods(a);need(gm.keys()==am.keys() and len(gm)==4,'method ABI mismatch')
    c=0
    for sig in gm:
        x,y=trace(gm[sig]),trace(am[sig])
        need(x==y,'ordered effect mismatch '+sig)
        c+=len(x)
    print('PASS Selection Anchor constructor/overlay/listener/RTL/Bounds:',c,'paths',flush=True)
if __name__=='__main__':
    import sys
    verify(*sys.argv[1:])
