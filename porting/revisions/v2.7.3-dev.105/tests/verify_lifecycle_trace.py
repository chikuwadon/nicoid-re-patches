"""Exact symbolic path/effect comparison for the unchanged current lifecycle adapter.

All external calls, mutable reads/writes, casts, branch predicates and
reflection catch paths are preserved. Only register allocation, debug data,
pure constant motion, no-ops, branch layout and fresh local array construction
are normalized. No lifecycle code is executed or shipped by this proof.
"""
import copy,json,re
from pathlib import Path
T='Le/e/a/ModernShorts$2;'
METHOD=re.compile(r'(?ms)^\.method [^\n]+\n.*?^\.end method$')
EXPECTED={'<init>','onActivityCreated','onActivityStarted','onActivityResumed','onActivityPaused',
          'onActivityStopped','onActivitySaveInstanceState','onActivityDestroyed'}

def need(ok,msg):
    if not ok:raise ValueError(msg)
def nd(s):
    return [l.strip().split('    #',1)[0] for l in s.splitlines()
            if l.strip() and not l.strip().startswith(('.line ','#'))]
def methods(s):
    return {x.splitlines()[0]:x for x in METHOD.findall(s)}

def trace(body):
    lines=nd(body);sig=lines[0]
    params=sig.split('(',1)[1].split(')',1)[0];types=re.findall(r'L[^;]+;',params)
    need(''.join(types)==params and lines[1].startswith('.registers '),'unsupported lifecycle ABI')
    total=int(lines[1].split()[1]);param_base=total-len(types)-1
    def norm(r):
        need(re.fullmatch('[vp][0-9]+',r),'bad register '+r)
        v=int(r[1:])+(param_base if r[0]=='p' else 0)
        need(0<=v<total,'out-of-range register');return v
    labels={};ins=[];handlers=[]
    for line in lines[2:-1]:
        if line.startswith(':'):
            need(line not in labels,'duplicate label');labels[line]=len(ins)
        elif line.startswith('.catch '):
            m=re.fullmatch(r'\.catch (Ljava/lang/Exception;) \{(:[^ ]+) \.\. (:[^ ]+)\} (:[^ ]+)',line)
            need(m,'unexpected lifecycle exception region');handlers.append(m.groups())
        else:
            need(not line.startswith('.'),'unsupported lifecycle directive '+line);ins.append(line)
    regions=[(typ,labels[a],labels[b],labels[c]) for typ,a,b,c in handlers]
    def protect(pc):
        hits=[(typ,h) for typ,l,r,h in regions if l<=pc<r]
        need(len(hits)<=1,'overlapping lifecycle catch regions')
        return hits[0] if hits else None
    paths=set();coverage=set();branch_limit=0
    def walk(pc,env,arrays,events,seen,pending=None,exception=None):
        nonlocal branch_limit
        while 0<=pc<len(ins):
            need(pc not in seen,'unexpected lifecycle cycle')
            seen.add(pc);coverage.add(pc)
            cur=pc
            op,_,arg=ins[pc].partition(' ');pc+=1;p=arg.split(', ')
            protected=protect(cur)
            def get(r):
                n=norm(r);need(n in env,'undefined lifecycle register '+r);return env[n]
            def put(r,v):env[norm(r)]=v
            def add(event,can_throw=False):
                events.append((event,protected[0] if protected else None))
                if can_throw and protected:
                    error=('exception',len(events)-1)
                    walk(protected[1],dict(env),copy.deepcopy(arrays),events+[('throw-to-handler',error)],set(seen),exception=error)
            def snapshot(v):
                if v in arrays:return ('array',v,tuple(arrays[v]))
                return v
            def register_values(text,range_flag):
                if range_flag:
                    m=re.fullmatch(r'([vp]\d+) \.\. ([vp]\d+)',text);need(m,'bad range')
                    a,b=map(norm,m.groups());need(a<=b,'bad range order')
                    return tuple(get('v'+str(i)) for i in range(a,b+1))
                return tuple(get(r) for r in text.split(', ')) if text else ()
            if op.startswith('move-result'):
                need(pending is not None,'missing lifecycle call result')
                val,desc=pending
                expected='move-result-object' if desc.startswith(('L','[')) else 'move-result-wide' if desc in ('J','D') else 'move-result'
                need(op==expected,'wrong result category');put(arg,val)
                if op.endswith('-wide'):env[norm(arg)+1]=('wide-high',val)
                pending=None;continue
            pending=None
            if op=='move-exception':
                need(exception is not None,'missing lifecycle caught exception');put(arg,exception);exception=None
            elif op.startswith('invoke-'):
                m=re.fullmatch(r'\{([^{}]*)\}, (L[^ ]+;->[^ ]+)',arg);need(m,'invalid lifecycle invocation')
                regs,target=m.groups();args=tuple(snapshot(v) for v in register_values(regs,op.endswith('/range')))
                add(('invoke',op.removesuffix('/range'),target,args),True)
                desc=target.rsplit(')',1)[1]
                if desc!='V':pending=(('ret',len(events)-1,desc),desc)
            elif op.startswith('iget'):
                dst,reg,field=p;obj=get(reg);add(('read',op,obj,field),True)
                val=('read',len(events)-1,field);put(dst,val)
                if op=='iget-wide':env[norm(dst)+1]=('wide-high',val)
            elif op.startswith('iput'):
                src,reg,field=p;add(('write',op,get(reg),field,get(src)),True)
            elif op=='check-cast':
                reg,typ=p;add(('cast',get(reg),typ),True)
            elif op=='instance-of':
                dst,reg,typ=p;val=('instanceof',get(reg),typ);add(val,True);put(dst,val)
            elif op=='const-class':
                dst,typ=p;add(('class',typ));put(dst,('class',typ))
            elif op.startswith('const-string'):
                dst,val=p;put(dst,json.loads(val))
            elif op.startswith('const'):
                dst,val=p;put(dst,int(val,0))
            elif op.startswith('move'):
                dst,src=p;put(dst,get(src))
            elif op=='add-int/2addr':
                dst,src=p;put(dst,('iadd32',get(dst),get(src)))
            elif op=='new-array':
                dst,size,typ=p;n=get(size);need(isinstance(n,int) and n==2 and typ in ('[Ljava/lang/Class;','[Ljava/lang/Object;'),'unbounded local array')
                add(('new-array',typ,n));a=('array-id',len(events)-1,typ);arrays[a]=[0]*n;put(dst,a)
            elif op=='aput-object':
                src,arr,index=p;a=get(arr);i=get(index);value=get(src)
                need(a in arrays and type(i) is int and 0<=i<len(arrays[a]),'unsafe array store')
                if a[-1]=='[Ljava/lang/Class;':need(isinstance(value,tuple) and value[0]=='class','unsafe class array store')
                arrays[a][i]=value
            elif op.startswith('filled-new-array'):
                m=re.fullmatch(r'\{([^{}]*)\}, (\[Ljava/lang/Object;)',arg);need(m,'unsupported filled array')
                values=register_values(m[1],op.endswith('/range'));need(len(values)==2,'bad filled array')
                add(('new-array',m[2],len(values)));a=('array-id',len(events)-1,m[2]);arrays[a]=list(values);pending=(a,m[2])
            elif op in ('if-eqz','if-nez','if-eq','if-ne'):
                if op.endswith('z'):predicate=('zero',get(p[0]))
                else:predicate=('equal',get(p[0]),get(p[1]))
                truth_at_target=op in ('if-eqz','if-eq')
                branch_limit+=1;need(branch_limit<20000,'lifecycle path explosion')
                for truth in (False,True):
                    walk(labels[p[-1]] if truth==truth_at_target else pc,dict(env),copy.deepcopy(arrays),
                         events+[('branch',predicate,truth)],set(seen))
                return
            elif op.startswith('goto'):pc=labels[arg]
            elif op=='nop':pass
            elif op=='return-void':
                paths.add(tuple(events+[('return-void',)]));return
            else:raise ValueError('unsupported lifecycle opcode '+op)
        raise ValueError('lifecycle fell through')
    env={norm('p0'):('this',)}
    for i,typ in enumerate(types,1):env[norm('p'+str(i))]=('arg',i,typ)
    walk(0,env,{},[],set())
    need(len(coverage)==len(ins),'uncovered lifecycle instruction '+sig+' '+str(set(range(len(ins)))-coverage))
    return paths

