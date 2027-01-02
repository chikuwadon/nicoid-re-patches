"""Current ModernShorts source projection proof; no DEX donor.

Exact executable comparison first, then fail-closed symbolic DEX traces
that preserve every typed read/write/allocation/call/exception and branch
condition, abstract only physical register allocation and control-flow layout.
"""
import hashlib,itertools,json,re
from pathlib import Path
T='Le/e/a/ModernShorts;'
M=re.compile(r'(?ms)^\.method [^\n]+\n.*?^\.end method$')
def need(ok,msg):
    if not ok:raise ValueError(msg)
def methods(text):return {m.splitlines()[0].split()[-1]:m for m in M.findall(text)}
def nd(s):
    return [l.strip().split('    #',1)[0] for l in s.splitlines()
            if l.strip() and not l.strip().startswith(('.line ','.param ','.local ','.end local','.restart local','#'))]
def canonical(s):
    ls=nd(s); labels={l:':L'+str(i) for i,l in enumerate(x for x in ls if re.fullmatch(r':(?:cond|goto)_[0-9a-f]+',x))}
    return [re.sub(r':(?:cond|goto)_[0-9a-f]+',lambda m:labels.get(m[0],m[0]),l) for l in ls if l!='nop']
def parse(body):
    ls=nd(body); header=ls[0];total=int(ls[1].split()[1]);end=header.rsplit(' ',1)[-1];ps=end[end.index('(')+1:end.index(')')]
    args=re.findall(r'\[+(?:L[^;]+;|[ZBCSIJFD])|L[^;]+;|[ZBCSIJFD]',ps);need(''.join(args)==ps,'unsupported descriptor')
    annotation=[];lines=[];catch=[];in_annotation=False
    for l in ls[2:-1]:
        if l.startswith('.annotation '):in_annotation=True
        if in_annotation:
            annotation.append(l)
            if l=='.end annotation':in_annotation=False
        elif l.startswith(('.catch ','.catchall ')):catch.append(l)
        elif l=='nop':pass
        else:lines.append(l)
    labels={l:i for i,l in enumerate(lines) if l.startswith(':')}
    handlers=[]
    for l in catch:
        m=re.fullmatch(r'.catch (L[^;]+;) \{(:[^ ]+) \.\. (:[^}]+)\} (:[^ ]+)',l)
        if m:typ,a,b,c=m.groups()
        else:
            m=re.fullmatch(r'.catchall \{(:[^ ]+) \.\. (:[^}]+)\} (:[^ ]+)',l);need(m,'unproved catch');a,b,c=m.groups();typ='*'
        handlers.append((typ,labels[a],labels[b],labels[c]))
    return header,total,args,annotation,lines,labels,handlers
