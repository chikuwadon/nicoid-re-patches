"""Complete current comment source proof, using exact executable / predecessor symbolic
paths, and reviewed induction cuts for all five iterative methods. No runtime donor.
"""
import hashlib,json,re,sys,types
from pathlib import Path
from collections import Counter
def need(ok,msg):
    if not ok:raise ValueError(msg)
def digest(p):return hashlib.sha256(p.read_bytes()).hexdigest()
def sha(s):return hashlib.sha256(s.encode()).hexdigest()
def extend(s):
    # The existing interpreter already validates wide pairs.  Additional operations
    # are only those actually present in the current layout algorithm.
    def once(a,b):
        nonlocal s
        need(s.count(a)==1,'engine extension anchor '+a[:70]);s=s.replace(a,b,1)
    once("'int-to-long','float-to-double'):","'int-to-long','float-to-double','double-to-int'):")
    once("elif op.startswith('if-'):","elif op=='neg-float':\n            dst,src=p;put(dst,(op,get(src)))\n        elif op.startswith('if-'):")
    # Inject each typed handler separately. The same target for two catch types
    # and separate identical return handlers are equivalent with exact effects.
    once("if throw_at==i:\n            need(len(handlers_here)==1,'exception injection outside exact catch')\n            typ,target=handlers_here[0];exception=('exception',i,typ);pc=target",
         "if throw_at==i or (isinstance(throw_at,tuple) and throw_at[0]==i):\n            selected=[(t,d) for t,d in handlers_here if not isinstance(throw_at,tuple) or t==throw_at[1]]\n            need(len(selected)==1,'exception injection outside exact catch')\n            typ,target=selected[0];exception=('exception',i,typ);pc=target")
    once("pc=0;steps=0;branches=0;pending=None;exception=None;chosen=iter(choices)","pc=0;steps=0;branches=0;pending=None;exception=None;chosen=iter(choices);locks=[]")
    once("pc=labels[label]+1","pc=labels[label]+1\n        locks.extend(get(r) for r in (entry[4] if len(entry)>4 else []))")
    once("events.append((('cutpoint',name,tuple(get(r) for r in regs)),()))",
         "need(locks==[get(r) for r in (entry[4] if len(entry)>4 else [])],'cutpoint monitor ownership drift')\n            events.append((('cutpoint',name,tuple(get(r) for r in regs)),()))")
    once("elif op in ('monitor-enter','monitor-exit'):\n            res=event((op,get(arg)))\n            if res==('exception-marker',):continue",
         """elif op=='monitor-enter':
            val=get(arg);res=event((op,val))
            if res==('exception-marker',):continue
            locks.append(val)
        elif op=='monitor-exit':
            val=get(arg)
            # monitor-exit cannot throw NPE or IllegalMonitorStateException for
            # the non-null, still-owned exact monitor we acquired on this path.
            need(bool(locks) and locks[-1]==val,'release of unowned monitor')
            locks.pop();event((op,val),throwing=False)""")
    once("need(next(chosen,None) is None,'unused choice at throw')","need(not locks,'caught throw leaks monitor');need(next(chosen,None) is None,'unused choice at throw')")
    once("events.append((('return',op,val),()));need(next(chosen,None) is None,'unused choice');return events",
         "need(not locks,'return leaks monitor');events.append((('return',op,val),()));need(next(chosen,None) is None,'unused choice');return events")
    return s
def load_engine(earlier,predecessor):
    need(digest(earlier)=='62b67ec843c5d57952b36102757f3e8ab2a88f5ffeaed127028003f62b76e1c4','previous proof pin')
    s=earlier.read_text();a="exec(compile(s,str(path),'exec'),v.__dict__)"
    need(s.count(a)==1,'earlier proof extension anchor')
    old=types.ModuleType('prior_comment_engine');old.__dict__['extend']=extend
    exec(compile(s.replace(a,"exec(compile(extend(s),str(path),'exec'),v.__dict__)"),str(earlier),'exec'),old.__dict__)
    # Preserve the predecessor's strict compare for already-proven nested catch
    # methods and all earlier method pins; use this extra engine only for new cases.
    return old,old.engine(predecessor)
