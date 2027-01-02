"""Source-only NormalVideoInsets all methods and narrowly selected UiDialogs."""
import importlib.util,hashlib,re,types
from pathlib import Path
def need(x,m):
    if not x:raise ValueError(m)
def digest(p):return hashlib.sha256(Path(p).read_bytes()).hexdigest()
def sha(s):return hashlib.sha256(s.encode()).hexdigest()
def engine(revs):
    spec=importlib.util.spec_from_file_location('inset_base',revs/'v2.7.3-dev.114/tests/verify_nicolive.py')
    m=importlib.util.module_from_spec(spec);spec.loader.exec_module(m);p=m.engine(revs)
    file=revs/'v2.7.3-dev.110/tests/verify_comment_sources.py';src=file.read_text()
    marker="    v=types.ModuleType('comment_current_proof_engine')"
    need(src.count(marker)==1,'exact predecessor interpreter')
    src=src.replace(marker,'''    once(r"(\\[Ljava/lang/(?:Object|String|Class);)", r"(\\[L(?:java/lang/(?:Object|String|Class)|android/view/View);)")
    once("('[Ljava/lang/Object;',1),", "('[Ljava/lang/Object;',1),('[Ljava/lang/Object;',2),('[Landroid/view/View;',3),")
    once("        elif op.startswith(('add-',", """        elif op=='rsub-int':
            dst,src,lit=p;put(dst,('sub-int',int(lit,0),get(src)))
        elif op.startswith(('add-',""")
'''+marker)
    cc=types.ModuleType('insets_typed');exec(compile(src,str(file),'exec'),cc.__dict__)
    p.u.cc=cc;p.u.v=p.v=cc.engine(revs/'v2.7.3-dev.109/tests/proof_engine.py')
    return p
def verify_method(p,n,k,a,b):
    need(a.splitlines()[0]==b.splitlines()[0],'exact method ABI '+k)
    norm=lambda s:p.u.cc.norm(p.v,s)
    if norm(a)==norm(b):return 'exact',[0,0]
    aa,bb=p.u.cc.as_static(a,'Le/e/a/'+n+';'),p.u.cc.as_static(b,'Le/e/a/'+n+';')
    if n=='NormalVideoInsets':
        if k.startswith('glassAfterLayout255('):
            return 'induction',list(p.u.cuts(aa,bb,':goto_56',':goto_56',['v2','v1'],['v2','v1']))
        if k.startswith('restoreGlass253('):
            return 'induction',list(p.u.cuts(aa,bb,':goto_14',':goto_14',['v1','v0'],['v1','p0']))
        if k.startswith('updateGlass253('):
            # Original p1 is the caller reference, never redefined before the
            # second check-cast. The first cast of the same reference dominates
            # the second; this cannot add a ClassCastException or mutate state.
            start='    move-object v1, p1\n\n    check-cast v1, Lcom/sauzask/nicoid/NicoidVideoFragment;'
            extra='    check-cast p1, Lcom/sauzask/nicoid/NicoidVideoFragment;'
            need(aa.count(start)==aa.count(extra)==1 and aa.index(start)<aa.index(extra),'exact repeated cast')
            segment=aa[aa.index(start):aa.index(extra)]
            need(not re.search(r'(?m)^    (?:move(?:-result)?(?:-object)?|iget(?:-object)?|const(?:/\w+)?|sget(?:-object)?) p1\b',segment),'original p1 stable')
            need(not re.search(r'(?m)^    :\w+',segment),'no alternate path into repeated cast')
            aa=aa.replace(extra+'\n','')
            return 'dominated-cast',list(p.u.complete_effects(aa,bb))
    if n=='UiDialogs':
        if k.startswith('choiceMix('):
            return 'induction',list(p.u.cuts(aa,bb,':goto_4',':goto_3',['p0','p1','p2','v0','v1'],['p0','p1','p2','v0','v1']))
        if k.startswith('glassModalAlpha259('):
            return 'induction',list(p.u.cuts(aa,bb,':goto_15',':goto_12',['p0','p1','p2','v0'],['p0','p1','p2','p3'],{'v3':-16777216,'v4':-1},{}))
    return 'effects',list(p.u.complete_effects(aa,bb))
def verify(revs,actual,ins,ins26,ui):
    p=engine(revs);out={}
    for n in ('NormalVideoInsets','NormalVideoInsets$Alignment','UiDialogs'):
        old=actual/(n+'.smali');gen=(ui if n=='UiDialogs' else ins)/(n+'.smali');x,y=old.read_text(),gen.read_text()
        am,gm=p.methods(x),p.methods(y)
        full=n!='UiDialogs'
        if full:
            need(p.classabi(x)==p.classabi(y) and set(am)==set(gm),'complete inset ABI')
            selected=set(am)
        else:
            selected={k for k,b in gm.items() if 'AssertionError' not in b}
            need(set(gm)-selected=={'owner(Landroid/content/Context;)Landroid/content/Context;','accent(Landroid/content/Context;)I','surface(Landroid/content/Context;)I','glassTopOwner7(Landroid/view/View;Landroid/view/View;Landroid/view/View;Landroid/view/View;)Z'},'only four compile-only declarations')
        rows={}
        for k in sorted(selected):
            a,b=am[k],gm[k];alt=n=='NormalVideoInsets' and k.startswith('bindGlass255(')
            if alt:b=p.methods((ins26/(n+'.smali')).read_text())[k]
            mode,paths=verify_method(p,n,k,a,b)
            rows[k]={'actual_sha256':sha(a),'generated_sha256':sha(b),'mode':mode,'paths':paths,**({'proof_api':26} if alt else {})}
        out[n]={'actual_count':len(am),'complete':full,'methods':rows,'actual_sha256':digest(old),'generated_sha256':digest(gen)}
    need([len(out[n]['methods']) for n in ('NormalVideoInsets','NormalVideoInsets$Alignment','UiDialogs')]==[21,5,22],'exact method scope')
    print('PASS complete NormalVideoInsets 21 methods + prior Alignment 5; selected UiDialogs 22 methods; no runtime donor',flush=True)
    return out
