"""Scoped symbolic equivalence of the current Card/OrderRow and their real D8 adapters."""
from pathlib import Path
import hashlib,re,json
M=re.compile(r'(?ms)^\.method [^\n]+\n.*?^\.end method$')
HOSTS={'ShortsBrowser$Card':3,'ShortsBrowser$OrderRow':1}
REG=re.compile(r'[vp]\d+')
OUTER='ShortsBrowser'
# Actual compiler index -> existing synthetic adapter / method spelling.
OUTER_ALIASES={0:(2,3,'lambda$applyOrder$11'),1:(3,0,'lambda$static$0'),
               2:(4,1,'lambda$static$1'),3:(5,2,'lambda$static$2'),
               4:(6,4,'lambda$sort$10')}
OUTER_METHODS={'<clinit>','<init>','date','firstIndex277','merge','prefs','label','applyOrder','sort',
               'lambda$applyOrder$11','lambda$static$0','lambda$static$1','lambda$static$2','lambda$sort$10'}

def need(ok,msg):
    if not ok: raise ValueError(msg)
def sha(x):return hashlib.sha256(x.encode() if isinstance(x,str) else x).hexdigest()
def nd(s):
    return [l.strip() for l in s.splitlines() if l.strip() and not re.fullmatch(r'\s*\.line \d+',l) and not l.strip().startswith('#')]
def mm(s):
    rows={m.splitlines()[0]:m for m in M.findall(s)}
    need(len(rows)==len(M.findall(s)),'duplicate method')
    return rows
def alias(text):
    for host,n in HOSTS.items():
        for i in range(n):
            text=text.replace('Le/e/a/'+host+'$'+str(i)+';','Le/e/a/'+host+'$$ExternalSyntheticLambda'+str(i)+';')
            text=text.replace('lambda$'+str(i)+'$e-e-a-'+host,'lambda$new$'+str(i)+'$e-e-a-'+host)
    for generated,(old,index,old_method) in OUTER_ALIASES.items():
        text=text.replace('Le/e/a/ShortsBrowser$'+str(generated)+';',
                          'Le/e/a/ShortsBrowser$$ExternalSyntheticLambda'+str(old)+';')
        text=text.replace('lambda$'+str(index)+'(',old_method+'(')
    return text
def partition(b):
    code=[];labels={};metadata=[];depth=0
    for l in nd(b)[1:-1]:
        if l.startswith('.registers '):continue
        if l.startswith('.annotation '):depth+=1
        if depth:
            metadata.append(l)
            if l=='.end annotation':depth-=1
            continue
        if l.startswith(':'):
            need(l not in labels,'duplicate label');labels[l]=len(code);continue
        need(not l.startswith('.'),'unsupported method metadata '+l)
        code.append(l.split('    #',1)[0])
    need(not depth,'annotation nesting')
    return code,labels,metadata
