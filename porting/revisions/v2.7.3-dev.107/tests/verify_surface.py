"""Current SelectionSurface Java/DEX equivalence, with approved runtime raw retained.

Register locations, pure constants, labels, shared returns and redundant goto
are the only general differences normalized. All reads/writes (including
arrays), allocations, numeric operations, call arguments/result categories,
returns, branch outcomes and protected throwing operations are checked.
No Android behavior is approximated by making a boundary call pure.
"""
import json,re,sys
from pathlib import Path
T='Le/e/a/SelectionSurface263;'
METHOD=re.compile(r'(?ms)^\.method [^\n]+\n.*?^\.end method$')
def need(ok,msg):
    if not ok:raise ValueError(msg)
def nd(s):
    return [l.strip().split('    #',1)[0] for l in s.splitlines() if l.strip() and not l.strip().startswith(('.line ','#'))]
def methods(s):
    out={}
    for body in METHOD.findall(s):
        sig=body.splitlines()[0]
        need(sig not in out,'duplicate method');out[sig]=body
    return out
def trace(body):
    lines=nd(body);sig=lines[0]
    params=sig.split('(',1)[1].split(')',1)[0]
    types=re.findall(r'\[*(?:L[^;]+;|[ZBCSIFJD])',params)
    static=' static ' in sig
    need(''.join(types)==params and all(t not in ('J','D') for t in types) and lines[1].startswith('.registers '),'unsupported surface ABI '+sig)
    total=int(lines[1].split()[1]);base=total-len(types)-(not static)
    def norm(r):
        need(re.fullmatch('[vp][0-9]+',r),'bad register '+r)
        n=int(r[1:])+(base if r[0]=='p' else 0)
        need(0<=n<total,'out-of-range register');return n
    labels={};ins=[];handlers=[]
    for line in lines[2:-1]:
        if line.startswith(':'):
            need(line not in labels,'duplicate label');labels[line]=len(ins)
        elif line.startswith('.catch'):
            m=re.fullmatch(r'\.catch(?: (Ljava/lang/(?:RuntimeException|LinkageError);)|all) \{(:[^ ]+) \.\. (:[^ ]+)\} (:[^ ]+)',line)
            need(m,'unexpected surface exception region '+line);handlers.append(m.groups())
        else:
            need(not line.startswith('.'),'unsupported surface directive '+line);ins.append(line)
    regions=[(typ or 'all',labels[a],labels[b],labels[c]) for typ,a,b,c in handlers]
    def protect(pc):
        hits=[(typ,h) for typ,l,r,h in regions if l<=pc<r]
        need(len(hits)==len({t for t,h in hits}),'duplicate/overlapping catch type')
        return hits
    paths=set();coverage=set();branch_limit=0
    def walk(pc,env,events,seen,pending=None,exception=None):
        nonlocal branch_limit
        while 0<=pc<len(ins):
            need(pc not in seen,'unexpected surface cycle')
            seen.add(pc);coverage.add(pc)
            cur=pc;op,_,arg=ins[pc].partition(' ');pc+=1;p=arg.split(', ')
            protected=protect(cur)
            def get(r):
                n=norm(r);need(n in env,'undefined surface register '+r);return env[n]
            def put(r,v):env[norm(r)]=v
            def add(event,can_throw=False):
                events.append((event,tuple(t for t,h in protected)))
                if can_throw:
                    for typ,handler in protected:
                        error=('exception',len(events)-1,typ)
                        walk(handler,dict(env),events+[('throw-to-handler',error)],set(seen),exception=error)
            def register_values(text,range_flag):
                if range_flag:
                    m=re.fullmatch(r'([vp]\d+) \.\. ([vp]\d+)',text);need(m,'bad range')
                    a,b=map(norm,m.groups());need(a<=b,'bad range order')
                    return tuple(get('v'+str(i)) for i in range(a,b+1))
                return tuple(get(r) for r in text.split(', ')) if text else ()
            if op.startswith('move-result'):
                need(pending is not None,'missing surface result')
                val,desc=pending
                expected='move-result-object' if desc.startswith(('L','[')) else 'move-result-wide' if desc in ('J','D') else 'move-result'
                need(op==expected and not op.endswith('-wide'),'wrong result category');put(arg,val)
                pending=None;continue
            pending=None
            if op=='move-exception':
                need(exception is not None,'missing surface caught exception');put(arg,exception);exception=None
            elif op.startswith('invoke-'):
                m=re.fullmatch(r'\{([^{}]*)\}, (L[^ ]+;->[^ ]+)',arg);need(m,'invalid surface invocation '+arg)
                regs,target=m.groups();args=register_values(regs,op.endswith('/range'))
                add(('invoke',op.removesuffix('/range'),target,args),True)
                desc=target.rsplit(')',1)[1]
                if desc!='V':pending=(('ret',len(events)-1,desc),desc)
            elif op.startswith('iget'):
                dst,reg,field=p;add(('read',op,get(reg),field),True);put(dst,('read',len(events)-1,field))
            elif op.startswith('iput'):
                src,reg,field=p;add(('write',op,get(reg),field,get(src)),True)
            elif op.startswith('sget'):
                dst,field=p;add(('read-static',op,field),True);put(dst,('read-static',len(events)-1,field))
            elif op=='check-cast':
                reg,typ=p;add(('cast',get(reg),typ),True)
            elif op=='instance-of':
                dst,reg,typ=p;val=('instanceof',get(reg),typ);add(val,True);put(dst,val)
            elif op=='new-instance':
                dst,typ=p;add(('new-instance',typ),True);put(dst,('new',len(events)-1,typ))
            elif op=='new-array':
                dst,size,typ=p;add(('new-array',typ,get(size)),True);put(dst,('new-array',len(events)-1,typ))
            elif op.startswith('aget'):
                dst,arr,index=p;add(('array-read',op,get(arr),get(index)),True);put(dst,('array-read',len(events)-1))
            elif op.startswith('aput'):
                value,arr,index=p;add(('array-write',op,get(arr),get(index),get(value)),True)
            elif op.startswith('const-string'):
                dst,val=p;put(dst,json.loads(val))
            elif re.fullmatch(r'const(?:/4|/16|/high16)?',op):
                dst,val=p;put(dst,int(val,0))
            elif op.startswith('move'):
                dst,src=p;put(dst,get(src))
            elif op=='int-to-float':
                dst,src=p;put(dst,(op,get(src)))
            elif op in ('cmpl-float','cmpg-float'):
                dst,a,b=p;put(dst,(op,get(a),get(b)))
            elif re.fullmatch(r'(?:add|sub|mul|div|or)-(?:int|float)(?:/2addr)?',op):
                op0=op.removesuffix('/2addr')
                if op.endswith('/2addr'):dst,b=p;a=dst
                else:dst,a,b=p
                x,y=get(a),get(b)
                # Integer OR only; deliberately do not reassociate floating arithmetic.
                if op0=='or-int':x,y=sorted([x,y],key=repr)
                value=(op0,x,y)
                if op0=='div-int':add(('division',x,y),True)
                put(dst,value)
            elif op in ('if-eqz','if-nez','if-eq','if-ne','if-lez','if-gtz','if-ltz','if-gez','if-le','if-gt','if-lt','if-ge'):
                if op in ('if-eqz','if-nez'):predicate=('zero',get(p[0]));truth_at_target=op=='if-eqz'
                elif op in ('if-eq','if-ne'):predicate=('equal',*sorted([get(p[0]),get(p[1])],key=repr));truth_at_target=op=='if-eq'
                elif op.endswith('z'):
                    baseop=op[3:-1];kind='le' if baseop in ('le','gt') else 'lt';predicate=(kind,get(p[0]),0);truth_at_target=baseop==kind
                else:
                    baseop=op[3:];kind='le' if baseop in ('le','gt') else 'lt';predicate=(kind,get(p[0]),get(p[1]));truth_at_target=baseop==kind
                branch_limit+=1;need(branch_limit<200000,'surface path explosion')
                for truth in (False,True):
                    walk(labels[p[-1]] if truth==truth_at_target else pc,dict(env),events+[('branch',predicate,truth)],set(seen))
                return
            elif op.startswith('goto'):pc=labels[arg]
            elif op=='return-void':paths.add(tuple(events+[('return-void',)]));return
            elif op in ('return','return-object'):paths.add(tuple(events+[(op,get(arg))]));return
            elif op=='throw':paths.add(tuple(events+[('throw',get(arg))]));return
            else:raise ValueError('unsupported surface opcode '+op)
        raise ValueError('surface fell through')
    env={}
    start=0
    if not static:env[norm('p0')]=('this',);start=1
    for i,typ in enumerate(types,start):env[norm('p'+str(i))]=('arg',i,typ)
    walk(0,env,[],set())
    need(len(coverage)==len(ins),'uncovered surface instruction '+sig+' '+str(set(range(len(ins)))-coverage))
    return paths

def verify(generated,accepted):
    g=Path(generated).read_text();a=Path(accepted).read_text()
    need(nd(METHOD.sub('',g))==nd(METHOD.sub('',a)),'surface hierarchy/fields/metadata drift')
    gm,am=methods(g),methods(a);need(gm.keys()==am.keys() and len(gm)==22,'complete surface 22-method ABI drift')
    counts={'exact':0,'symbolic_methods':0,'symbolic_paths':0}
    for sig in am:
        if nd(am[sig])==nd(gm[sig]):counts['exact']+=1;continue
        x,y=trace(am[sig]),trace(gm[sig])
        if x!=y:
            old=min(x-y,key=len) if x-y else ();new=min(y-x,key=len) if y-x else ()
            for i,(j,k) in enumerate(zip(old,new)):
                if j!=k:print('first divergence',sig,i,repr(j),repr(k));break
            print('paths',len(x),len(y),'new only',len(y-x),'old only',len(x-y))
        need(x==y,'surface effect/branch/exception path drift '+sig)
        counts['symbolic_methods']+=1;counts['symbolic_paths']+=len(x)
    print('PASS complete current SelectionSurface all 22 methods',counts)
    return counts
if __name__=='__main__':verify(*sys.argv[1:])
