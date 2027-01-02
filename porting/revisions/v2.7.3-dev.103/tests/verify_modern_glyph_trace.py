"""Exhaustive symbolic control/effect proof for the existing scratch-cached glyph.

Trace every branch of the real decoded DEX and the actual generated DEX
while keeping all non-branch inputs (size, ink, alpha, canvas/resources,
filter and path object identity) symbolic. Only reads of declared final
fields may be folded. Mutable fields, external calls and exception ordering
are otherwise preserved; float expressions retain exact source operations.
"""
import json,re
from pathlib import Path
T='Le/e/a/ModernShorts$1;'
SCOPE={T:{'<init>','scratch','draw','getIntrinsicHeight','getIntrinsicWidth','getOpacity','setAlpha','setColorFilter'}}
M=re.compile(r'(?ms)^\.method [^\n]+\n.*?^\.end method$')
FINAL={T+'->'+f for f in ('paint:Landroid/graphics/Paint;','val$c:Landroid/content/Context;',
    'val$ink:I','val$kind:Ljava/lang/String;')}
SCRATCH=T+'->scratchPath:Landroid/graphics/Path;'
KINDS=('prev','next','home','niconico','info','other-unmatched',None)

def need(ok,msg):
    if not ok:raise ValueError(msg)
def nd(text):
    return [s.strip() for s in text.splitlines() if s.strip() and not s.strip().startswith(('.line ','#'))]
def methods(text):
    d={}
    for body in M.findall(text):
        key=body.splitlines()[0]
        need(key not in d,'duplicate glyph method');d[key]=body
    return d

