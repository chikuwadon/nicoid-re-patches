"""Exact scoped reflection semantics of the prior State30 owner.

Compare finite normal and ReflectiveOperationException paths from actual
DEX. The only compiler normalizations are nonescaping 0/1 vararg arrays,
null equivalent to empty reflection varargs, redundant class literals/
static reads (these fields are initialized only in clinit; final scope
gate separately rejects external writes), ignored caught exception locals.
The accepted raw final type is retained unchanged.
"""
from pathlib import Path
import re
T='Le/e/a/SelectionD4$State30;'
F={T+'->get:Ljava/lang/reflect/Method;', T+'->set:Ljava/lang/reflect/Method;'}
CALLS={'Ljava/lang/Class;->getMethod(Ljava/lang/String;[Ljava/lang/Class;)Ljava/lang/reflect/Method;',
       'Ljava/lang/reflect/Method;->invoke(Ljava/lang/Object;[Ljava/lang/Object;)Ljava/lang/Object;',
       'Ljava/lang/Object;-><init>()V'}
METHOD=re.compile(r'(?ms)^\.method [^\n]+\n.*?^\.end method$')
def need(ok,msg):
    if not ok:raise ValueError(msg)
def nd(s):return [x.strip() for x in s.splitlines() if x.strip() and not re.fullmatch(r'\s*\.line \d+',x)]
def methods(s):
    d={}
    for m in METHOD.findall(s):
        sig=m.splitlines()[0];need(sig not in d,'duplicate method');d[sig]=m
    return d
