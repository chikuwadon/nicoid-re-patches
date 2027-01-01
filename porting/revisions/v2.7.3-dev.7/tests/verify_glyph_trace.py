"""Trace the exact finite-float drawing/constructor calls of SearchGlyph.
Only the two declared final fields may have redundant reads eliminated.
All non-glyph adapters retain the earlier independently pinned proof.
"""
import importlib.util,re,struct,math,hashlib
from pathlib import Path
PREV=Path(__file__).resolve().parents[2]/'v2.7.3-dev.6/tests/verify_adapter_trace.py'
assert hashlib.sha256(PREV.read_bytes()).hexdigest()=='2d2e1009016557207b2309e33810515f0acf06d5719c623af2340dd18da2a080'
s=importlib.util.spec_from_file_location('previous_adapter_proof',PREV)
old=importlib.util.module_from_spec(s);s.loader.exec_module(old)
need,nd,methods,METHOD=old.need,old.nd,old.methods,old.METHOD
T='Le/e/a/ShortsBrowser$SearchGlyph;'
SCOPE={**old.SCOPE,T:{'<init>','draw','getIntrinsicHeight','getIntrinsicWidth','getOpacity','setAlpha','setColorFilter'}}
FIELDS={T+'->paint:Landroid/graphics/Paint;',T+'->size:I'}
def trace(body):
    header,ins,labels=old.partition(body)
    need(not labels,'unexpected glyph control flow')
    sig=body.splitlines()[0];ctor=' <init>(' in sig
    params=sig.split('(',1)[1].split(')',1)[0]
    types=re.findall(r'L[^;]+;|I',params);need(''.join(types)==params,'glyph argument descriptor')
    env={'p0':('this',),**{'p'+str(i):('arg',i) for i in range(1,len(types)+1)}}
    fields={};events=[];pending=None
    for line in ins:
        op,_,arg=line.partition(' ')
        def get(r):need(r in env,'undefined '+r);return env[r]
        if op.startswith('move-result'):
            need(pending is not None and op==('move-result-object' if pending[-1].startswith('L') else 'move-result'),'wrong call result');env[arg]=pending;pending=None;continue
        pending=None
        p=arg.split(', ')
        if op.startswith('invoke-'):
            m=re.fullmatch(r'\{([^{}]*)\}, (L[^ ]+;->[^ ]+)',arg);need(m is not None,'invalid glyph invoke')
            rs,target=m.groups();regs=rs.split(', ') if rs else []
            if op.endswith('/range'):
                r=re.fullmatch(r'v(\d+) \.\. v(\d+)',rs);need(r,'unsupported range')
                regs=['v'+str(i) for i in range(int(r[1]),int(r[2])+1)]
            args=tuple(get(r) for r in regs)
            events.append(('call',op.removesuffix('/range'),target,args))
            if not target.endswith(')V'):pending=('ret',len(events)-1,target.split(')')[-1])
        elif op.startswith('iget'):
            dst,obj,f=p;obj=get(obj)
            if f in FIELDS:
                need(obj==('this',),'unexpected final field receiver')
                need(not ctor or f in fields,'uninitialized final field')
                env[dst]=fields.get(f,('final',f))
            else:
                events.append(('read',obj,f));env[dst]=('read',len(events)-1,f)
        elif op.startswith('iput'):
            val,obj,f=p;need(ctor and get(obj)==('this',) and f in FIELDS and f not in fields,'final field mutation')
            fields[f]=get(val);events.append(('write',f,fields[f]))
        elif op=='new-instance':
            dst,t=p;events.append(('new',t));env[dst]=('new',len(events)-1,t)
        elif op=='sget-object':
            dst,f=p;events.append(('static',f));env[dst]=('static',f)
        elif op.startswith('const'):
            dst,v=p;env[dst]=('constant',int(v,0))
        elif op=='int-to-float':
            dst,src=p;v=get(src)
            # Only signed integer primitive parameter, final size, and
            # Rect integer properties enter float expressions.
            need(v in (('arg',2),('final',T+'->size:I')) or (v[0]=='read' and v[-1] in ('Landroid/graphics/Rect;->left:I','Landroid/graphics/Rect;->top:I')),'unbounded float input')
            env[dst]=('float-int',v)
        elif op.startswith(('mul-float','add-float','div-float')):
            kind=op.split('/')[0]
            dst=p[0];left,right=(get(dst),get(p[1])) if op.endswith('/2addr') else (get(p[1]),get(p[2]))
            def bounded(v):
                if v[0]=='constant':
                    f=struct.unpack('>f',struct.pack('>I',v[1]&0xffffffff))[0]
                    need(math.isfinite(f) and abs(f)<=12 and f!=0,'unexpected float constant');return abs(f)
                if v[0]=='float-int':return 2**31
                if v[0]=='float-op':return v[1]
                raise ValueError('unproved float bound')
            l,r=bounded(left),bounded(right)
            if kind=='mul-float':bound=l*r
            elif kind=='add-float':bound=l+r
            else:
                need(right==('constant',0x41400000),'unexpected division');bound=l/12
            need(bound<2**40,'unexpected float range')
            if kind in ('mul-float','add-float'):left,right=sorted((left,right),key=repr)
            env[dst]=('float-op',bound,kind,left,right)
        elif op=='move-object':
            dst,src=p;env[dst]=get(src)
        elif op in ('return','return-void'):
            events.append(('return',None if not arg else get(arg)))
        else:raise ValueError('unknown glyph operation '+line)
    need(not ctor or set(fields)==FIELDS,'incomplete initialization')
    return header,events
def verify(generated,accepted,typ):
    if typ!=T:return old.verify(generated,accepted,typ)
    a=Path(accepted).read_text();g=Path(generated).read_text()
    need(nd(METHOD.sub('',g))==nd(METHOD.sub('',a)),'glyph ABI drift')
    for f,desc in [('size','I'),('paint','Landroid/graphics/Paint;')]:
        need('.field final '+f+':'+desc in a,'non-final glyph field')
    gm,am=methods(g),methods(a);need(gm.keys()==am.keys() and len(gm)==7,'glyph method ABI drift')
    for sig in gm:need(trace(gm[sig])==trace(am[sig]),'glyph effect drift '+sig)
    print('PASS SearchGlyph exact constructor, finite-float drawing coordinates/calls and all seven method effects',flush=True)