def trace(body,kind=None,existing=False):
    lines=nd(body);sig=lines[0];params=sig.split('(',1)[1].split(')',1)[0]
    types=re.findall(r'L[^;]+;|I',params)
    need(''.join(types)==params and lines[1].startswith('.registers '),'bad glyph ABI')
    total=int(lines[1].split()[1]);param_base=total-len(types)-1
    def norm(reg):
        need(re.fullmatch('[vp][0-9]+',reg),'bad register')
        n=int(reg[1:])+(param_base if reg[0]=='p' else 0)
        need(0<=n<total,'out-of-range register')
        return n
    env={norm('p0'):('this',)}
    for i,typ in enumerate(types,1):env[norm('p'+str(i))]=('arg',i,typ)
    fields={f:('final',f) for f in FINAL}
    fields[T+'->val$kind:Ljava/lang/String;']=kind
    fields[SCRATCH]=('cached-path',) if existing else None
    events=[];ins=[];labels={};visited=set();pending=None
    ctor=' <init>(' in sig
    if ctor:fields={SCRATCH:None}
    for line in lines[2:-1]:
        if line.startswith(':'):
            need(line not in labels,'duplicate label'); labels[line]=len(ins)
        else:
            need(not line.startswith('.'),'unexpected glyph control directive')
            ins.append(line.partition('    #')[0])
    def get(reg):
        n=norm(reg);need(n in env,'undefined glyph register '+reg);return env[n]
    def put(reg,value):env[norm(reg)]=value
    pc=0
    while 0<=pc<len(ins):
        need(pc not in visited,'unexpected glyph loop');visited.add(pc)
        op,_,arg=ins[pc].partition(' ');pc+=1
        p=arg.split(', ')
        if op.startswith('move-result'):
            need(pending is not None,'unexpected move result')
            value,desc=pending
            want='move-result-object' if desc.startswith(('L','[')) else 'move-result'
            need(op==want,'glyph return category drift')
            put(arg,value);pending=None;continue
        pending=None
        if op.startswith('invoke-'):
            m=re.fullmatch(r'\{([^{}]*)\}, (L[^ ]+;->[^ ]+)',arg);need(m,'invalid glyph invocation')
            rs,target=m.groups()
            if op.endswith('/range'):
                bound=re.fullmatch(r'([vp]\d+) \.\. ([vp]\d+)',rs);need(bound,'invalid range')
                l,r=map(norm,bound.groups());need(l<=r,'reversed glyph range')
                args=tuple(get('v'+str(i)) for i in range(l,r+1))
            else:args=tuple(get(x) for x in rs.split(', ')) if rs else ()
            events.append(('invoke',op.removesuffix('/range'),target,args))
            desc=target.rsplit(')',1)[1]
            value=('ret',len(events)-1,desc)
            if target=='Ljava/lang/String;->equals(Ljava/lang/Object;)Z':
                need(len(args)==2 and isinstance(args[0],str) and args[0] in KINDS[:5] and args[1]==kind,
                     'unexpected glyph branch predicate')
                value=int(args[0]==args[1])
            if desc!='V':pending=(value,desc)
        elif op.startswith('iget'):
            dst,obj,field=p;receiver=get(obj)
            if field in FINAL:
                need(receiver==('this',) and field in fields,'bad final glyph field');put(dst,fields[field])
            else:
                events.append(('read',receiver,field))
                if field==SCRATCH:
                    need(receiver==('this',),'bad scratch receiver');put(dst,fields[field])
                else:put(dst,('read',len(events)-1,field))
        elif op.startswith('iput'):
            src,obj,field=p;receiver=get(obj);value=get(src)
            need(receiver==('this',) and (field==SCRATCH or ctor and field in FINAL and field not in fields),'unexpected glyph write')
            fields[field]=value;events.append(('write',receiver,field,value))
        elif op=='new-instance':
            dst,typ=p;events.append(('new',typ));put(dst,('new',len(events)-1,typ))
        elif op=='sget-object':
            dst,f=p;events.append(('static',f));put(dst,('static',f))
        elif op.startswith('const-string'):
            dst,quoted=p;put(dst,json.loads(quoted))
        elif op.startswith('const'):
            dst,val=p;put(dst,int(val,0))
        elif op.startswith('move'):
            dst,src=p;put(dst,get(src))
        elif op=='int-to-float':
            dst,src=p;put(dst,('int-to-float',get(src)))
        elif op in ('div-float/2addr','div-float'):
            dst=p[0];left,right=(get(dst),get(p[1])) if len(p)==2 else (get(p[1]),get(p[2]))
            put(dst,('div-float',left,right))
        elif op in ('if-eqz','if-nez'):
            value=get(p[0])
            need(value is None or isinstance(value,int) and value in (0,1) or value==('cached-path',),'unproved glyph branch')
            zero=value is None or value==0
            if zero==(op=='if-eqz'):pc=labels[p[1]]
        elif op.startswith('goto'):
            pc=labels[arg]
        elif op.startswith('return'):
            result=None if op=='return-void' else get(arg)
            events.append(('return',op,result))
            return events,visited,len(ins)
        else:raise ValueError('unsupported glyph opcode '+op)
    raise ValueError('glyph fell through')

def verify(generated,accepted,typ):
    need(typ==T,'unsupported glyph type')
    a=Path(accepted).read_text();g=Path(generated).read_text()
    need(nd(M.sub('',g))==nd(M.sub('',a)),'glyph exact class/field ABI drift')
    am,gm=methods(a),methods(g)
    need(set(am)==set(gm) and {k.split()[-1].split('(')[0] for k in am}==SCOPE[T],'glyph method ABI drift')
    for sig in am:
        old_coverage=set();new_coverage=set();old_n=new_n=-1
        cases= [(k,False) for k in KINDS] if ' draw(' in sig else [(None,False),(None,True)] if ' scratch(' in sig else [(None,False)]
        for kind,existing in cases:
            at,ac,old_n=trace(am[sig],kind,existing);gt,gc,new_n=trace(gm[sig],kind,existing)
            need(at==gt,'glyph event or symbolic value drift '+sig+' '+repr(kind)+' '+str(existing))
            old_coverage|=ac;new_coverage|=gc
        need(len(old_coverage)==old_n and len(new_coverage)==new_n,'uncovered glyph instruction '+sig)
    print('PASS ModernShorts$1 exact ABI, 7 exhaustive draw inputs and 2 scratch lifecycle cases; all 8 methods, ordered calls/fields/float expressions and complete instruction coverage',flush=True)