def verify(generated,accepted,typ=T):
    need(typ==T,'unsupported lifecycle owner')
    g=Path(generated).read_text();a=Path(accepted).read_text()
    # The original raw definition and enclosing metadata are kept exactly.
    # Top-level JVM projection uses a Java legal binary-name identifier.
    gh=nd(METHOD.sub('',g));ah=nd(METHOD.sub('',a))
    need(gh==['.class '+T,'.super Ljava/lang/Object;','.source "ModernShorts$2.java"',
        '.implements Landroid/app/Application$ActivityLifecycleCallbacks;'],'generated lifecycle hierarchy drift')
    need(ah==['.class '+T,'.super Ljava/lang/Object;','.source "ModernShorts.java"',
        '.implements Landroid/app/Application$ActivityLifecycleCallbacks;',
        '.annotation system Ldalvik/annotation/EnclosingMethod;',
        'value = Le/e/a/ModernShorts;->register(Landroid/content/Context;)V','.end annotation',
        '.annotation system Ldalvik/annotation/InnerClass;','accessFlags = 0x0','name = null','.end annotation'],
        'existing lifecycle enclosing ABI drift')
    gm,am=methods(g),methods(a)
    need(gm.keys()==am.keys() and {k.split()[-1].split('(')[0] for k in am}==EXPECTED,'lifecycle method ABI drift')
    total=0
    for sig in am:
        x=trace(am[sig]);y=trace(gm[sig])
        if x!=y:
            # shortest divergent trace for diagnosis
            a1=min(x-y,key=len) if x-y else ();b1=min(y-x,key=len) if y-x else ()
            for i,(j,k) in enumerate(zip(a1,b1)):
                if j!=k:print('first divergence',i,repr(j),repr(k));break
        need(x==y,'lifecycle effect/branch/exception path drift '+sig)
        total+=len(x)
    print('PASS lifecycle complete exact symbolic branch/call/mutation/exception coverage',total,'paths')