def compare(v,a,b,cuts_a=None,cuts_b=None,starts=(None,),normalize=None):
    normalize=normalize or (lambda x:x)
    aa=v.parse(a);bb=v.parse(b);need(aa[0]==bb[0] and aa[3]==bb[3],'method ABI/annotation')
    total=caught=0
    for start in starts:
        ap=v.paths(a,18,cuts=cuts_a,start=start);bp=v.paths(b,18,cuts=cuts_b,start=start)
        need(normalize(ap)==normalize(bp),'path effects mismatch at '+str(start))
        def complete(body,cuts,prefix=()):
            try:v.trace(body,prefix,max_branches=18,cuts=cuts,start=start);return
            except v.NeedChoice:
                need(len(prefix)<18,'path coverage bound');complete(body,cuts,prefix+(False,));complete(body,cuts,prefix+(True,))
        complete(a,cuts_a);complete(b,cuts_b)
        total+=len(ap)
        for pre,events in ap.items():
            for i,(ev,handlers) in enumerate(events):
                if not handlers:continue
                before=sum(1 for e,h in events[:i] if e[0]=='branch')
                for t in set(handlers):
                    x=v.trace(a,pre[:before],throw_at=(i,t),max_branches=18,cuts=cuts_a,start=start)
                    y=v.trace(b,pre[:before],throw_at=(i,t),max_branches=18,cuts=cuts_b,start=start)
                    need(normalize(x)==normalize(y),'exception effects mismatch '+str(start));caught+=1
    return total,caught
def entry(name,regs,fixed=None,aliases=None,locks=None):
    return (name,regs,fixed or {},aliases or {},locks or [])
def loop_cuts(typ,name):
    if typ=='CommentFrames' and name=='refreshActiveFps':
        c=entry('iterate',['v0','v1'],locks=['v0'])
        return {':goto_b':c},{':goto_b':c},(None,'iterate')
    if typ=='CommentRate221' and name=='window':
        return {':goto_b':entry('unwrap',['v0','v1'])},{':goto_7':entry('unwrap',['p0','v0'])},(None,'unwrap')
    if typ=='ScrollingTimeline267':
        if name=='frame':
            e=entry('compact',['p0','p1','p2','p3','p4'])
            return {':goto_1e':e},{':goto_1e':e},(None,'compact')
        if name=='resizeViewport':
            e=entry('active',['p0','p3','p4','p5','p6','p7','p1','v3','v4'])
            a=entry('waiting',['p0','p3','p4','p5','p6','v3','v4','p1'],aliases={'v2':'p3','v5':'p4','v6':'p6'})
            b=entry('waiting',['p0','p3','p4','p5','p6','v3','v4','p2'])
            return {':goto_37':e,':goto_5a':a},{':goto_35':e,':goto_41':b},(None,'active','waiting')
        if name=='showWaiting':
            e=entry('waiting',['p0','p2','p3','p4','p5','p6','p7','v9','v10','v11'])
            return {':goto_1a':e},{':goto_1b':e},(None,'waiting')
        if name=='top':
            params=['p0','p1','p2','p3','p4','p5','p6','p7','p8']
            act=entry('active',params+['v2','v3','v5','v8'],{'v4':1,'v6':0,'v7':0},{'v0':'p0','v1':'p3'})
            row=entry('row',params+['v2','v3','v4','v5','v8','v9','v10','v11','v12'],aliases={'v0':'p0'})
            best=entry('best',['p0','v2','v3','v4','v6'],{'v7':0},{'v0':'p0'})
            return {':goto_29':act,':goto_ba':row,':goto_e8':best},{':goto_29':act,':goto_d6':row,':goto_33':best},(None,'active','row','best')
    return None