class NeedChoice(Exception):pass
def trace(body,choices=(),*,throw_at=None,max_branches=30,cuts=None,start=None,pure_lengths=False):
    header,total,args,ann,ls,labels,handlers=parse(body)
    widths=[2 if a in ('J','D') else 1 for a in args];base=total-sum(widths);need(' static ' in header,'instance method excluded')
    events=[];env={};i=base;cuts=cuts or {};facts={};known={};nonnull=set()
    for n,(typ,width) in enumerate(zip(args,widths)):
        v=('arg',n,typ);env[i]=v
        if width==2:env[i+1]=('high',v)
        i+=width
    pc=0;steps=0;branches=0;pending=None;exception=None;chosen=iter(choices)
    def reg(r):
        need(re.fullmatch(r'[vp]\d+',r),'register '+r);v=int(r[1:])+(base if r[0]=='p' else 0)
        need(0<=v<total,'bad register index');return v
    def get(r):need(reg(r) in env,'undefined '+r);return env[reg(r)]
    def put(r,v,wide=False):
        idx=reg(r);env[idx]=v
        if wide:need(idx+1<total,'wide index');env[idx+1]=('high',v)
    def event(ev,desc=None,throwing=True):
        nonlocal pc,exception
        handlers_here=[(t,d) for t,a,b,d in handlers if a<=pc-1<b] if throwing else []
        events.append((ev,tuple(t for t,d in handlers_here)))
        i=len(events)-1
        schedule=() if throw_at is None else ((throw_at,'Ljava/lang/Exception;'),) if isinstance(throw_at,int) else (throw_at,) if isinstance(throw_at[0],int) else throw_at
        matches=[k for n,k in schedule if n==i]
        if matches:
            need(len(matches)==1,'duplicate exception injection');kind=matches[0]
            target=next((d for t,d in handlers_here if t==kind or t=='*'),None)
            exception=('exception',i,kind)
            if target is None:
                events.append((('throw-out',exception),()));pc=len(ls);return ('exception-out',)
            pc=target;return ('exception-marker',)
        return ('event',i,desc)
    def branch(op,x,y):
        nonlocal branches
        # Canonical predicate plus polarity. Integer literal branches resolved.
        if op in ('eq','ne'):
            if repr(x)>repr(y):x,y=y,x
            pred=('eq',x,y); invert=op=='ne'
        elif op in ('lt','ge'):pred=('lt',x,y);invert=op=='ge'
        elif op in ('gt','le'):pred=('lt',y,x);invert=op=='le'
        else:raise ValueError('unknown branch')
        a,b=pred[1:]
        if pred in facts:truth=facts[pred]
        elif isinstance(a,int) and isinstance(b,int):truth=(a==b if pred[0]=='eq' else a<b)
        else:
            av,bv=known.get(a,a),known.get(b,b)
            if isinstance(av,int) and isinstance(bv,int):truth=(av==bv if pred[0]=='eq' else av<bv)
            else:
                branches+=1
                try:truth=next(chosen)
                except StopIteration:raise NeedChoice
                need(branches<=max_branches,'path branch budget')
                facts[pred]=truth
                if pred[0]=='eq':
                    if isinstance(a,int) and not isinstance(b,int):
                        if truth:known[b]=a
                        elif a==0:nonnull.add(b)
                    elif isinstance(b,int) and not isinstance(a,int):
                        if truth:known[a]=b
                        elif b==0:nonnull.add(a)
                events.append((('branch',pred,truth),()))
        return truth!=invert
    if start is not None:
        label,regs=next((label,rs) for label,(name,rs) in cuts.items() if name==start)
        env.clear()
        i=0
        for r in regs:
            if isinstance(r,tuple):
                if r[1]=='nonnull':v=('live',start,i);put(r[0],v);nonnull.add(v);i+=1
                elif isinstance(r[1],tuple) and r[1][0]=='length-of':put(r[0],('len',get(r[1][1])))
                else:put(r[0],r[1]);i+=len(r)==2
            else:put(r,('live',start,i));i+=1
        pc=labels[label]+1
    while pc<len(ls):
        steps+=1;need(steps<4096,'path step budget')
        line=ls[pc];pc+=1
        if line in cuts:
            name,regs=cuts[line]
            values=[]
            for r in regs:
                if isinstance(r,tuple):
                    if r[1]=='nonnull':need(get(r[0]) in nonnull,'cutpoint non-null invariant');values.append(get(r[0]))
                    elif isinstance(r[1],tuple) and r[1][0]=='length-of':need(get(r[0])==('len',get(r[1][1])),'cutpoint cached length invariant')
                    else:
                        need(get(r[0])==r[1],'cutpoint constant invariant')
                        if len(r)==2:values.append(r[1])
                else:values.append(get(r))
            events.append((('cutpoint',name,tuple(values)),()))
            need(next(chosen,None) is None,'unused choice at cutpoint');return events
        if line.startswith(':'):continue
        op,_,arg=line.partition(' ');p=arg.split(', ')
        if op.startswith('move-result'):
            need(pending is not None,'bad result')
            val,desc=pending
            want='move-result-wide' if desc in ('J','D') else 'move-result-object' if desc.startswith(('L','[')) else 'move-result'
            need(op==want,'wrong move-result type')
            put(arg,val,desc in ('J','D'));pending=None;continue
        pending=None
        if op=='move-exception':
            need(exception is not None,'unexpected exception');put(arg,exception);exception=None
        elif op.startswith('invoke-'):
            m=re.fullmatch(r'\{([^{}]*)\}, (L[^ ]+;->[^ ]+)',arg);need(m,'bad invoke')
            rs,target=m.groups()
            if op.endswith('/range'):
                rg=re.fullmatch(r'([vp]\d+) \.\. ([vp]\d+)',rs);need(rg,'bad range')
                a,b=map(reg,rg.groups());vals=tuple(get('v'+str(i)) for i in range(a,b+1))
            else:vals=tuple(get(r) for r in rs.split(', ')) if rs else ()
            desc=target.rsplit(')',1)[1];v=event(('call',op.removesuffix('/range'),target,vals),desc)
            if v==('exception-out',):return events
            if v==('exception-marker',):continue
            if desc!='V':pending=v,desc
        elif op.startswith(('iget','sget')):
            dst,obj,f=p if op.startswith('iget') else (p[0],None,p[1])
            v=event(('read',op,get(obj) if obj else None,f),f.rsplit(':',1)[1])
            if v==('exception-out',):return events
            if v==('exception-marker',):continue
            put(dst,v,op.endswith('-wide'))
        elif op.startswith(('iput','sput')):
            val,obj,f=p if op.startswith('iput') else (p[0],None,p[1])
            v=event(('write',op,get(obj) if obj else None,f,get(val)))
            if v==('exception-out',):return events
            if v==('exception-marker',):continue
        elif op.startswith('aget'):
            dst,arr,idx=p;v=event(('array-read',op,get(arr),get(idx)))
            if v==('exception-out',):return events
            if v==('exception-marker',):continue
            put(dst,v,op.endswith('-wide'))
        elif op.startswith('aput'):
            val,arr,idx=p;v=event(('array-write',op,get(arr),get(idx),get(val)))
            if v==('exception-out',):return events
            if v==('exception-marker',):continue
        elif op=='array-length':
            dst,arr=p;ref=get(arr)
            if pure_lengths and ref in nonnull:put(dst,('len',ref));continue
            v=event(('length',ref))
            if v==('exception-out',):return events
            if v==('exception-marker',):continue
            put(dst,v)
        elif op=='new-instance':
            dst,typ=p;v=event(('new',typ),typ)
            if v==('exception-out',):return events
            if v==('exception-marker',):continue
            put(dst,v)
        elif op=='filled-new-array':
            mm=re.fullmatch(r'\{([^{}]*)\}, (\[L[^;]+;)',arg)
            need(mm,'unproved array initializer')
            rs,typ=mm.groups();items=[get(r) for r in rs.split(', ')] if rs else []
            v=event(('new-array',len(items),typ),typ)
            if v==('exception-out',):return events
            if v==('exception-marker',):continue
            interrupted=False
            for i,item in enumerate(items):
                check=event(('array-write','aput-object',v,i,item))
                if check==('exception-out',):return events
                if check==('exception-marker',):interrupted=True;break
            if interrupted:continue
            pending=v,typ
        elif op=='new-array':
            dst,size,typ=p;v=event(('new-array',get(size),typ),typ)
            if v==('exception-out',):return events
            if v==('exception-marker',):continue
            put(dst,v)
        elif op=='check-cast':
            dst,typ=p;v=event(('cast',get(dst),typ))
            if v==('exception-out',):return events
            if v==('exception-marker',):continue
        elif op=='instance-of':
            dst,obj,typ=p;v=event(('instance-of',get(obj),typ),'Z')
            if v==('exception-out',):return events
            if v==('exception-marker',):continue
            put(dst,v)
        elif op.startswith('move'):
            dst,src=p;put(dst,get(src),op.startswith('move-wide'))
        elif op.startswith('const-string'):
            dst,val=p;put(dst,json.loads(val))
        elif op=='const-class':
            dst,typ=p;v=event(('literal-class',typ),'Ljava/lang/Class;')
            if v==('exception-out',):return events
            if v==('exception-marker',):continue
            put(dst,v)
        elif op.startswith('const'):
            dst,val=p;put(dst,int(val,0),op.startswith('const-wide'))
        elif op.startswith(('add-','sub-','mul-','div-','and-','or-','xor-','ushr-','shr-','shl-','rem-')):
            kind=op.split('/')[0]
            if '/2addr' in op:dst,r=p;x,y=get(dst),get(r)
            elif '/lit' in op:dst,l,r=p;x,y=get(l),int(r,0)
            else:dst,l,r=p;x,y=get(l),get(r)
            if kind=='sub-int' and isinstance(y,int):kind='add-int';y=-y
            if isinstance(x,int) and isinstance(y,int) and kind in ('add-int','sub-int','mul-int'):val={'add-int':x+y,'sub-int':x-y,'mul-int':x*y}[kind]
            else:val=(kind,x,y)
            put(dst,val,'-long' in kind or '-double' in kind)
        elif op in ('cmp-long','cmpl-float','cmpg-float','cmpl-double','cmpg-double'):
            dst,x,y=p;put(dst,(op,get(x),get(y)))
        elif op in ('int-to-float','float-to-int','long-to-float','int-to-long'):
            dst,src=p;put(dst,(op,get(src)),op.endswith('-long'))
        elif op.startswith('if-'):
            test=op[3:];limit=0
            if test.endswith('z'):test=test[:-1];r,label=p;x,y=get(r),0
            else:r,s,label=p;x,y=get(r),get(s)
            if branch(test,x,y):pc=labels[label]
        elif op.startswith('goto'):pc=labels[arg]
        elif op=='throw':
            val=get(arg);kind=val[2] if isinstance(val,tuple) and val[0]=='exception' else 'Ljava/lang/Exception;'
            here=[(typ,d) for typ,a,b,d in handlers if a<=pc-1<b]
            target=next((d for typ,d in here if typ==kind or typ=='*'),None)
            if target is None:
                events.append((('throw-out',val),()));return events
            pc=target;exception=val
            events.append((('throw-caught',val,kind),()))
        elif op.startswith('return'):
            val=None if op=='return-void' else get(arg)
            if header.endswith(')Z') and isinstance(val,tuple):
                val=known.get(val,val)
                boolpred=('eq',*sorted((val,0),key=repr))
                if boolpred in facts:val=0 if facts[boolpred] else 1
            events.append((('return',op,val),()));need(next(chosen,None) is None,'unused choice');return events
        else:raise ValueError('unproved opcode: '+op)
    raise ValueError('fell through')

