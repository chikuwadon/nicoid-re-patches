"""Current attachment/menu-loop source provenance; never emits a runtime owner."""
import hashlib,importlib.util,json,re
from pathlib import Path
M=re.compile(r'(?ms)^\.method [^\n]+\n.*?^\.end method$')
T='Le/e/a/ShortsBrowser;'
ATTACH='attach(Landroid/app/Activity;Le/e/a/ModernShorts$State;Le/e/a/ModernShorts$Home;)V'
DP='dp(Landroid/content/Context;I)I'
MENU='lambda$attach$4(Landroid/app/Activity;Le/e/a/ModernShorts$Home;Le/e/a/ModernShorts$State;Landroid/view/View;)V'
CHOICE='lambda$attach$3(Le/e/a/ModernShorts$Home;Landroid/app/Activity;Le/e/a/ModernShorts$State;Landroid/view/MenuItem;)Z'
EVENTS={
'Le/e/a/ShortsBrowser$0;':'Le/e/a/ShortsBrowser$$ExternalSyntheticLambda0;',
'Le/e/a/ShortsBrowser$2;':'Le/e/a/ShortsBrowser$$ExternalSyntheticLambda1;',
'lambda$0(':'lambda$attach$4(','lambda$1(':'lambda$attach$3('}
def need(ok,msg):
    if not ok:raise ValueError(msg)
def methods(text):
    return {v.splitlines()[0].split()[-1]:v for v in M.findall(text)}
def nd(s):
    return [l.strip().split('    #',1)[0] for l in s.splitlines()
            if l.strip() and not l.strip().startswith(('.line ','.param ','.local ','.end local','.restart local','#'))]
def bind(s):
    for old,new in EVENTS.items():s=s.replace(old,new)
    return s

def straight_trace(body):
    """Normalize register lifetimes and pure literal placement only."""
    lines=nd(body);params=lines[0].split('(',1)[1].split(')',1)[0]
    args=re.findall(r'L[^;]+;|I',params);need(''.join(args)==params,'unexpected args')
    total=int(lines[1].split()[1]);base=total-len(args)
    def reg(r):
        need(re.fullmatch(r'[vp]\d+',r),'bad register');v=int(r[1:])+(base if r[0]=='p' else 0)
        need(0<=v<total,'bad register index');return v
    env={reg('p'+str(i)):('arg',i,t) for i,t in enumerate(args)};events=[];pending=None
    def get(r):need(reg(r) in env,'undefined register '+r);return env[reg(r)]
    def put(r,v):env[reg(r)]=v
    for line in lines[2:-1]:
        op,_,arg=line.partition(' ');p=arg.split(', ')
        if op.startswith('move-result'):
            need(pending is not None,'bad move result')
            val,desc=pending;want='move-result-object' if desc.startswith(('L','[')) else 'move-result'
            need(op==want,'result category');put(arg,val);pending=None;continue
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
            if desc!='V':pending=(('ret',len(events)-1,desc),desc)
        elif op.startswith('iget'):
            dst,obj,f=p;events.append(('read',op,get(obj),f));put(dst,('read',len(events)-1,f))
        elif op.startswith('iput'):
            val,obj,f=p;events.append(('write',op,get(obj),f,get(val)))
        elif op=='aget-object':
            dst,arr,idx=p;events.append(('array-read',get(arr),get(idx)));put(dst,('array-read',len(events)-1))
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
        elif op=='nop':pass
        elif op=='return-void':events.append(('return-void',))
        elif op=='return':events.append(('return',get(arg)))
        else:raise ValueError('unproved attachment opcode '+op)
    need(events and events[-1][0].startswith('return'),'attachment fell through')
    return events

def normalize_choice(s):
    return [re.sub(r':cond_[0-9a-f]+',':condition',l) for l in nd(s) if l!='nop']

def loop_order(g,a):
    # The generated for-loop uses its exit block directly after an inverted
    # condition. Reorder only that known block and invert the exact condition.
    g=nd(g);a=nd(a)
    cond=next((i for i,l in enumerate(g) if l=='if-lt v2, v3, :cond_21'),-1);need(cond>0,'unrecognized menu loop predicate')
    j=g.index(':cond_21')
    need(j>cond and g[j-1]=='return-void' and g[-2]=='goto :goto_f','unrecognized exact loop block graph')
    rewritten=g[:cond]+['if-ge v2, v3, :cond_1e']+g[j+1:-1]+[':cond_1e']+g[cond+1:j]+['.end method']
    need(rewritten==a,'remaining menu loop instruction/capture/control drift')

def adapter(g,a,old,new,proto):
    meta='''# annotations
.annotation runtime Lcom/android/tools/r8/annotations/LambdaMethod;
    holder = "Le/e/a/ShortsBrowser;"
    method = "'''+old+'''"
    proto = "'''+proto+'''"
.end annotation


'''
    need(g.count(meta)==1,'unexpected lambda debug binding')
    need(nd(bind(g.replace(meta,'')))==nd(a),'generated attach lambda class or delegate drift '+new)

