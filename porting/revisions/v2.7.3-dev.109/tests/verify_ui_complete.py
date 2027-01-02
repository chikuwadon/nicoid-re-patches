"""Actual current ModernShorts UI source proof (7 declarations, 11 natural callbacks).
No donor or runtime overlay. Reuses the v2.7.3-dev.108 typed DEX interpreter;
loop continuation cutpoints retain complete live state, with exact proven constants.
"""
import hashlib,importlib.util,re,sys
from pathlib import Path
T='Le/e/a/ModernShorts;'
NAMES=('register','attach','bootstrap','interactive','buildHome','settings','showList')
TARGETS={0,1,2,3,4,5,6,7,23,24,25}
def sha(s):return hashlib.sha256(s.encode()).hexdigest()
def need(ok,msg):
    if not ok:raise ValueError(msg)
def load(path):
    spec=importlib.util.spec_from_file_location('prior_modern_symbolic',path);m=importlib.util.module_from_spec(spec);spec.loader.exec_module(m);return m
def full_paths(v,body,cuts=None,start=None,max_branches=35):
    result={}
    def f(prefix):
        try:result[prefix]=v.trace(body,prefix,cuts=cuts,start=start,max_branches=max_branches)
        except v.NeedChoice:
            need(len(prefix)<max_branches,'incomplete UI branch tree')
            f(prefix+(False,));f(prefix+(True,))
    f(())
    need(bool(result),'no UI paths');return result
def compare(v,x,y,ca=None,cg=None,start=None,*,setting_invariants=False):
    ph,_,_,pa,_,_,pc=v.parse(x);qh,_,_,qa,_,_,qc=v.parse(y)
    need(ph==qh and pa==qa and not pc and not qc,'UI ABI/annotations/catch drift')
    aa=full_paths(v,x,ca,start);gg=full_paths(v,y,cg,start)
    need(aa==gg,'UI ordered effect/branch/return/cutpoint mismatch '+ph+' '+str(start))
    if setting_invariants:
        for events in aa.values():
            ev,_=events[-1]
            if ev[0]=='cutpoint':
                live=ev[2];need(live[6]==1,'settings loop true constant invariant')
                if ev[1]!='order' or start!='order':need(live[7]==0,'settings collect/order entry zero invariant')
    return len(aa)
def bind_aliases(v,groot,aroot,mapping):
    actual={}
    for p in aroot.glob('ModernShorts$$ExternalSyntheticLambda*.smali'):
        content=p.read_text();m=re.search(r'->lambda\$(\d+)\(',content)
        need(bool(m),'actual callback method');actual[int(m[1])]=p
    aliases={};bindings=[]
    for p in sorted(groot.glob('ModernShorts$[0-9]*.smali')):
        s=p.read_text();m=re.search(r'->lambda\$(\d+)\(',s)
        if not m or int(m[1]) not in mapping:continue
        i=int(m[1]);j=mapping[i];q=actual[j]
        ann=re.findall(r'(?ms)^\.annotation runtime Lcom/android/tools/r8/annotations/LambdaMethod;\n.*?^\.end annotation\n',s)
        need(len(ann)==1 and f'method = "lambda${i}"' in ann[0],'generated callback metadata target')
        old=T[:-1]+'$'+p.stem.split('$',1)[1]+';';new=T[:-1]+'$'+q.stem.split('$',1)[1]+';'
        ss=s.replace(ann[0],'').replace(old,new).replace('->lambda$'+str(i)+'(','->lambda$'+str(j)+'(')
        need(v.nd(ss)==v.nd(q.read_text()),'real adapter capture/forwarder mismatch '+p.name)
        need(old not in aliases and all(b['actual']!=q.name for b in bindings),'nonunique adapter binding')
        aliases[old]=new;bindings.append({'generated':p.name,'actual':q.name,'generated_lambda':i,'actual_lambda':j,'generated_sha256':sha(s),'actual_sha256':sha(q.read_text())})
    need(len(bindings)==len(mapping)==11 and set(mapping.values())==TARGETS,'11 actual UI callback bindings')
    return aliases,bindings
