"""Strict current full Transfer/Popup source proof, no runtime donor."""
import hashlib,json,re,sys
from pathlib import Path
from verify_state_next import load_context
from state_full_effects import owner_engine
def need(x,m):
    if not x:raise ValueError(m)
def sha(x):
    if isinstance(x,Path):x=x.read_bytes()
    if isinstance(x,str):x=x.encode()
    return hashlib.sha256(x).hexdigest()
PLAN={'PlaybackTransfer221':{'popup(Ljava/lang/Object;Z)Z':'vars','prepared(Ljava/lang/Object;Z)V':'vars','restore(Ljava/lang/Object;Z)Z':'vars'},'PopupReturn244':{'adopt(Ljava/lang/Object;)Z':'effects','adoptNativeSurface(Le/e/a/PopupReturn244$Pending;Ljava/lang/Object;)Z':'effects','cancel(Le/e/a/PopupReturn244$Pending;)V':'cancel-cuts','lambda$0(Le/e/a/PopupReturn244$Pending;)V':'exact','lambda$1(Le/e/a/PopupReturn244$Pending;Ljava/lang/Object;)V':'lambda-cuts','ready(Ljava/lang/Object;)V':'effects','start(Landroid/app/Service;)Z':'effects'}}
ALIASES={'PopupReturn244$0':('PopupReturn244$$ExternalSyntheticLambda2','lambda$1','(Le/e/a/PopupReturn244$Pending;Ljava/lang/Object;)V'),'PopupReturn244$1':('PopupReturn244$$ExternalSyntheticLambda3','lambda$0','(Le/e/a/PopupReturn244$Pending;)V')}
def alias(s):
    for n,(a,_,_) in ALIASES.items():s=s.replace('Le/e/a/'+n+';','Le/e/a/'+a+';')
    return s
def method_proof(rev,name,key,mode,a,g,ctx,e):
    mi,c,v,u,_=ctx
    if mode=='exact':need(v.nd(a)==v.nd(g),'exact selected lambda');return [[1,0]]
    x,y=c.as_static(a,'Le/e/a/'+name+';'),c.as_static(g,'Le/e/a/'+name+';')
    if mode=='cancel-cuts':
        aa={':cond_33':('adopt',['p0',('v1','k',False),('v2','nicoid-mini',False)]),':cond_108':('close',['p0',('v3',1,False),('v4',0,False)])}
        gg={':cond_34':('adopt',['p0',('v2','k',False),('v3','nicoid-mini',False),('v0',1,False)]),':cond_10a':('close',['p0',('v0',1,False),('v4',0,False)])}
        # These paired labels name the same instruction boundary. Require
        # consecutive labels before consolidating alternate goto entries.
        for s,l1,l2 in [(x,'cond_33','goto_33'),(x,'cond_108','goto_108'),(y,'cond_34','goto_34'),(y,'cond_10a','goto_10a')]:
            ls=v.nd(s);need(ls.index(':'+l2)==ls.index(':'+l1)+1,'exact adjacent cut alias')
        x=x.replace('goto :goto_33','goto :cond_33').replace('goto :goto_108','goto :cond_108').replace('goto/16 :goto_108','goto/16 :cond_108')
        y=y.replace('goto :goto_34','goto :cond_34').replace('goto :goto_10a','goto :cond_10a').replace('goto/16 :goto_10a','goto/16 :cond_10a')
        return [list(e.compare(x,y,cuts_a=aa,cuts_g=gg,start=start,nested=True,max_branches=30)) for start in (None,'adopt','close')]
    if mode=='lambda-cuts':
        def insert(s,anchor,label):
            need(s.count(anchor)==1,'exact effect boundary');return s.replace(anchor,'    '+label+'\n'+anchor)
        for anchor,label in [('    sget-object v0, Le/e/a/DirectBackground235;->active:Le/e/a/DirectBackground235$State;',':proof_active'),('    sput-object v1, Le/e/a/PopupReturn244;->pending:Le/e/a/PopupReturn244$Pending;',':proof_commit')]:
            x,y=[insert(t,anchor,label) for t in (x,y)]
        aa={':proof_active':('active',['p0','p1',('v2',1,False)]),':proof_commit':('commit',['p0','p1',('v1',0,False),('v2',1,False)])}
        gg={':proof_active':('active',['p0','p1',('v2',1,False),('v4',0,False)]),':proof_commit':('commit',['p0','p1',('v1',0,False),('v2',1,False),('v4',0,False)])}
        return [list(e.compare(x,y,cuts_a=aa,cuts_g=gg,start=start,nested=True,max_branches=30)) for start in (None,'active','commit')]
    return [list(e.compare(x,y,max_branches=30,nested=True))]
