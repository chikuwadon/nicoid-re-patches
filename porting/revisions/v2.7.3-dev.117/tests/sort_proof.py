"""Proof-only successors to the pinned dev116 dialog interpreter."""
import sys,types,importlib.util
from pathlib import Path
def engine(revs):
    f=revs/'v2.7.3-dev.116/tests/verify_dialogs_next.py'
    spec=importlib.util.spec_from_file_location('prev_sort',f);prev=importlib.util.module_from_spec(spec);spec.loader.exec_module(prev)
    # Extend only the new typed instructions and exact array shapes below. The
    # pinned previous interpreter validates all remaining opcode/event types.
    m,p=prev.engine(revs)
    base=revs/'v2.7.3-dev.110/tests/verify_comment_sources.py'
    src=base.read_text()
    prev.need(prev.digest(base)=='62b67ec843c5d57952b36102757f3e8ab2a88f5ffeaed127028003f62b76e1c4','pinned predecessor typed interpreter')
    marker="    v=types.ModuleType('comment_current_proof_engine')"
    operations=[
        (r"(\[Ljava/lang/(?:Object|String|Class);)",r"(\[L(?:java/lang/(?:Object|String|Class)|android/view/View);|\[I)"),
        ("('[Ljava/lang/Object;',1),","('[Ljava/lang/Object;',1),('[Ljava/lang/Object;',2),('[Ljava/lang/Object;',3),('[Landroid/view/View;',3),('[I',1),('[I',4),"),
        ("event(('array-write','aput-object',v,ix,item))","event(('array-write','aput' if typ=='[I' else 'aput-object',v,ix,item))"),
        ("        elif op.startswith(('add-',","        elif op in ('rsub-int','rsub-int/lit8'):\n            dst,sr,lit=p;put(dst,('sub-int',int(lit,0),get(sr)))\n        elif op=='neg-int':\n            dst,sr=p;put(dst,('neg-int',get(sr)))\n        elif op.startswith(('add-',"),
    ]
    prev.need(src.count(marker)==1,'exact predecessor interpreter')
    src=src.replace(marker,''.join(f"    once({a!r},{b!r})\n" for a,b in operations)+marker)
    # Add double narrowing only within the existing verified wide pair conversion.
    prev.need(src.count("('int-to-float','float-to-int','long-to-float','int-to-long','float-to-double')")==1,'exact wide conversion anchor')
    src=src.replace("('int-to-float','float-to-int','long-to-float','int-to-long','float-to-double')","('int-to-float','float-to-int','long-to-float','int-to-long','float-to-double','double-to-int')")
    cc=types.ModuleType('sort_typed')
    exec(compile(src,str(base),'exec'),cc.__dict__)
    p.u.cc=cc;p.u.v=p.v=cc.engine(revs/'v2.7.3-dev.109/tests/proof_engine.py')
    return prev,(m,p)
def normal(t):
    # Only the bitwise 32-bit OR tree and 2*x vs x<<1; no FP or arbitrary
    # arithmetic reassociation. These operations are exact in DEX int width.
    if not isinstance(t,tuple):return t
    t=tuple(normal(x) for x in t)
    if len(t)==3 and t[0]=='shl-int' and t[2] in (1,2):t=('mul-int',t[1],1<<t[2])
    if len(t)==3 and t[0]=='mul-int' and isinstance(t[2],int) and t[2] in (2,4) and isinstance(t[1],tuple) and len(t[1])==3 and t[1][0]=='mul-int' and t[1][2]==2:return ('mul-int',t[1][1],t[1][2]*t[2])
    if len(t)==3 and t[0]=='or-int':
        def terms(x):
            return list(x[1]) if isinstance(x,tuple) and len(x)==2 and x[0]=='int-or-terms' else [x]
        return ('int-or-terms',tuple(sorted(terms(t[1])+terms(t[2]),key=repr)))
    return t