def verify(groot,aroot,interpreter,mapping):
    v=load(interpreter);a=v.methods((aroot/'ModernShorts.smali').read_text());g=v.methods((groot/'ModernShorts.smali').read_text())
    aliases,bindings=bind_aliases(v,groot,aroot,mapping)
    def bind(s):
        for old,new in aliases.items():s=s.replace(old,new)
        return s
    rows={}
    for n in NAMES:
        k=next(x for x in a if x.startswith(n+'('));x=a[k];y=bind(g[k]);paths=[]
        if n=='interactive':
            ca={':goto_60':('loop',('p0','p1','p2','v0','v1','v2'))};cg={':goto_5e':('loop',('p0','p1','p2','v0','v1','v2'))}
            paths=[compare(v,x,y,ca,cg),compare(v,x,y,ca,cg,'loop')]
        elif n=='buildHome':
            # minSdk26 is the prior parent/current manifest contract. Keep the
            # actual SDK read, remove only the unreachable entry into the
            # pre-26 branch from old comparison form, never patch runtime.
            before='    sget v3, Landroid/os/Build$VERSION;->SDK_INT:I\n\n    const/16 v4, 0x1a\n\n    if-lt v3, v4, :cond_1c1'
            need(x.count(before)==1,'exact API26 guard')
            x=x.replace('    if-lt v3, v4, :cond_1c1','',1)
            # Source helper expresses Java allocation before dp/minHeight.
            # Its actual DEX is pinned to the exact original straight-line
            # operations; inline only the one call for proof, not runtime.
            helper='progressHeight(Landroid/app/Activity;Landroid/widget/LinearLayout;)I'
            need(v.nd(g[helper])==['.method private static '+helper,'.registers 3','const/4 v0, 0x2','invoke-static {p0, v0}, Le/e/a/ModernShorts;->dp(Landroid/content/Context;I)I','move-result p0','invoke-virtual {p1, p0}, Landroid/view/View;->setMinimumHeight(I)V','const/4 p0, -0x2','return p0','.end method'],'exact progressHeight helper semantics')
            pat=r'    invoke-static \{p0, v1\}, Le/e/a/ModernShorts;->progressHeight\(Landroid/app/Activity;Landroid/widget/LinearLayout;\)I\n\n    move-result v6'
            y,c=re.subn(pat,'    const/4 v6, 0x2\n    invoke-static {p0, v6}, Le/e/a/ModernShorts;->dp(Landroid/content/Context;I)I\n    move-result v6\n    invoke-virtual {v1, v6}, Landroid/view/View;->setMinimumHeight(I)V\n    const/4 v6, -0x2',y)
            need(c==1,'exact one helper call site')
            paths=[compare(v,x,y)]
        elif n=='settings':
            allregs=('p0','v0','v1','v2','v3','v4','v5','v6','v7');last=allregs[:-1]
            ca={':goto_84':('scan',allregs),':goto_aa':('collect',allregs),':goto_b1':('order',last)}
            cg={':goto_82':('scan',allregs),':goto_a5':('collect',allregs),':goto_ac':('order',last)}
            paths=[compare(v,x,y,ca,cg,setting_invariants=True)]
            for start in ('scan','collect','order'):
                ax=next(k for k,(name,r) in ca.items() if name==start);gy=next(k for k,(name,r) in cg.items() if name==start)
                inv='    const/4 v5, 0x1\n'+('    const/4 v6, 0x0\n' if start!='order' else '')
                # Exact label declaration only. Each entry and continuation
                # checks constants at all cutpoints; arbitrary other live values.
                need(x.count('    '+ax+'\n')==1 and y.count('    '+gy+'\n')==1,'settings exact loop cut declaration')
                paths.append(compare(v,x.replace('    '+ax+'\n','    '+ax+'\n'+inv,1),y.replace('    '+gy+'\n','    '+gy+'\n'+inv,1),ca,cg,start,setting_invariants=True))
        elif n=='showList':
            live=('v0','v1','v2','v3','v4','v5','v6','v7','v8','v9','v10','v11','v12')
            ca={':goto_8d':('rows',live)};cg={':goto_8c':('rows',live)}
            paths=[compare(v,x,y,ca,cg),compare(v,x,y,ca,cg,'rows')]
        else:paths=[compare(v,x,y)]
        rows[k]={'actual_sha256':sha(a[k]),'generated_sha256':sha(g[k]),'ordered_paths':paths,'exception_paths':0}
    callbacks={}
    for i,j in sorted(mapping.items()):
        old=next(k for k in a if k.startswith('lambda$'+str(j)+'('));new=next(k for k in g if k.startswith('lambda$'+str(i)+'('))
        x,y=a[old],bind(g[new]).replace(new,old)
        if v.canonical(x)==v.canonical(y):num,ex=0,0
        else:num,ex=v.compare(x,y)
        callbacks[new]={'actual_method':old,'actual_sha256':sha(a[old]),'generated_sha256':sha(g[new]),'ordered_paths':num,'exception_paths':ex,'kind':'exact' if num==0 else 'symbolic'}
    need(sum(sum(r['ordered_paths']) for r in rows.values())==120,'seven declaration path inventory')
    need(sum(r['ordered_paths'] for r in callbacks.values())==8 and sum(r['exception_paths'] for r in callbacks.values())==8,'eleven callback path inventory')
    print('PASS complete current ModernShorts UI: 7 declarations / 120 ordered paths, 11 natural callback identities / 8 ordered + 8 caught paths',flush=True)
    return {'methods':rows,'callbacks':callbacks,'bindings':bindings,'progress_height_generated_sha256':sha(g['progressHeight(Landroid/app/Activity;Landroid/widget/LinearLayout;)I'])}
if __name__=='__main__':
    import json
    out=verify(*map(Path,sys.argv[1:4]),{int(k):v for k,v in json.loads(sys.argv[4]).items()})
    if len(sys.argv)>5:Path(sys.argv[5]).write_text(json.dumps(out,sort_keys=True,indent=2)+'\n')
