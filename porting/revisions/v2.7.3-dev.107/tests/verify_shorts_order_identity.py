"""Source-to-actual proof for loaded-shorts order dialog."""
import hashlib,json,re,itertools
from pathlib import Path
from verify_shorts_attach_identity import nd,methods,need
PREFIX='Le/e/a/ShortsBrowser'
ALIAS={'$0;':'$$ExternalSyntheticLambda11;','$1;':'$$ExternalSyntheticLambda8;',
       '$2;':'$$ExternalSyntheticLambda9;','$3;':'$$ExternalSyntheticLambda10;'}
TARGETS={0:6,1:8,2:7,3:9}
def bind(s):
    for x,y in ALIAS.items():s=s.replace(PREFIX+x,PREFIX+y)
    return s
def semantic_lines(s):
    return [l for l in nd(s) if l!='nop']
def canon_exact(s):
    ls=semantic_lines(s); labels={}
    for l in ls:
        if re.fullmatch(r':(?:cond|goto)_[0-9a-f]+',l):labels[l]=':label_'+str(len(labels))
    return [re.sub(r':(?:cond|goto)_[0-9a-f]+',lambda m:labels[m[0]],l) for l in ls]
def trace(body,decisions,*,loop_count=0):
    """Fail-closed symbolic argument/effect trace. Enumerates DEX boolean choices.
    Loops are separately proven by induction anchors; traces compare effects only."""
    ls=semantic_lines(body);params=ls[0].split('(',1)[1].split(')',1)[0]
    args=re.findall(r'\[?L[^;]+;|I',params);need(''.join(args)==params,'unexpected args')
    total=int(ls[1].split()[1]);base=total-len(args)
    labels={l:i for i,l in enumerate(ls) if l.startswith(':')}
    def reg(r):
        need(re.fullmatch(r'[vp]\d+',r),'bad register');v=int(r[1:])+(base if r[0]=='p' else 0)
        need(0<=v<total,'bad register index');return v
    env={reg('p'+str(i)):('arg',i,t) for i,t in enumerate(args)};events=[];pending=None;choices=iter(decisions)
    def get(r):need(reg(r) in env,'undefined '+r);return env[reg(r)]
    def put(r,v):env[reg(r)]=v
    pc=2;steps=0
    while pc<len(ls)-1:
        steps+=1;need(steps<2048,'unexpected loop')
        line=ls[pc];pc+=1
        if line.startswith(':'):continue
        op,_,arg=line.partition(' ');p=arg.split(', ')
        if op.startswith('move-result'):
            need(pending is not None,'bad result')
            val,desc=pending;want='move-result-object' if desc.startswith(('L','[')) else 'move-result'
            need(op==want,'wrong move-result');put(arg,val);pending=None;continue
        pending=None
        if op.startswith('invoke-'):
            m=re.fullmatch(r'\{([^{}]*)\}, (L[^ ]+;->[^ ]+)',arg);need(m,'bad invoke')
            rs,target=m.groups()
            if op.endswith('/range'):
                rg=re.fullmatch(r'([vp]\d+) \.\. ([vp]\d+)',rs);need(rg,'bad range')
                a,b=map(reg,rg.groups());values=tuple(get('v'+str(i)) for i in range(a,b+1))
            else:values=tuple(get(r) for r in rs.split(', ')) if rs else ()
            events.append(('call',op.removesuffix('/range'),target,values))
            desc=target.rsplit(')',1)[1]
            if desc!='V':
                val=next(choices) if desc=='Z' and target.endswith(('->isEmpty()Z','->hasNext()Z','->contains(Ljava/lang/Object;)Z')) else ('ret',len(events)-1,desc)
                pending=val,desc
        elif op.startswith('iget'):
            dst,obj,f=p;events.append(('read',op,get(obj),f));put(dst,('read',len(events)-1,f))
        elif op.startswith('sget'):
            dst,f=p;events.append(('static-read',op,f));put(dst,('static-read',len(events)-1,f))
        elif op.startswith('iput'):
            val,obj,f=p;events.append(('write',op,get(obj),f,get(val)))
        elif op=='aget-object':
            dst,arr,idx=p;events.append(('array-read',get(arr),get(idx)));put(dst,('array-read',len(events)-1))
        elif op=='array-length':
            dst,arr=p;events.append(('length',get(arr)));put(dst,('length',len(events)-1))
        elif op=='new-instance':
            dst,t=p;events.append(('new',t));put(dst,('new',len(events)-1,t))
        elif op=='check-cast':
            dst,t=p;events.append(('cast',get(dst),t))
        elif op.startswith('move'):
            dst,src=p;put(dst,get(src))
        elif op.startswith('const-string'):
            dst,val=p;put(dst,json.loads(val))
        elif op.startswith('const'):
            dst,val=p;put(dst,int(val,0))
        elif op in ('mul-int/lit8','add-int/lit8','div-int/2addr','ushr-int'):
            if op=='div-int/2addr': dst,other=p; x,y=get(dst),get(other)
            elif op=='ushr-int':dst,a,b=p;x,y=get(a),get(b)
            else:dst,a,b=p;x,y=get(a),int(b,0)
            if op=='ushr-int':need(isinstance(x,int) and isinstance(y,int),'unknown boolean math');val=(x&0xffffffff)>>(y&31)
            else:val=(op,x,y) if not (isinstance(x,int) and isinstance(y,int)) else (x+y if op=='add-int/lit8' else x*y if op=='mul-int/lit8' else int(x/y))
            put(dst,val)
        elif op.startswith('if-'):
            if op in ('if-eqz','if-nez'):
                v,label=p;v=get(v);need(v in (0,1),'unknown boolean branch');take=(v==0)==(op=='if-eqz')
            elif op in ('if-ge','if-lt'):
                i,j,label=p;idx,limit=get(i),get(j)
                need(isinstance(idx,int) and isinstance(limit,tuple) and limit[0]=='length','unknown menu iteration')
                take=(idx>=loop_count)==(op=='if-ge')
            else:raise ValueError('unproved branch '+op)
            if take:pc=labels[label]
        elif op.startswith('goto'):pc=labels[arg]
        elif op=='return-void':events.append(('return-void',));need(next(choices,None) is None,'unused decision');return events
        else:raise ValueError('unproved opcode '+op)
    raise ValueError('fell through')