def cuts_compare(p,aa,bb,ca,cb,collapse=None):
    # All cutpoint loop prefixes and *each* arbitrary corresponding live-state
    # induction are exhaustively enumerated, no bounded loop unrolling.
    def allpaths(body,cuts,start):
        out={}
        def visit(prefix):
            try:out[prefix]=p.v.trace(body,prefix,cuts=cuts,start=start,max_branches=25)
            except p.v.NeedChoice:
                prev_need(len(prefix)<25,'complete cutpoint branch exploration')
                visit(prefix+(False,));visit(prefix+(True,))
        visit(())
        return out
    def prev_need(ok,msg):
        if not ok:raise ValueError(msg)
    prev_need(not p.v.parse(aa)[-1] and not p.v.parse(bb)[-1],'no handler omitted by loop proof')
    c=0
    for start in [None]+[x[0] for x in ca.values()]:
        ap,bp=allpaths(aa,ca,start),allpaths(bb,cb,start)
        if collapse is not None and start is None:
            # Actual selects the same immutable boolean p5 at three consecutive
            # pre-loop branches. Drop infeasible contradictory choices only.
            x={normal(q) for v in ap.values() if (q:=collapse(v)) is not None}
            y={normal(q) for v in bp.values() if (q:=collapse(v)) is not None}
            prev_need(len(ap)==8 and len(bp)==len(x)==len(y)==2 and x==y,'exact same-direction pre-loop choices')
            c+=len(x)
        else:
            prev_need({k:normal(tuple(v)) for k,v in ap.items()}=={k:normal(tuple(v)) for k,v in bp.items()},'all integer loop/branch/ordered effects')
            c+=len(ap)
    return [c,0]
def prove(revs,k,a,b):
    prev,(m,p)=engine(revs)
    prev.need(a.splitlines()[0]==b.splitlines()[0],'exact method ABI')
    aa,bb=map(lambda x:p.u.cc.as_static(x,'Le/e/a/UiDialogs;'),(a,b))
    name=k.split('(')[0]
    prev.need(name in {'glassSortGeometry253', 'glassSortPane38', 'glassBox22', 'glassSortCrop253', 'glassBlend23', 'glassCompose258', 'cropGeometry261', 'glassSort33'},'exact reviewed sort method scope')
    if name=='glassBlend23':
        ca={':goto_10':('blend',['p0','p1','p2','v1','v2'],{'v0':100})};cb={':goto_e':ca[':goto_10']}
        return 'integer-induction',cuts_compare(p,aa,bb,ca,cb)
    if name=='glassBox22':
        # row, first window, sliding window. Preserve array arguments,
        # direction, radius, rows/cols, stride/kernel, row/base/index and sums.
        pairs=[(':goto_1c',':goto_18','row',[]),(':goto_2a',':goto_25','window',['v8','v9','v10','v11','v12']),(':goto_2d',':goto_28','slide',['v8','v9','v10','v11','v12'])]
        ca={old:(label,['p0','p1','p2','p5','v0','v1','v2','v4','v5','v7']+extra,{'v3':1,'v6':0}) for old,new,label,extra in pairs}
        cb={new:(label,['p0','p1','p2','p5','v0','v3','v2','v4','v5','v7']+extra,{'v16':1,'v6':0}) for old,new,label,extra in pairs}
        return 'integer-induction',cuts_compare(p,aa,bb,ca,cb,prev.pure_repeated_branch)
    if name=='glassCompose258':
        return 'integer-scaled-effects',cuts_compare(p,aa,bb,{}, {})
    if name=='cropGeometry261':
        # Last write and immediately subsequent width/height threshold test,
        # with no external calls, array mutation, or reassignment. Compiler
        # retains the just-written height value instead of reloading it.
        old='    aput v6, v3, v5\n\n    aget v6, v3, v15\n\n    if-lt v6, v14, :cond_107\n\n    aget v6, v3, v5'
        new=old.replace('    aput v6, v3, v5','    aput v6, v3, v5\n\n    move/from16 p2, v6').replace('    aget v6, v3, v5','    move/from16 v6, p2')
        prev.need(aa.count(old)==1 and aa.count('p2')==2 and '.registers 23' in aa and 'v19' not in aa,'reviewed freshly written height and dead scratch register')
        return 'same-newly-written-array-value',list(p.u.complete_effects(aa.replace(old,new),bb))
    return prev.proof(m,p,'UiDialogs',k,a,b)