def paths(body,max_branches=30,*,cuts=None,start=None,prefix=(),throw_at=None,pure_lengths=False):
    result={}
    def walk(prefix):
        try: result[prefix]=trace(body,prefix,max_branches=max_branches,cuts=cuts,start=start,throw_at=throw_at,pure_lengths=pure_lengths)
        except NeedChoice:
            need(len(prefix)<max_branches,'unproved path continuation budget')
            walk(prefix+(False,));walk(prefix+(True,))
    walk(prefix)
    need(result,'no finite paths')
    return result
def compare(a,g,*,max_branches=14,loop=False,cuts_a=None,cuts_g=None,start=None,pure_lengths=False,nested=False):
    ah,_,_,aa,_,_,ac=parse(a);gh,_,_,ga,_,_,gc=parse(g);need(ah==gh and aa==ga,'method signature/annotation drift')
    # Complete acyclic execution tree. For explicitly reviewed loops the
    # finite unroll is supplemental to a separately pinned invariant proof.
    ap=paths(a,max_branches,cuts=cuts_a,start=start,pure_lengths=pure_lengths);gp=paths(g,max_branches,cuts=cuts_g,start=start,pure_lengths=pure_lengths)
    need(ap==gp,'symbolic path/observable effect mismatch')
    if not loop:
        def complete(body,cuts,prefix=()):
            try:trace(body,prefix,max_branches=max_branches,cuts=cuts,start=start,pure_lengths=pure_lengths);return
            except NeedChoice:
                need(len(prefix)<max_branches,'unproved branch tree');complete(body,cuts,prefix+(False,));complete(body,cuts,prefix+(True,))
        complete(a,cuts_a);complete(g,cuts_g)
    else:need(max_branches<=12,'loop exhaustive exploration budget')
    # Per-catch all possible throwing event injection; exact exceptional effects.
    need({t for t,*_ in ac}=={t for t,*_ in gc},'exception handler type set')
    failures=0;done=set();pending=[((),ap)]
    while pending:
      schedule,results=pending.pop()
      for prefix,events in results.items():
        for i,(ev,handlers) in enumerate(events):
            if handlers and (not schedule or i>schedule[-1][0]):
                before=sum(1 for v,h in events[:i] if v[0]=='branch')
                for kind in ('Ljava/lang/Exception;','Ljava/lang/Throwable;') if '*' in handlers else ('Ljava/lang/Exception;',):
                    new_schedule=schedule+((i,kind),);injection=(new_schedule,prefix[:before])
                    if injection in done:continue
                    done.add(injection);need(len(new_schedule)<=6,'unproved nested exception depth')
                    aa=paths(a,max_branches,cuts=cuts_a,start=start,prefix=injection[1],throw_at=new_schedule,pure_lengths=pure_lengths)
                    gg=paths(g,max_branches,cuts=cuts_g,start=start,prefix=injection[1],throw_at=new_schedule,pure_lengths=pure_lengths)
                    need(aa==gg,'caught exception path drift');failures+=len(aa)
                    if nested:pending.append((new_schedule,aa))
    return len(ap),failures