def verify(groot,aroot,prior):
    groot=Path(groot);aroot=Path(aroot);g=methods((groot/'ShortsBrowser.smali').read_text());a=methods((aroot/'ShortsBrowser.smali').read_text())
    need(straight_trace(bind(g[ATTACH]))==straight_trace(a[ATTACH]),'attachment ordered effects differ')
    need(straight_trace(g[DP])==straight_trace(a[DP]),'dp thin delegate differs')
    old0=MENU.replace('lambda$attach$4','lambda$0');old1=CHOICE.replace('lambda$attach$3','lambda$1')
    need(normalize_choice(bind(g[old1]))==normalize_choice(a[CHOICE]),'sort-choice branch/control/args drift')
    loop_order(bind(g[old0]),a[MENU])
    adapter((groot/'ShortsBrowser$0.smali').read_text(),(aroot/'ShortsBrowser$$ExternalSyntheticLambda0.smali').read_text(),'lambda$0','lambda$attach$4',MENU[MENU.index('('):])
    adapter((groot/'ShortsBrowser$2.smali').read_text(),(aroot/'ShortsBrowser$$ExternalSyntheticLambda1.smali').read_text(),'lambda$1','lambda$attach$3',CHOICE[CHOICE.index('('):])
    p=Path(prior)
    need(hashlib.sha256(p.read_bytes()).hexdigest()=='2d2e1009016557207b2309e33810515f0acf06d5719c623af2340dd18da2a080','prior scroll proof drift')
    sp=importlib.util.spec_from_file_location('exact_previous_scroll',p);proof=importlib.util.module_from_spec(sp);sp.loader.exec_module(proof)
    proof.verify(groot/'ShortsBrowser$1.smali',aroot/'ShortsBrowser$1.smali','Le/e/a/ShortsBrowser$1;')
    print('PASS attach exact ordered UI effects, complete menu loop/control and sort-choice callbacks, dt delegate, existing 3 adapter classes',flush=True)

class ShortsAttachIdentity:
    """Proof-only, preserves every runtime DEX definition."""
    def __init__(self,root,manifest,*,parent,accepted):
        from owner import checked_file,read_json
        self.root=root
        d=self.data=read_json(manifest)
        need(set(d)=={'schema','version','public_parent','accepted_candidate','source','methods','adapters','generated'} and
             d['schema']==1 and d['public_parent']==parent and d['accepted_candidate']==accepted,'attach proof baseline drift')
        self.source=checked_file(root,d['source'])
        need(d['source']['path']=='porting/source-ownership/fragments/batch10-attach/java/e/e/a/ShortsBrowser.java','attach source scope')
        need(set(d['methods'])=={ATTACH,DP,CHOICE,MENU},'attach method scope')
        need(set(d['adapters'])=={'e/e/a/ShortsBrowser$1.smali','e/e/a/ShortsBrowser$$ExternalSyntheticLambda0.smali',
             'e/e/a/ShortsBrowser$$ExternalSyntheticLambda1.smali'},'attach adapter scope')
        need(set(d['generated'])=={'e/e/a/ShortsBrowser.smali','e/e/a/ShortsBrowser$0.smali','e/e/a/ShortsBrowser$1.smali',
             'e/e/a/ShortsBrowser$2.smali','com/android/tools/r8/annotations/LambdaMethod.smali'},'attach generated scope')
    def verify(self,abi,cache,work,parent,final,runner,smali_cp):
        import os,shutil
        from owner import digest
        work.mkdir();out=work/'program';out.mkdir()
        runner('java','-jar',cache/'deps/ecj.jar','-8','-nowarn','-g:lines,source','-encoding','UTF-8','-proc:none',
               '-cp',os.pathsep.join(map(str,(abi,cache/'deps/api28.jar'))),'-d',out,self.source)
        files={p.relative_to(out).as_posix() for p in out.rglob('*.class')}
        need(files=={'e/e/a/ShortsBrowser.class','e/e/a/ShortsBrowser$1.class'},'attach compiler proof scope')
        dex=work/'dex';dex.mkdir()
        runner('java','-Xmx400m','-cp',cache/'deps/r8.jar','com.android.tools.r8.D8','--debug','--min-api','26',
               '--lib',cache/'deps/api28.jar','--lib',Path(shutil.which('java')).resolve().parents[1],
               '--classpath',abi,'--output',dex,out/'e/e/a/ShortsBrowser.class',out/'e/e/a/ShortsBrowser$1.class')
        need({p.name for p in dex.iterdir()}=={'classes.dex'},'attach D8 scope')
        decoded=work/'decoded'
        runner('java','-Xmx240m','-cp',smali_cp,'com.android.tools.smali.baksmali.Main','d','-a','26','-j','1',dex/'classes.dex','-o',decoded)
        d=self.data
        need({p.relative_to(decoded).as_posix() for p in decoded.rglob('*.smali')}==set(d['generated']) and
             all(digest(decoded/p)==v for p,v in d['generated'].items()),'attach proof generated hash drift')
        for tree in (parent,final):
            actual=methods((tree/'e/e/a/ShortsBrowser.smali').read_text())
            need(all(hashlib.sha256(actual[sig].encode()).hexdigest()==v for sig,v in d['methods'].items()) and
                 all(digest(tree/p)==v for p,v in d['adapters'].items()),'attach actual method/adapter drift')
        verify(decoded/'e/e/a',final/'e/e/a',
               self.root/'porting/revisions/v2.7.3-dev.6/tests/verify_adapter_trace.py')