def normalize_wait_width_only(obj):
    # First padding read from iterator-acquired Entry; exact event index varies
    # when the budget is present. Only canonicalize this one expression.
    if isinstance(obj,dict):return {k:normalize_wait_width_only(v) for k,v in obj.items()}
    need(isinstance(obj,list),'reviewed path list')
    ids=[i for i,(ev,_) in enumerate(obj) if ev[:2]==('read','iget') and ev[3]=='Le/e/a/ScrollingTimeline267$Entry;->padding:F']
    if not ids:return obj
    w=('int-to-float',('live','waiting',2));f=('event',ids[0],'F')
    def walk(x):
        if isinstance(x,tuple):
            v=tuple(walk(r) for r in x)
            if v==('add-float',w,f):return ('add-float',f,w)
            return v
        if isinstance(x,list):return [walk(r) for r in x]
        return x
    return walk(obj)
def strip_window_guard(x):
    # API26+ candidate minimum implies SDK_INT>=23 on every supported runtime.
    # The source guard stays and prior actual runtime guard is retained; D8
    # eliminated only this range test. Preserve the SDK field read itself.
    pat='    const/16 v1, 0x17\n\n    if-lt v0, v1, :cond_2a\n'
    need(x.count(pat)==1,'exact old API guard')
    return x.replace(pat,'',1)
def normalize_alias(g):
    alias='Le/e/a/CommentStyle$0;';actual='Le/e/a/CommentStyle$$ExternalSyntheticLambda0;'
    return g.replace(alias,actual)
def callback(v,a,g):
    ann=re.search(r'# annotations\n.annotation runtime Lcom/android/tools/r8/annotations/LambdaMethod;\n.*?\.end annotation\n\n\n',g,re.S)
    need(ann and 'holder = "Le/e/a/CommentStyle;"' in ann[0] and 'method = "lambda$0"' in ann[0] and 'proto = "(Landroid/content/SharedPreferences;Ljava/lang/String;)V"' in ann[0],'natural callback exact bind')
    need(v.nd(a)==v.nd(normalize_alias(g.replace(ann[0],''))),'natural callback actual complete class ABI/target')