TARGETS={0:31,1:2,2:4,3:6,4:28,5:26,6:27,7:8,8:9,9:12,10:11,11:12,12:15,13:18,14:24,15:0,16:1}
NAMES={'<clinit>','<init>','addMenu','button','cancelPrefetch277','cancelRequest','clearSearch','complete','cookie','cooldown277','extend',
'fillInitialHome','finishMenu','icon','liftController','loadFeed','loadMoreHome','loadThumbnail','monitorRefresh','moveShortPreview',
'player','remember','renderHome','resetShortPreview','scopeHome277','search','slideShort','update','watchRefresh'}
# Existing generated class names are deliberately not reallocated. Match
# genuine source-compiled callback signature, complete adapter, and target.
def actual_aliases(groot,aroot,targets=TARGETS):
    a=methods((aroot/'ModernShorts.smali').read_text())
    aliases={};bindings=[]
    for p in sorted(groot.glob('ModernShorts$*.smali')):
        s=p.read_text();m=re.search(r'method = "lambda\$(\d+)"',s)
        if not m:continue
        n=int(m[1]);need(n in targets,'unreviewed generated callback')
        old=targets[n];keys=[k for k in a if k.startswith('lambda$'+str(old)+'(')]
        need(len(keys)==1,'actual callback target scope');k=keys[0]
        qs=[q for q in aroot.glob('ModernShorts$$ExternalSyntheticLambda*.smali') if '->'+k in q.read_text()]
        need(len(qs)==1,'actual callback adapter scope');q=qs[0]
        ann=re.search(r'# annotations\n.annotation runtime Lcom/android/tools/r8/annotations/LambdaMethod;\n.*?\.end annotation\n\n\n',s,re.S)
        need(ann and 'proto = "'+k[k.index('('):]+'"' in ann[0] and 'holder = "Le/e/a/ModernShorts;"' in ann[0],'generated callback annotation')
        old_type='Le/e/a/'+p.stem+';';new_type='Le/e/a/'+q.stem+';'
        ss=s.replace(ann[0],'').replace(old_type,new_type).replace('->lambda$'+str(n)+'(','->lambda$'+str(old)+'(')
        need(nd(ss)==nd(q.read_text()),'generated callback class ABI/capture/forwarder drift')
        aliases[old_type]=new_type
        bindings.append({'generated':p.name,'actual':q.name,'new_lambda':'lambda$'+str(n)+k[k.index('('):],'actual_lambda':k})
    need(len(bindings)==len(targets),'natural adapter inventory')
    return aliases,bindings