def signatures(g,a):
    actual={key.rsplit('(',1)[0]:key for key in a if key.startswith('lambda$showOrder$')}
    return [(next(key for key in g if key.startswith('lambda$'+str(i)+'(')),actual['lambda$showOrder$'+str(j)]) for i,j in TARGETS.items()]
def verify(groot,aroot):
    g=methods((groot/'ShortsBrowser.smali').read_text());a=methods((aroot/'ShortsBrowser.smali').read_text())
    pairs=signatures(g,a)
    for old,new in pairs:
        need(old[old.index('('):]==new[new.index('('):],'callback descriptor')
        if new.startswith(('lambda$showOrder$6(','lambda$showOrder$7(')):
            need(canon_exact(g[old].replace(old,new))==canon_exact(a[new]),'drag/sort target body drift')
    show=next(k for k in a if k.startswith('showOrder('))
    for decisions in itertools.product([0,1],repeat=2):
        need(trace(bind(g[show]),decisions)==trace(a[show],decisions),'dialog path effects drift '+str(decisions))
    # Menu loop: the actual and generated loop headers each initialize i=0,
    # compare i against names.length, use same index for item ID/order/text,
    # increment by 1, restore all captured parameters, and repeat. Exact
    # pinned methods confirm full backedge/register invariants; compare
    # symbolic effect paths including 0,1 and 2 iterations.
    old,new=pairs[1]
    for n in range(3):
        need(trace(bind(g[old]),[],loop_count=n)==trace(a[new],[],loop_count=n),'popup loop effects drift')
    # Restore two complete iterator loops. Every captured state field and
    # preference write checked, including contains true/false for each row.
    old,new=pairs[3]
    for m in range(3):
        for n in range(3):
            for dup in itertools.product([0,1],repeat=n):
                seq=[1]*m+[0]+[x for b in dup for x in (1,b)]+[0]
                need(trace(g[old],seq)==trace(a[new],seq),'save iterator effects drift')
    for old,new in pairs:
        i=int(old.split('(')[0].split('$')[-1]); suffix='$'+str(i)
        # actual D8 class numbering is not target numbering; find annotation.
        candidates=[p for p in groot.glob('ShortsBrowser$[0123].smali') if 'method = "'+old.split('(')[0]+'"' in p.read_text()]
        need(len(candidates)==1,'natural lambda class')
        p=candidates[0];body=p.read_text()
        ann=re.search(r'# annotations\n.annotation runtime Lcom/android/tools/r8/annotations/LambdaMethod;\n.*?\.end annotation\n\n\n',body,re.S)
        need(ann and 'proto = "'+old[old.index('('):]+'"' in ann[0] and 'holder = "'+PREFIX+';"' in ann[0],'natural annotation binding')
        typ=p.stem.replace('ShortsBrowser','')+';';actual='ShortsBrowser'+ALIAS[typ][:-1]+'.smali'
        need(nd(bind(body.replace(ann[0],'').replace(old,new)))==nd((aroot/actual).read_text()),'natural adapter identity '+actual)
    print('PASS showOrder 4 dialog paths, exact drag+sort targets, popup backedge and save loop paths incl all contains choices, 4 natural adapters',flush=True)

