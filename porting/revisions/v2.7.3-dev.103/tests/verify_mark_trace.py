"""Finite acyclic symbolic evaluation of the current Mark drawable.
Only exact reads of this object's declared final fields are pure.
All Android calls, static reads, constructor stores, external field reads,
float operations, ordered arguments, branches and returns are compared.
"""
import re
from pathlib import Path
T='Le/e/a/SelectionD4$Mark;'
FIELDS={T+'->'+n+':'+d for n,d in [('bg','I'),('fg','I'),('kind','I'),('n','I'),('p','Landroid/graphics/Paint;'),('path','Landroid/graphics/Path;')]}
M=re.compile(r'(?ms)^\.method [^\n]+\n.*?^\.end method$')
def need(ok,msg):
    if not ok:raise ValueError(msg)
def nd(s):return [x.strip() for x in s.splitlines() if x.strip() and not re.fullmatch(r'\s*\.line \d+',x)]
def methods(s):
    a={}
    for m in M.findall(s):
        sig=m.splitlines()[0];need(sig not in a,'duplicate method');a[sig]=m
    return a
def partition(body):
    meta=[];code=[];labels={}
    lines=nd(body)
    need(lines[-1]=='.end method' and re.fullmatch(r'\.registers \d+',lines[1]),'unexpected registers')
    for l in lines[2:-1]:
        if l.startswith(':'):need(l not in labels,'duplicate label');labels[l]=len(code)
        else:
            need(not l.startswith(('.','#')),'unexpected directive')
            code.append(l.split('    #',1)[0])
    return code,labels

def trace(body):
    ins,labels=partition(body);header=body.splitlines()[0];ctor=' <init>(' in header
    args=header.split('(',1)[1].split(')',1)[0];types=re.findall(r'L[^;]+;|I',args);need(''.join(types)==args,'descriptor')
    initial={'p0':('this',),**{'p'+str(i):('arg',i) for i in range(1,len(types)+1)}}
    stack=[(0,initial,{},(),None,())];returns=set()
    while stack:
        pc,e,fields,events,pending,seen=stack.pop()
        need(pc<len(ins) and pc not in seen and len(seen)<220,'loop or fallthrough')
        e=dict(e);fields=dict(fields);events=list(events);seen=seen+(pc,)
        op,_,arg=ins[pc].partition(' ');parts=arg.split(', ');nextpc=pc+1
        def get(r):need(r in e,'undefined register '+r);return e[r]
        def put(r,v):e[r]=v
        def emit(*v):events.append(tuple(v))
        def branch(cond,label,when):
            need(label in labels,'invalid target')
            stack.append((labels[label],e.copy(),fields.copy(),tuple(events)+(('branch',cond,when),),None,seen))
            stack.append((nextpc,e.copy(),fields.copy(),tuple(events)+(('branch',cond,not when),),None,seen))
        if op.startswith('move-result'):
            need(pending is not None and op==('move-result-object' if pending[-1].startswith('L') else 'move-result'),'invalid result')
            put(arg,pending);pending=None
        else:
            pending=None
            if op.startswith('invoke-'):
                mat=re.fullmatch(r'\{([^{}]*)\}, (L[^ ]+;->[^ ]+)',arg);need(mat,'bad invoke')
                regs,target=mat.groups()
                if op.endswith('/range'):
                    span=re.fullmatch(r'v(\d+) \.\. v(\d+)',regs);need(span,'invalid range')
                    rs=['v'+str(i) for i in range(int(span[1]),int(span[2])+1)]
                else:rs=regs.split(', ') if regs else []
                argv=tuple(get(r) for r in rs)
                emit('call',op.removesuffix('/range'),target,argv)
                ret=target.split(')')[-1]
                if ret!='V':pending=('return',len(events)-1,ret)
            elif op in ('iget','iget-object'):
                dst,obj,f=parts;v=get(obj)
                if f in FIELDS:
                    need(v==('this',) and (not ctor or f in fields),'illegal own final field read')
                    put(dst,fields.get(f,('final',f)))
                else:emit('read',op,v,f);put(dst,('value',len(events)-1,f))
            elif op in ('iput','iput-object'):
                value,obj,f=parts;need(ctor and get(obj)==('this',) and f in FIELDS and f not in fields,'illegal final store')
                fields[f]=get(value);emit('write',op,f,fields[f])
            elif op=='new-instance':
                dst,des=parts;emit('allocate',des);put(dst,('object',len(events)-1,des))
            elif op=='sget-object':
                dst,f=parts;emit('static-read',f);put(dst,('static',len(events)-1,f))
            elif op in ('const','const/4','const/16','const/high16'):
                dst,value=parts;put(dst,('constant',int(value,0)))
            elif op=='move-object':
                dst,src=parts;put(dst,get(src))
            elif op=='int-to-float':
                dst,src=parts;put(dst,('int-to-float',get(src)))
            elif op=='div-float/2addr':
                dst,src=parts;put(dst,('div-float',get(dst),get(src)))
            elif op in ('if-ne','if-eq'):
                a,b,dest=parts;branch(('equal',get(a),get(b)),dest,op=='if-eq');continue
            elif op in ('if-nez','if-eqz'):
                a,dest=parts;branch(('zero',get(a)),dest,op=='if-eqz');continue
            elif op in ('goto','goto/16'):
                need(arg in labels,'branch target');nextpc=labels[arg]
            elif op in ('return','return-void'):
                need(not ctor or set(fields)==FIELDS,'incomplete final initialization')
                emit('return',None if not arg else get(arg));returns.add(tuple(events));continue
            else:raise ValueError('unknown operation '+op)
        stack.append((nextpc,e,fields,tuple(events),pending,seen))
        need(len(stack)<=16 and len(returns)<=16,'too many paths')
    return returns

def verify(generated,accepted,typ=T):
    need(typ==T,'wrong type')
    a=Path(accepted).read_text();g=Path(generated).read_text()
    need(nd(M.sub('',g))==nd(M.sub('',a)),'class metadata drift')
    need({T+'->'+s for s in re.findall(r'(?m)^\.field final (.+)$',a)}==FIELDS,'final field scope')
    gm,am=methods(g),methods(a);need(gm.keys()==am.keys() and len(gm)==7,'method ABI drift')
    n=0
    for method in gm:
        x,y=trace(gm[method]),trace(am[method])
        need(x==y,'Mark effect differs '+method)
        n+=len(x)
    print('PASS Mark constructor, geometry, exact draw calls, color, 7 method effects:',n,'paths',flush=True)
if __name__=='__main__':
    import sys
    verify(*sys.argv[1:])