def verify(groot,aroot,lock=None):
    a=methods((aroot/'ModernShorts.smali').read_text());g=methods((groot/'ModernShorts.smali').read_text())
    aliases,bindings=actual_aliases(groot,aroot)
    def bind(s):
        for x,y in aliases.items():s=s.replace(x,y)
        return s
    results={};source_bindings={}
    for k in g:
        name=k.split('(')[0]
        if name.startswith('lambda$'):
            old=k.replace(name,'lambda$'+str(TARGETS[int(name[7:])]))
        elif name in NAMES:old=k
        else:continue
        need(old in a,'current selected method ABI drift')
        x=a[old];y=bind(g[k].replace(k,old))
        if canonical(x)==canonical(y):row={'kind':'exact-executable','paths':0,'exception_paths':0}
        else:
            ca=cg=None
            if name=='finishMenu':
                ca={':goto_19':('iterator',('p0','p1')),':goto_40':('scan',('p0','p1','v0','v1'))}
                cg={':goto_19':('iterator',('p0','p1')),':goto_3c':('scan',('p0','p1','v0','v1'))}
            if name=='watchRefresh':ca=cg={':goto_5e':('children',('p0','v1'))}
            all_paths=[compare(x,y,cuts_a=ca,cuts_g=cg)]
            for start,_ in (ca or {}).values():all_paths.append(compare(x,y,cuts_a=ca,cuts_g=cg,start=start))
            row={'kind':'typed-ordered-effects-with-cutpoints' if ca else 'typed-ordered-effects',
                 'paths':sum(v[0] for v in all_paths),'exception_paths':sum(v[1] for v in all_paths)}
        row.update(actual_sha256=hashlib.sha256(x.encode()).hexdigest(),generated_sha256=hashlib.sha256(g[k].encode()).hexdigest(),actual_method=old)
        results[k]=row;source_bindings.setdefault(old,[]).append(k)
    need(len(results)==46 and len(source_bindings)==45,'proved method inventory drift')
    if lock is not None:need(lock['methods']==results and lock['bindings']==bindings,'proof result drift')
    print('PASS current ModernShorts source proof',len(source_bindings),'unique actual methods;',len(results),'generated methods;',
          len(bindings),'natural adapters;',sum(r['paths'] for r in results.values()),'symbolic paths;',
          sum(r['exception_paths'] for r in results.values()),'caught-exception paths',flush=True)
    return results,bindings