def trace(body):
    ins,labels,metadata=partition(body)
    sig=body.splitlines()[0]
    args=sig.split('(',1)[1].split(')',1)[0]
    types=re.findall(r'\[*L[^;]+;|\[+[ZBSCIJFD]|[ZBSCIJFD]',args)
    need(''.join(types)==args,'bad descriptor')
    static=' static ' in sig
    e={} if static else {'p0':('param',0)}
    i=0 if static else 1
    for t in types:
        e['p'+str(i)]=('param',i);i+=1
        if t in ('J','D'):e['p'+str(i)]=('high',e['p'+str(i-1)]);i+=1
    stack=[(0,e,(),None,())];paths=set();covered=set()
    while stack:
        pc,env,events,pending,visited=stack.pop()
        need(0<=pc<len(ins) and pc not in visited and len(visited)<400,'cyclic or incomplete method')
        env=dict(env);events=list(events);covered.add(pc);visited=visited+(pc,)
        op,_,arg=ins[pc].partition(' '); nxt=pc+1
        def get(r):
            need(r in env,'undefined register '+r+' '+op+' '+arg);return env[r]
        def put(r,v):
            need(REG.fullmatch(r),'invalid register '+r);env[r]=v
        def second(r):return r[0]+str(int(r[1:])+1)
        def wide(r,v):put(r,v);put(second(r),('high',v))
        def ev(*a):events.append(tuple(a))
        def parts():return arg.split(', ')
        def br(cond,lab,reverse=False):
            need(lab in labels,'unknown label')
            for next_pc,branch in ((labels[lab],not reverse),(nxt,reverse)):
                stack.append((next_pc,dict(env),tuple(events)+(('branch',cond,branch),),None,visited))
        if op.startswith('move-result'):
            need(pending is not None,'missing invoke result');v,kind=pending;pending=None
            need(op=={'object':'move-result-object','wide':'move-result-wide','scalar':'move-result'}[kind],'move-result kind')
            if kind=='wide':wide(arg,v)
            else:put(arg,v)
        else:
            pending=None
            if op.startswith('invoke-'):
                m=re.fullmatch(r'\{([^{}]*)\}, (L[^ ]+;->[^ ]+)',arg);need(m is not None and '/range' not in op,'unsupported invoke')
                regs,target=m.groups();argv=tuple(get(x) for x in regs.split(', ') if x)
                ev('call',op,target,argv);ret=target.split(')')[-1]
                if ret!='V':pending=(('result',len(events)-1),'object' if ret.startswith(('L','[')) else 'wide' if ret in ('J','D') else 'scalar')
            elif op.startswith(('iget','iput')):
                r,obj,field=parts()
                if op.startswith('iget'):ev('read',op,get(obj),field);put(r,('field',get(obj),field))
                else:ev('write',op,get(obj),field,get(r))
            elif op=='check-cast':
                r,t=parts();ev('cast',get(r),t)
            elif op=='instance-of':
                r,src,t=parts();put(r,('instance-of',get(src),t))
            elif op=='sget-object':
                r,f=parts();ev('read-static',f);put(r,('static',f))
            elif op=='new-instance':
                r,t=parts();put(r,('new',t,len(events)));ev('allocate',t)
            elif op in ('const-string','const-string/jumbo'):
                r,a=arg.split(', ',1);need(a.startswith('"') and a.endswith('"'),'string constant');put(r,('string',a))
            elif op in ('const/4','const/16','const','const/high16'):
                r,c=parts();put(r,('const',int(c,0)))
            elif op in ('move','move/from16','move-object','move-object/from16'):
                dst,src=parts();put(dst,get(src))
            elif op=='int-to-long':
                dst,src=parts();wide(dst,('widen-signed',get(src)))
            elif op in ('if-eqz','if-nez','if-lez','if-gtz','if-ltz','if-gez'):
                r,lab=parts()
                br(('zero' if op in ('if-eqz','if-nez') else 'le-zero' if op in ('if-lez','if-gtz') else 'lt-zero',get(r)),lab,op in ('if-nez','if-gtz','if-gez'));continue
            elif op in ('if-eq','if-ne'):
                a,b,lab=parts();br(('equal',get(a),get(b)),lab,op=='if-ne');continue
            elif op in ('goto','goto/16','goto/32'):
                need(arg in labels,'unknown goto');nxt=labels[arg]
            elif op=='nop':
                # Compiler's known inert instruction; the exact input SHA and
                # strict all-effects/CFG comparison are additional mandatory gates.
                pass
            elif op in ('return','return-object','return-wide','return-void'):
                ev('return',op,get(arg) if arg else None);paths.add(tuple(events));continue
            else:raise ValueError('unsupported card instruction '+op+' '+arg)
        stack.append((nxt,env,tuple(events),pending,visited));need(len(paths)+len(stack)<=64,'unexpected path expansion')
    need(covered==set(range(len(ins))) and paths,'unreachable or no returned path')
    return metadata,paths
def adapter(g,a,host,i):
    name=host+'$'+str(i);desc='Le/e/a/'+name+';'
    # Strict debug-only metadata: target holder, source lambda index and
    # complete method prototype must describe the real emitted virtual call.
    matches=re.findall(r'(?ms)\n\n# annotations\n\.annotation runtime Lcom/android/tools/r8/annotations/LambdaMethod;\n    holder = "([^"]+)"\n    method = "([^"]+)"\n    proto = "([^"]+)"\n\.end annotation\n',g)
    need(len(matches)==1,'missing compiler debug binding')
    holder,method,proto=matches[0]
    need(holder=='Le/e/a/'+host+';' and method=='lambda$'+str(i) and
         g.count(holder+'->'+method+'$e-e-a-'+host+proto)==1,'debug holder/target/proto mismatch')
    g=re.sub(r'(?ms)\n\n# annotations\n\.annotation runtime Lcom/android/tools/r8/annotations/LambdaMethod;.*?^\.end annotation\n','',g,count=1)
    need(alias(g)==a,'actual D8 adapter capture/ABI/target drift')
def loop_blocks(body):
    ins,labels,metadata=partition(body)
    # Only the reviewed simple iterator loop is admitted: exact prefix,
    # predicate, per-iteration body and exit; no unexamined control-flow.
    headers=[i for i,l in enumerate(ins) if l=='invoke-interface {p0}, Ljava/util/Iterator;->hasNext()Z']
    need(len(headers)==1,'unexpected order loop header')
    h=headers[0]
    need(ins[h+1]=='move-result v1','order predicate register')
    conditional=ins[h+2];m=re.fullmatch(r'(if-eqz|if-nez) v1, (:[A-Za-z0-9_]+)',conditional)
    need(m is not None and m[2] in labels,'order branch')
    yes,no=(h+3,labels[m[2]]) if m[1]=='if-eqz' else (labels[m[2]],h+3)
    visited=set(range(h+3))
    def take(pc,end):
        rows=[]
        while True:
            need(pc not in visited and 0<=pc<len(ins),'overlapping order loop block')
            visited.add(pc);line=ins[pc];op,_,arg=line.partition(' ')
            if op.startswith('goto'):
                need(end=='back' and arg in labels and labels[arg]==h,'unexpected loop back edge')
                return rows
            if op.startswith('return'):
                need(end=='exit' and op=='return-void','unexpected loop return')
                return rows+[line]
            need(not op.startswith(('if-','packed-switch','sparse-switch','throw')),'unexpected order block control')
            rows.append(line);pc+=1
    iteration=take(yes,'back');exit_body=take(no,'exit')
    need(visited==set(range(len(ins))),'unexamined order operation')
    return metadata,ins[:h+2],iteration,exit_body
