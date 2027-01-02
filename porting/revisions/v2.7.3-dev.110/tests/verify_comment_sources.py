"""Strict source-only proof of current comment owner candidates.
Uses the pinned existing typed ModernShorts interpreter with a small,
fail-closed extension for current instance receivers, wide operands,
float-width conversions and catch-all monitor/throw effects.
"""
import hashlib,importlib.util,json,re,struct,sys,types
from pathlib import Path
ENGINE_SHA='cd2b8841aa02fe28145aa243e8912862323c46009b440f3c18e8d93694ae9adf'
FULL={'CommentMotionRules','CommentMotion','ScrollingTimeline267$Entry','ScrollingTimeline267$FrameBudget','CommentStyle$Entry'}
PARTIAL={'CommentFrames':{'appendTiming117','earlySkip117','nextDeadline','nextDeadline279','resetTiming117','sampleCallback117'},
'CommentRate221':{'beat','pulse','setDesired'},'CommentStyle':{'applyFont','applyWeight','weight'},'ScrollingTimeline267':{'start','admissionStart'}}
def need(ok,msg):
    if not ok:raise ValueError(msg)
def sha(s):return hashlib.sha256(s.encode()).hexdigest()
def digest(p):return hashlib.sha256(p.read_bytes()).hexdigest()
def engine(path):
    need(digest(path)==ENGINE_SHA,'pinned predecessor interpreter hash')
    s=path.read_text()
    def once(a,b):
        nonlocal s
        need(s.count(a)==1,'prior engine extension anchor: '+a[:60])
        s=s.replace(a,b,1)
    once("elif l.startswith('.catch '):catch.append(l)","elif l.startswith('.catch '):catch.append(l)\n        elif l.startswith('.catchall '):catch.append(l.replace('.catchall ','.catch Ljava/lang/Throwable; ',1))")
    once("    def put(r,v,wide=False):","""    def getwide(r):
        low=get(r);need(reg(r)+1<total and env.get(reg(r)+1)==('high',low),'wide register pair drift '+r)
        return low
    def put(r,v,wide=False):""")
    once("desc=target.rsplit(')',1)[1];v=event(('call',op.removesuffix('/range'),target,vals),desc)","""desc=target.rsplit(')',1)[1]
            args=target[target.index('(')+1:target.rindex(')')]
            descriptors=re.findall(r'\\[+(?:L[^;]+;|[ZBCSIJFD])|L[^;]+;|[ZBCSIJFD]',args)
            need(''.join(descriptors)==args,'invoked descriptor scope')
            pos=0 if op.startswith('invoke-static') else 1
            for t in descriptors:
                if t in ('J','D'):
                    need(pos+1<len(vals) and vals[pos+1]==('high',vals[pos]),'wide invoke argument drift')
                    pos+=2
                else:pos+=1
            need(pos==len(vals),'invoke argument width count')
            v=event(('call',op.removesuffix('/range'),target,vals),desc)""")
    once("v=event(('write',op,get(obj) if obj else None,f,get(val)))","v=event(('write',op,get(obj) if obj else None,f,getwide(val) if op.endswith('-wide') else get(val)))")
    once("dst,src=p;put(dst,get(src),op.startswith('move-wide'))","dst,src=p;put(dst,getwide(src) if op.startswith('move-wide') else get(src),op.startswith('move-wide'))")
    once("dst,val=p;put(dst,int(val,0),op.startswith('const-wide'))","dst,val=p;put(dst,int(val.removesuffix('L'),0),op.startswith('const-wide'))")
    once("""            if '/2addr' in op:dst,r=p;x,y=get(dst),get(r)
            elif '/lit' in op:dst,l,r=p;x,y=get(l),int(r,0)
            else:dst,l,r=p;x,y=get(l),get(r)""","""            wide='-long' in kind or '-double' in kind
            shift=kind.startswith(('shl-','shr-','ushr-'))
            fetch=getwide if wide else get
            second=get if shift else fetch
            if '/2addr' in op:dst,r=p;x,y=fetch(dst),second(r)
            elif '/lit' in op:dst,l,r=p;x,y=fetch(l),int(r,0)
            else:dst,l,r=p;x,y=fetch(l),second(r)""")
    once("dst,x,y=p;put(dst,(op,get(x),get(y)))","dst,x,y=p;read=getwide if op=='cmp-long' or op.endswith('-double') else get;put(dst,(op,read(x),read(y)))")
    once("""elif op in ('int-to-float','float-to-int','long-to-float','int-to-long'):
            dst,src=p;put(dst,(op,get(src)),op.endswith('-long'))""","""elif op in ('int-to-float','float-to-int','long-to-float','int-to-long','float-to-double'):
            dst,src=p;value=getwide(src) if op.startswith(('long-','double-')) else get(src)
            if op=='int-to-float' and isinstance(value,int):
                value=struct.unpack('>i',struct.pack('>f',float(value)))[0]
            else:value=(op,value)
            put(dst,value,op.endswith(('-long','-double')))""")
    once("elif op.startswith('return'):","""elif op in ('monitor-enter','monitor-exit'):
            res=event((op,get(arg)))
            if res==('exception-marker',):continue
        elif op=='throw':
            res=event(('throw',get(arg)))
            if res==('exception-marker',):continue
            need(next(chosen,None) is None,'unused choice at throw')
            return events
        elif op.startswith('return'):""")
    once("val=None if op=='return-void' else get(arg)","val=None if op=='return-void' else (getwide(arg) if op=='return-wide' else get(arg))")
    v=types.ModuleType('comment_current_proof_engine')
    v.__dict__['struct']=struct
    exec(compile(s,str(path),'exec'),v.__dict__)
    return v