class ModernProjectionIdentity:
    """Fail closed: source proof only, no runtime class injection."""
    def __init__(self,root,manifest,*,parent,accepted):
        from owner import read_json,checked_file,digest
        self.root=root;d=self.data=read_json(manifest)
        need(set(d)=={'schema','version','accepted_candidate','public_parent','source','methods','bindings','adapters','prior_bridges','generated','classes','prior_inventory_sha256','inventory'} and d['schema']==1 and d['public_parent']==parent and d['accepted_candidate']==accepted,'Modern projection baseline drift')
        self.source=checked_file(root,d['source'])
        need(d['source']['path']=='porting/source-ownership/fragments/batch11-modern/java/e/e/a/ModernShorts.java','source scope')
        prior=root/'porting/revisions/v2.7.3-dev.106/modern-source-identity.json'
        need(digest(prior)==d['prior_inventory_sha256'],'prior method inventory drift')
        need(len(d['methods'])==46 and len(d['bindings'])==17 and len(d['adapters'])==16,'proof scope')
        need(len(d['prior_bridges'])==3,'exact previous bridge scope')
    def verify(self,abi,current_abi,cache,work,parent,final,runner,smali_cp):
        import os,shutil
        from owner import digest,read_json
        d=self.data;work.mkdir();out=work/'program';out.mkdir()
        runner('java','-jar',cache/'deps/ecj.jar','-8','-nowarn','-g:lines,source','-encoding','UTF-8','-proc:none',
               '-cp',os.pathsep.join(map(str,(current_abi,abi,cache/'deps/api28.jar'))),'-d',out,self.source)
        files={p.relative_to(out).as_posix() for p in out.rglob('*.class')}
        need(files==set(d['classes']),'Modern projection compiler scope')
        dex=work/'dex';dex.mkdir()
        runner('java','-Xmx450m','-cp',cache/'deps/r8.jar','com.android.tools.r8.D8','--debug','--min-api','26',
               '--lib',cache/'deps/api28.jar','--lib',Path(shutil.which('java')).resolve().parents[1],
               '--classpath',current_abi,'--classpath',abi,'--output',dex,*[out/p for p in sorted(files)])
        need({p.name for p in dex.iterdir()}=={'classes.dex'},'Modern projection D8 scope')
        decoded=work/'decoded'
        runner('java','-Xmx240m','-cp',smali_cp,'com.android.tools.smali.baksmali.Main','d','-a','26','-j','1',dex/'classes.dex','-o',decoded)
        need({p.relative_to(decoded).as_posix() for p in decoded.rglob('*.smali')}==set(d['generated']) and
             all(digest(decoded/p)==v for p,v in d['generated'].items()),'Modern projection generated artifact drift')
        aroot=final/'e/e/a';proot=parent/'e/e/a'
        a=methods((aroot/'ModernShorts.smali').read_text());p=methods((proot/'ModernShorts.smali').read_text())
        def h(s):return hashlib.sha256(s.encode()).hexdigest()
        actual={v['actual_method']:v['actual_sha256'] for v in d['methods'].values()}
        for k,v in actual.items():
            need(h(a[k])==v,'current method hash drift '+k)
            if k in d['prior_bridges']:
                row=d['prior_bridges'][k];manifest=self.root/row['path']
                need(digest(manifest)==row['sha256'],'prior bridge manifest drift')
                old=read_json(manifest)['methods'][T][k]
                need(h(p[k])==row['before']==old['before'] and v==row['after']==old['after'] and a[k]==old['bridge'],'prior exact bridge mismatch')
            else:need(h(p[k])==v,'public parent method drift '+k)
        for root in (aroot,proot):
            need(all(digest(root/name)==v for name,v in d['adapters'].items()),'actual adapter raw drift')
        verify(decoded/'e/e/a',aroot,d)
        inv=d['inventory'];prior=read_json(self.root/'porting/revisions/v2.7.3-dev.106/modern-source-identity.json')
        previous={k for k,v in prior['method_evidence'].items() if v['classification'] in ['previous-leaf-bridge','compiler-glue-match','callback-target-wrapper-match']}|set(d['prior_bridges'])
        covered=previous|set(prior['adopted'])|set(actual)
        need(len(a)==inv['actual_methods']==108 and set(inv['prior'])==previous and set(inv['new_proofs'])==set(actual) and
             set(inv['prior_adopted'])==set(prior['adopted']) and set(inv['covered'])==covered and set(inv['uncovered'])==set(a)-covered and
             set(inv['overlap'])==previous&set(actual),'complete Modern method inventory drift')