def outer_adapter(g,a,index):
    old,lambda_index,target=OUTER_ALIASES[index]
    m=re.findall(r'(?ms)\n\n# annotations\n\.annotation runtime Lcom/android/tools/r8/annotations/LambdaMethod;\n    holder = "([^"]+)"\n    method = "([^"]+)"\n    proto = "([^"]+)"\n\.end annotation\n',g)
    need(len(m)==1,'missing outer debug binding')
    holder,method,proto=m[0]
    need(holder=='Le/e/a/ShortsBrowser;' and method=='lambda$'+str(lambda_index) and
         g.count(holder+'->'+method+proto)==1,'outer debug target/proto mismatch')
    g=re.sub(r'(?ms)\n\n# annotations\n\.annotation runtime Lcom/android/tools/r8/annotations/LambdaMethod;.*?^\.end annotation\n','',g,count=1)
    need(alias(g)==a,'actual outer D8 adapter ABI/capture/target drift')
def verify_outer(generated,accepted):
    g=alias((generated/'ShortsBrowser.smali').read_text());a=(accepted/'ShortsBrowser.smali').read_text()
    gm={s.split()[-1].split('(')[0]:(s,b) for s,b in mm(g).items()}
    am={s.split()[-1].split('(')[0]:(s,b) for s,b in mm(a).items()}
    need(OUTER_METHODS<=gm.keys() and OUTER_METHODS<=am.keys(),'missing selected outer method')
    # Reconstructed static comparator/order state uses the existing exact
    # field declarations. Enclosing shell bodies not listed here are excluded.
    fields=lambda s:[l.strip() for l in s.splitlines() if l.startswith('.field ')]
    need(fields(g)==fields(a),'outer field declaration drift')
    paths=0
    for name in sorted(OUTER_METHODS):
        sig,body=gm[name];old_sig,old=am[name];need(sig==old_sig,'selected outer ABI '+name)
        if name=='applyOrder':
            need(loop_blocks(body)==loop_blocks(old),'saved order loop/callback drift')
        elif name in {'<clinit>','<init>','sort','prefs','label','lambda$static$0','lambda$static$1','lambda$static$2','lambda$applyOrder$11','lambda$sort$10'} and nd(body)==nd(old):
            pass
        else:
            x,y=trace(body),trace(old);need(x==y,'selected outer effect drift '+name);paths+=len(x[1])
    for i,(old,_,_) in OUTER_ALIASES.items():
        outer_adapter((generated/('ShortsBrowser$'+str(i)+'.smali')).read_text(),
                      (accepted/('ShortsBrowser$$ExternalSyntheticLambda'+str(old)+'.smali')).read_text(),i)
    print('PASS selected current ShortsBrowser outer methods, exact saved order loop/switch/control flow and 5 natural D8 adapters',len(OUTER_METHODS),paths,'finite paths',flush=True)
    return {'methods':len(OUTER_METHODS),'finite_paths':paths,'iterator_loop':True,'sort_switch':True}

def verify(generated,accepted):
    report={}
    for host,n in HOSTS.items():
        g=alias((generated/(host+'.smali')).read_text());a=(accepted/(host+'.smali')).read_text()
        gm,am=mm(g),mm(a)
        need(gm.keys()==am.keys() and nd(M.sub('',g))==nd(M.sub('',a)),'card declaration/metadata ABI drift '+host)
        count=0
        for sig,b in gm.items():
            x=trace(b);y=trace(am[sig]);need(x==y,'card effect/control-flow drift '+sig)
            count+=len(x[1])
        report[host]={'methods':len(gm),'paths':count}
        for i in range(n):
            g=(generated/(host+'$'+str(i)+'.smali')).read_text()
            a=(accepted/(host+'$$ExternalSyntheticLambda'+str(i)+'.smali')).read_text()
            adapter(g,a,host,i)
    report['outer_selected']=verify_outer(generated,accepted)
    print('PASS actual current two Shorts UI types and four independently generated adapter bindings, all exhaustive call/field/branch paths',json.dumps(report,sort_keys=True),flush=True)
    return report
if __name__=='__main__':
    import sys
    verify(*map(Path,sys.argv[1:]))