def norm(v,body):
    ls=v.nd(body);labels={l:':L'+str(i) for i,l in enumerate(x for x in ls if re.fullmatch(r':(?:cond|goto|try_start|try_end|catch|catchall)_[0-9a-f]+',x))}
    return [re.sub(r':(?:cond|goto|try_start|try_end|catch|catchall)_[0-9a-f]+',lambda m:labels.get(m[0],m[0]),l) for l in ls if l!='nop']
def as_static(body,typ):
    header=body.splitlines()[0]
    if ' static ' in header:return body
    name=header.split()[-1]
    need(' synchronized ' not in header and ' declared-synchronized ' not in header,'unproved implicit instance monitor')
    return body.replace(header,'.method static '+name.replace('(','('+typ,1),1)
def verify(actual_root,debug_root,rules_root,interpreter_path):
    v=engine(interpreter_path);A=actual_root;G=debug_root;R=rules_root;out={}
    for typ in sorted(FULL|set(PARTIAL)):
        a=A/(typ+'.smali');g=(R if typ=='CommentMotionRules' else G)/(typ+'.smali')
        old=a.read_text();generated=g.read_text();aa,gg=v.methods(old),v.methods(generated)
        chosen=set(aa) if typ in FULL else {n for n in aa if n.split('(')[0] in PARTIAL[typ]}
        need(chosen<=set(gg),'selected method definition absent '+typ)
        if typ=='CommentMotionRules':
            need(old==generated,'actual current MotionRules raw drift')
        if typ in FULL:
            # Entire class, fields, enclosing and annotation ABI (nondebug). Exact method set.
            hd=lambda text:[l for l in v.nd(text.split('.method ',1)[0]) if not l.startswith('.source ')]
            need(hd(old)==hd(generated) and set(aa)==set(gg),'full current class/member ABI drift '+typ)
        proofs={}
        for k in sorted(chosen):
            x,y=aa[k],gg[k]
            need(x.splitlines()[0]==y.splitlines()[0],'actual method ABI/flags drift '+k)
            if norm(v,x)==norm(v,y):kind,p,e='exact-executable',0,0
            else:
                # Actual receiver ABI proven above; representing receiver as an
                # explicit first symbolic input conserves p-register layout.
                p,e=v.compare(as_static(x,'Le/e/a/'+typ+';'),as_static(y,'Le/e/a/'+typ+';'))
                kind='typed-symbolic-effects'
            proofs[k]={'kind':kind,'paths':p,'caught_paths':e,'actual_sha256':sha(x),'generated_sha256':sha(y)}
        out['Le/e/a/'+typ+';']={'complete':typ in FULL,'actual_method_count':len(aa),'generated_method_count':len(gg),'actual_sha256':digest(a),'generated_sha256':digest(g),'methods':proofs}
    need(sum(len(r['methods']) for r in out.values())==56 and sum(r['complete'] for r in out.values())==5,'comment proof scope')
    print('PASS comment current source provenance 5 full definitions / 42 methods + 4 partial types / 14 methods; exact actual definitions retained',flush=True)
    print('PASS',sum(m['paths'] for r in out.values() for m in r['methods'].values()),'typed ordered paths,',sum(m['caught_paths'] for r in out.values() for m in r['methods'].values()),'caught paths',flush=True)
    return out
if __name__=='__main__':
    out=verify(*map(Path,sys.argv[1:5]))
    if len(sys.argv)>5:Path(sys.argv[5]).write_text(json.dumps(out,sort_keys=True,indent=2)+'\n')