PLAYBACK_NAMES={'launch','launchFrom','openVideos','normalPlayer','step','completed','fillVideo','restoreLayout','touch'}
NETWORK_NAMES={'request','requestSearch'}
def reflect_normalize(a):
    """Only fixed private Object[1] initializer boxing order is normalized.
    No OOM/linkage-Error equivalence claim; exact runtime bytes retained.
    Constant array length/index and direct nonescaping reflective invocation
    are separately checked by the loop invariant and anchor below.
    """
    ls=nd(a);block=['new-array v2, v4, [Ljava/lang/Object;','invoke-static {v1}, Ljava/lang/Boolean;->valueOf(Z)Ljava/lang/Boolean;','move-result-object v3','aput-object v3, v2, v1']
    hits=[i for i in range(len(ls)) if ls[i:i+len(block)]==block]
    need(len(hits)==1,'fixed reflection initializer anchor')
    i=hits[0];need(ls[i+4]=='invoke-virtual {v0, p0, v2}, Ljava/lang/reflect/Method;->invoke(Ljava/lang/Object;[Ljava/lang/Object;)Ljava/lang/Object;','fixed private array consumer')
    ls[i:i+4]=[block[1],block[2],'filled-new-array {v3}, [Ljava/lang/Object;','move-result-object v2']
    return '\n'.join(ls)
def cutpoints(name):
    if name=='fillVideo':return ({':goto_c':('children',('p0','v0',('v1',0),'v2','v3'))},)*2
    if name=='restoreLayout':return ({':goto_25':('hide',('p0','v0',('v1',0),'v2','v3'))},
                                     {':goto_24':('hide',('p0','v0',('v1',0),'v2','v3'))})
    if name=='openVideos':
        return (
        {':goto_17':('collect',('p0',('p1','nonnull'),'p2','p3','p4','p5','p6','v1','v3',('v0',0),('v2',1))),
         ':goto_21':('index',('p0',('p1','nonnull'),'p2','p3','p4','p5','p6','v1','v3',('v0',0),('v2',1),('v5','ss[0-9]+'))),
         ':goto_58':('shuffle',('p0','p2','v1','v3','v0',('v2',1)))},
        {':goto_1c':('collect',('p0',('v0','nonnull'),'v1','v2','v3','p5','p6','v6','v8',('v4',0),('v7',1),('v5',('length-of','v0'),'hidden'))),
         ':goto_24':('index',('p0',('v0','nonnull'),'v1','v2','v3','p5','p6','v6','v8',('v4',0),('v7',1),('v9','ss[0-9]+'),('v5',('length-of','v0'),'hidden'))),
         ':goto_5a':('shuffle',('p0','v1','v6','v8','v4',('v7',1)))})
    if name=='lambda$29':
        return (
         {':goto_95':('reader',('p0','p1','p2','p3','p4','v0',('v1',0),'v2')),
          ':goto_c4':('rows',('p0','p1','p2','p3','p4','v0',('v1',0),'v2'))},
         {':goto_99':('reader',('p0','p1','p2','p3','p4','v0',('v1',0),'v3',('v2',0,'hidden'))),
          ':goto_c7':('rows',('p0','p1','p2','p3','p4','v0',('v1',0),'v2'))})
    if name=='lambda$30':
        return (
         {':goto_b4':('reader',('p0','p1','v2','p2','p3','v0',('v1',0),'v3')),
          ':goto_e3':('rows',('p0','p1','v2','p2','p3','v0',('v1',0),'v3'))},
         {':goto_b3':('reader',('p0','v2','p1','p2','p3','v0',('v1',0),'v3')),
          ':goto_e2':('rows',('p0','v2','p1','p2','p3','v0',('v1',0),'v3'))})
    return None,None