def check(a_root,g_root,r_root,earlier,predecessor):
    e,v=load_engine(earlier,predecessor)
    old_module=types.ModuleType('comment_prior')
    exec(compile(earlier.read_text(),str(earlier),'exec'),old_module.__dict__)
    prior=old_module.engine(predecessor)
    out={}
    types_to_check=['CommentFrames','CommentRate221','CommentStyle','ScrollingTimeline267']
    for t in types_to_check:
        a=a_root/(t+'.smali');g=(r_root if t=='CommentRate221' else g_root)/(t+'.smali')
        aa=prior.methods(a.read_text());gg=prior.methods(g.read_text())
        hd=lambda s:[l for l in v.nd(s.split('.method ',1)[0]) if not l.startswith('.source ')]
        need(hd(a.read_text())==hd(g.read_text()),'whole class/field ABI '+t)
        need(aa.keys()==gg.keys(),'whole actual method set '+t)
        methods={}
        for k,x in aa.items():
            y=gg[k];need(x.splitlines()[0]==y.splitlines()[0],'member ABI '+k)
            n=k.split('(')[0]
            yy=normalize_alias(y) if t=='CommentStyle' and n=='<clinit>' else y
            kind='exact-executable';p=c=0
            if old_module.norm(prior,x)!=old_module.norm(prior,yy):
                lc=loop_cuts(t,n);kind='symbolic'
                xx=strip_window_guard(x) if t=='CommentRate221' and n=='window' else x
                try:
                    if lc:
                        a_c,b_c,st=lc
                        p,c=compare(v,old_module.as_static(xx,'Le/e/a/'+t+';'),old_module.as_static(yy,'Le/e/a/'+t+';'),a_c,b_c,st,normalize=normalize_wait_width_only if n=='showWaiting' else None);kind='induction-cuts'
                    elif (t,n) in {('CommentRate221','viewHint'),('CommentRate221','configure'),('CommentStyle','initialize')}:
                        xa=xx.replace(' declared-synchronized ',' ') if n=='initialize' else xx
                        ya=yy.replace(' declared-synchronized ',' ') if n=='initialize' else yy
                        p,c=compare(v,old_module.as_static(xa,'Le/e/a/'+t+';'),old_module.as_static(ya,'Le/e/a/'+t+';'));kind='typed-lock-handler-paths'
                    else:p,c=prior.compare(old_module.as_static(xx,'Le/e/a/'+t+';'),old_module.as_static(yy,'Le/e/a/'+t+';'))
                except Exception as exc:
                    print('FAIL',t,k,exc,flush=True);continue
            methods[k]={'actual_sha256':sha(x),'generated_sha256':sha(y),'kind':kind,'paths':p,'caught_paths':c}
            print('PASS',t,n,kind,p,c,flush=True)
        out[t]={'actual_sha256':digest(a),'generated_sha256':digest(g),'full':len(methods)==len(aa),'actual_count':len(aa),'methods':methods}
    a=a_root/'CommentStyle$$ExternalSyntheticLambda0.smali';g=g_root/'CommentStyle$0.smali'
    callback(v,a.read_text(),g.read_text())
    out['CommentStyle$$ExternalSyntheticLambda0']={'actual_sha256':digest(a),'generated_sha256':digest(g),'full':True,'actual_count':2,'methods':{k:{'actual_sha256':sha(x),'generated_sha256':sha(prior.methods(g.read_text())[k]),'kind':'natural-adapter','paths':0,'caught_paths':0} for k,x in prior.methods(a.read_text()).items()}}
    # Existing nested definitions are emitted by the newly selected enclosing
    # Java owners; reconfirm every one, not just the new outer methods.
    preserved={}
    for t in ('CommentMotion','CommentStyle$Entry','ScrollingTimeline267$Entry','ScrollingTimeline267$FrameBudget'):
        a=a_root/(t+'.smali');g=g_root/(t+'.smali')
        aa=prior.methods(a.read_text());gg=prior.methods(g.read_text())
        hd=lambda text:[l for l in prior.nd(text.split('.method ',1)[0]) if not l.startswith('.source ')]
        need(hd(a.read_text())==hd(g.read_text()) and aa.keys()==gg.keys(),'prior current nested ABI '+t)
        methods={}
        for k,x in aa.items():
            y=gg[k];need(x.splitlines()[0]==y.splitlines()[0],'prior nested member ABI')
            kind='exact-executable';p=c=0
            if old_module.norm(prior,x)!=old_module.norm(prior,y):
                p,c=prior.compare(old_module.as_static(x,'Le/e/a/'+t+';'),old_module.as_static(y,'Le/e/a/'+t+';'));kind='symbolic'
            methods[k]={'actual_sha256':sha(x),'generated_sha256':sha(y),'kind':kind,'paths':p,'caught_paths':c}
        preserved[t]={'actual_sha256':digest(a),'generated_sha256':digest(g),'full':True,'actual_count':len(aa),'methods':methods}
    need(sum(r['actual_count'] for r in preserved.values())==32,'prior generated Motion/nested method count')
    need(all(r['full'] for r in out.values()) and sum(r['actual_count'] for r in out.values())==54,'all residual comment owners exact method coverage')
    out.update(preserved)
    return out
if __name__=='__main__':
    o=check(*map(Path,sys.argv[1:6]));print('RESULT',[(k,len(r['methods']),r['actual_count']) for k,r in o.items()])
    if len(sys.argv)>6:Path(sys.argv[6]).write_text(json.dumps(o,sort_keys=True,indent=2)+'\n')