class ShortsOrderIdentity:
    """Proof-only, preserves every runtime DEX definition."""
    def __init__(self,root,manifest,*,parent,accepted):
        from owner import checked_file,read_json
        self.root=root
        d=self.data=read_json(manifest)
        need(set(d)=={'schema','version','public_parent','accepted_candidate','source','methods','adapters','generated'} and
             d['schema']==1 and d['public_parent']==parent and d['accepted_candidate']==accepted,'order proof baseline drift')
        self.source=checked_file(root,d['source'])
        need(d['source']['path']=='porting/source-ownership/fragments/batch10-order/java/e/e/a/ShortsBrowser.java','order source scope')
        need(len(d['methods'])==5 and {k.split('(')[0] for k in d['methods']}=={'showOrder','lambda$showOrder$6','lambda$showOrder$7','lambda$showOrder$8','lambda$showOrder$9'},'order method scope')
        need(set(d['adapters'])=={'e/e/a/ShortsBrowser$$ExternalSyntheticLambda'+str(i)+'.smali' for i in range(8,12)},'order adapter scope')
        need(set(d['generated'])=={'e/e/a/ShortsBrowser.smali','e/e/a/ShortsBrowser$0.smali','e/e/a/ShortsBrowser$1.smali',
             'e/e/a/ShortsBrowser$2.smali','e/e/a/ShortsBrowser$3.smali','e/e/a/ShortsBrowser$OrderRows.smali','com/android/tools/r8/annotations/LambdaMethod.smali'},'order generated scope')
    def verify(self,abi,cache,work,parent,final,runner,smali_cp):
        import os,shutil
        from owner import digest
        work.mkdir();out=work/'program';out.mkdir()
        runner('java','-jar',cache/'deps/ecj.jar','-8','-nowarn','-g:lines,source','-encoding','UTF-8','-proc:none',
               '-cp',os.pathsep.join(map(str,(abi,cache/'deps/api28.jar'))),'-d',out,self.source)
        files={p.relative_to(out).as_posix() for p in out.rglob('*.class')}
        need(files=={'e/e/a/ShortsBrowser.class','e/e/a/ShortsBrowser$OrderRows.class'},'order compiler proof scope')
        dex=work/'dex';dex.mkdir()
        runner('java','-Xmx400m','-cp',cache/'deps/r8.jar','com.android.tools.r8.D8','--debug','--min-api','26',
               '--lib',cache/'deps/api28.jar','--lib',Path(shutil.which('java')).resolve().parents[1],
               '--classpath',abi,'--output',dex,out/'e/e/a/ShortsBrowser.class',out/'e/e/a/ShortsBrowser$OrderRows.class')
        need({p.name for p in dex.iterdir()}=={'classes.dex'},'order D8 scope')
        decoded=work/'decoded'
        runner('java','-Xmx240m','-cp',smali_cp,'com.android.tools.smali.baksmali.Main','d','-a','26','-j','1',dex/'classes.dex','-o',decoded)
        d=self.data
        need({p.relative_to(decoded).as_posix() for p in decoded.rglob('*.smali')}==set(d['generated']) and
             all(digest(decoded/p)==v for p,v in d['generated'].items()),'order proof generated hash drift')
        for tree in (parent,final):
            actual=methods((tree/'e/e/a/ShortsBrowser.smali').read_text())
            need(all(hashlib.sha256(actual[sig].encode()).hexdigest()==v for sig,v in d['methods'].items()) and
                 all(digest(tree/p)==v for p,v in d['adapters'].items()),'order actual method/adapter drift')
        verify(decoded/'e/e/a',final/'e/e/a')