def verify_pair(actual,generated,actual_key,generated_key,aliases):
    name=actual_key.split('(')[0]
    g=generated.replace(generated_key,actual_key)
    for old,new in aliases.items():g=g.replace(old,new)
    if canonical(actual)==canonical(g):return {'kind':'exact-executable','paths':0,'exception_paths':0}
    a=reflect_normalize(actual) if name=='restoreLayout' else actual
    ca,cg=cutpoints(name)
    opts={'max_branches':60,'cuts_a':ca,'cuts_g':cg,'pure_lengths':name=='openVideos','nested':name in {'lambda$29','lambda$30'}}
    paths1=[compare(a,g,**opts)]
    for start,_ in (ca or {}).values():paths1.append(compare(a,g,start=start,**opts))
    return {'kind':'typed-cutpoint-control-effects' if ca else 'typed-control-effects',
            'paths':sum(r[0] for r in paths1),'exception_paths':sum(r[1] for r in paths1)}
def verify_media(groot,aroot,targets={17:29,18:30},lock=None):
    a=methods((aroot/'ModernShorts.smali').read_text());g=methods((groot/'ModernShorts.smali').read_text())
    aliases={};bindings=[];pairs=[]
    for p in sorted(groot.glob('ModernShorts$*.smali')):
        body=p.read_text();m=re.search(r'method = "lambda\$(\d+)"',body)
        if not m or int(m[1]) not in targets:continue
        n=int(m[1]);old=targets[n];key=next(k for k in a if k.startswith('lambda$'+str(old)+'('));new_key='lambda$'+str(n)+key[key.index('('):]
        matches=[q for q in aroot.glob('ModernShorts$$ExternalSyntheticLambda*.smali') if '->'+key in q.read_text()]
        need(len(matches)==1,'actual network callback adapter')
        q=matches[0];ann=re.search(r'# annotations\n.annotation runtime Lcom/android/tools/r8/annotations/LambdaMethod;\n.*?\.end annotation\n\n\n',body,re.S)
        need(ann and 'proto = "'+key[key.index('('):]+'"' in ann[0] and 'holder = "Le/e/a/ModernShorts;"' in ann[0],'network adapter annotation')
        old_type='Le/e/a/'+p.stem+';';new_type='Le/e/a/'+q.stem+';'
        bound=body.replace(ann[0],'').replace(old_type,new_type).replace('->'+new_key,'->'+key)
        need(nd(bound)==nd(q.read_text()),'network captured types/ABI/invoke target drift')
        aliases[old_type]=new_type;pairs.append((key,new_key));bindings.append({'generated':p.name,'actual':q.name,'generated_method':new_key,'actual_method':key})
    need(len(bindings)==2,'network adapter inventory')
    pairs.extend((k,k) for k in a if k.split('(')[0] in PLAYBACK_NAMES|NETWORK_NAMES)
    need(len(pairs)==14,'exact selected method scope')
    results={}
    for k,m in pairs:
        row=verify_pair(a[k],g[m],k,m,aliases)
        row.update(actual_sha256=hashlib.sha256(a[k].encode()).hexdigest(),generated_sha256=hashlib.sha256(g[m].encode()).hexdigest(),generated_method=m)
        results[k]=row
        print('PASS',k.split('(')[0],row['paths'],row['exception_paths'],flush=True)
    if lock is not None:need(lock['methods']==results and lock['bindings']==bindings,'media proof manifest drift')
    return results,bindings