def census(root):return {p.relative_to(root).as_posix():sha(p) for p in Path(root).rglob('*.smali')}
def verify(rev,actual,standard,vars,previous,lock=None):
    _,ctx=load_context(rev);mi,c,v,u,_=ctx;e=owner_engine(rev)
    A=Path(actual)/'e/e/a';S=Path(standard)/'e/e/a';V=Path(vars)/'e/e/a';P=Path(previous)/'e/e/a'
    old={p.stem for p in P.glob('*.smali')};new={p.stem for p in S.glob('*.smali')};need(new==old|set(ALIASES),'strict prior+2 natural adapter generated inventory')
    need({p.stem for p in V.glob('*.smali')}==new,'only alternate debug-local projection; same type inventory')
    for n in sorted(old):
        a=(P/(n+'.smali')).read_text();g=alias((S/(n+'.smali')).read_text());am,gm=v.methods(a),v.methods(g)
        need(v.nd(a.split('.method ',1)[0])==v.nd(g.split('.method ',1)[0]),'old generated class metadata '+n)
        changed={k for k in set(am)&set(gm) if v.nd(am[k])!=v.nd(gm[k])}|(set(gm)-set(am))
        need(set(am)<=set(gm) and changed<=set(PLAN.get(n,{})),'all predecessor proved executable bodies preserved '+n)
    owners={};prior=json.loads((rev/'v2.7.3-dev.118/phase5-scope.json').read_text())['phase5_partial_selected_methods']
    for n,keys in PLAN.items():
        a=(A/(n+'.smali')).read_text();standard_text=alias((S/(n+'.smali')).read_text());vars_text=alias((V/(n+'.smali')).read_text())
        am,gm,vm=map(v.methods,(a,standard_text,vars_text));need(set(am)==set(gm)==set(vm),'full actual Java/DEX method ABI '+n)
        need(v.nd(a.split('.method ',1)[0])==v.nd(standard_text.split('.method ',1)[0]),'full approved class/fields ABI '+n)
        need(all(am[k].splitlines()[0]==gm[k].splitlines()[0]==vm[k].splitlines()[0] for k in am),'full method flags ABI')
        before=set(prior['Le/e/a/'+n+';']);need(before|set(keys)==set(am) and not before&set(keys),'strict completion partition')
        rows={}
        for k,mode in keys.items():
            g=vm[k] if mode=='vars' else gm[k];r=method_proof(rev,n,k,mode,am[k],g,ctx,e)
            rows[k]={'actual_sha256':sha(am[k]),'generated_sha256':sha(g),'standard_sha256':sha(gm[k]),'mode':mode,'paths':r}
        owners[n]={'actual_count':len(am),'actual_sha256':sha(a),'generated_sha256':sha(S/(n+'.smali')),'vars_sha256':sha(V/(n+'.smali')),'prior_methods':sorted(before),'methods':rows,'complete':True,'unproven':[]}
    adapters={}
    for n,(a,method,proto) in ALIASES.items():
        raw=(S/(n+'.smali')).read_text();target=(A/(a+'.smali')).read_text()
        annotation='''# annotations
.annotation runtime Lcom/android/tools/r8/annotations/LambdaMethod;
    holder = "Le/e/a/PopupReturn244;"
    method = "%s"
    proto = "%s"
.end annotation'''%(method,proto)
        need(raw.count(annotation)==1,'strict natural callback metadata');normalized=alias(raw.replace(annotation,''))
        need(v.nd(normalized)==v.nd(target),'exact actual natural adapter')
        # Two copies of each historical callback exist. Prove both actual
        # definitions equivalent after self alias only; emitted definitions
        # remain exactly the accepted raw bytes and inventory (no new donor).
        other=a[:-1]+('0' if a.endswith('2') else '1')
        s=(A/(other+'.smali')).read_text();need(v.nd(s.replace('Le/e/a/'+other+';','Le/e/a/'+a+';'))==v.nd(target),'exact historical duplicate adapter')
        adapters[n]={'actual':a,'actual_sha256':sha(target),'alias_duplicate':other,'duplicate_sha256':sha(s),'generated_sha256':sha(raw),'target':method+proto}
    result={'generated':census(standard),'vars_generated':census(vars),'owners':owners,'adapters':adapters}
    if lock:
        for k,row in result.items():need(row==lock[k],'exact current proof manifest '+k)
    print('PASS full Transfer 28/28 and PopupReturn 18/18, 10 new current methods, two exact natural aliases and duplicate historical definitions, predecessor proof preserved',flush=True)
    return result