def trace(body):
    rows=nd(body);need(re.fullmatch(r'\.registers \d+',rows[1]),'register directive')
    ins=[];labels={};handlers=[]
    for l in rows[2:-1]:
        if l.startswith(':'):need(l not in labels,'duplicate label');labels[l]=len(ins)
        elif l.startswith('.catch '):
            m=re.fullmatch(r'\.catch Ljava/lang/ReflectiveOperationException; \{(:[^ ]+) \.\. (:[^}]+)\} (:[^ ]+)',l)
            need(m is not None,'unexpected exception handler');handlers.append(m.groups())
        else:
            need(not l.startswith(('.','#')),'unexpected directive')
            ins.append(l.split('    #',1)[0])
    sig=rows[0]
    ctor=' <init>(' in sig
    clinit=' <clinit>(' in sig
    need(len(handlers)==(0 if ctor else 1),'catch scope drift')
    ranges=[tuple(labels[k] for k in triple) for triple in handlers]
    args=sig.split('(',1)[1].split(')',1)[0]
    ps=re.findall(r'L[^;]+;',args);need(''.join(ps)==args,'descriptor')
    e={'p0':('this',)} if ctor else {'p'+str(i):('arg',i) for i in range(len(ps))}
    stack=[(0,e,{},(),None,())];ret=set()
    while stack:
        pc,e,arrays,events,pending,seen=stack.pop()
        need(pc<len(ins) and pc not in seen and len(seen)<120,'loop/fallthrough')
        e=dict(e);arrays=dict(arrays);events=list(events);seen=seen+(pc,)
        op,_,s=ins[pc].partition(' ');a=s.split(', ');n=pc+1
        def g(r):need(r in e,'undefined '+r);return e[r]
        def put(r,v):e[r]=v
        def emit(*v):events.append(tuple(v))
        def branch(cond,lab,when):
            need(lab in labels,'branch label')
            stack.append((labels[lab],e.copy(),arrays.copy(),tuple(events)+(('branch',cond,when),),None,seen))
            stack.append((n,e.copy(),arrays.copy(),tuple(events)+(('branch',cond,not when),),None,seen))
        if op=='move-result-object':
            need(pending is not None,'missing result');put(s,pending);pending=None
        else:
            pending=None
            if op in ('invoke-direct','invoke-virtual'):
                m=re.fullmatch(r'\{([^{}]*)\}, (L[^ ]+;->[^ ]+)',s);need(m is not None,m)
                target=m[2];need(target in CALLS,'unapproved reflection target')
                argv=tuple(g(k) for k in m[1].split(', ') if k)
                if target!='Ljava/lang/Object;-><init>()V':
                    need(len(argv)==3,'wrong reflection ABI')
                    av=argv[-1]
                    if av==('constant',0):av=()
                    else:need(av in arrays,'reflection varargs escaped or undefined');av=arrays[av]
                    argv=argv[:-1]+(('varargs',av),)
                emit('call',op,target,argv)
                catches=[dest for start,end,dest in ranges if start<=pc<end]
                if target!='Ljava/lang/Object;-><init>()V':
                    need(len(catches)==1,'reflection call outside exact catch')
                    stack.append((catches[0],e.copy(),arrays.copy(),tuple(events)+(('caught-reflective-operation',target),),None,seen))
                    pending=('result',len(events)-1)
            elif op in ('const','const/4','const/16','const/high16'):
                dst,v=a;put(dst,('constant',int(v,0)))
            elif op=='const-class':
                dst,v=a;put(dst,('class',v))
            elif op=='const-string':
                dst,v=a;put(dst,('string',v))
            elif op=='new-array':
                dst,sz,typ=a;size=g(sz);need(size in (('constant',0),('constant',1)) and typ in ('[Ljava/lang/Class;','[Ljava/lang/Object;'),'unexpected vararg array')
                key=('array',pc);arrays[key]=tuple(('constant',0) for _ in range(size[1]));put(dst,key)
            elif op=='filled-new-array':
                m=re.fullmatch(r'\{([^{}]*)\}, (\[Ljava/lang/(?:Class|Object);)',s);need(m is not None,'unexpected filled varargs')
                key=('array',pc);arr=tuple(g(k) for k in m[1].split(', ') if k);need(len(arr)<=1,'vararg count');arrays[key]=arr;pending=key
            elif op=='aput-object':
                v,ar,ix=a;k=g(ar);i=g(ix);need(k in arrays and i==('constant',0) and len(arrays[k])==1,'array store')
                arrays[k]=(g(v),)
            elif op=='sget-object':
                dst,f=a;need(f in F and not clinit,'static read');put(dst,('field',f))
            elif op=='sput-object':
                src,f=a;need(f in F and clinit,'static write');emit('write',f,g(src))
            elif op=='check-cast':
                reg,typ=a;emit('cast',g(reg),typ)
            elif op=='move-object':
                put(a[0],g(a[1]))
            elif op=='move-exception':
                put(s,('ignored-exception',))
            elif op in ('if-eqz','if-nez'):
                branch(('zero',g(a[0])),a[1],op=='if-eqz');continue
            elif op in ('goto','goto/16'):
                need(s in labels,'goto label');n=labels[s]
            elif op in ('return-void','return-object'):
                v=g(s) if s else None;need(v not in arrays and v!=('ignored-exception',),'escaping compiler-only value')
                emit('return',op,v);ret.add(tuple(events));continue
            else:raise ValueError('unexpected reflection instruction '+op)
        stack.append((n,e,arrays,tuple(events),pending,seen))
        need(len(stack)<16 and len(ret)<16,'path bound')
    return ret
def verify(generated,accepted,typ=T):
    need(typ==T,'wrong type')
    g=Path(generated).read_text();a=Path(accepted).read_text()
    need(nd(METHOD.sub('',g))==nd(METHOD.sub('',a)),'reflection class ABI')
    need({T+'->'+v for v in re.findall(r'(?m)^\.field static (.+)$',a)}==F,'field declaration scope')
    gm,am=methods(g),methods(a);need(gm.keys()==am.keys() and len(gm)==4,'method ABI')
    count=0
    for sig in gm:
        x,y=trace(gm[sig]),trace(am[sig]);need(x==y,'reflection normal/caught path drift '+sig);count+=len(x)
    print('PASS State30 exact reflection call/argument/exception/field effects:',count,'normal and caught paths',flush=True)
if __name__=='__main__':
    import sys;verify(*sys.argv[1:])
