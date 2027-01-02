"""Current strict Inline UI/data source proof, isolated from the runtime."""
import importlib.util,types,re,hashlib
from pathlib import Path
D='VideoTabInlineController248'
def need(ok,msg):
 if not ok:raise ValueError(msg)
def mod(n,f):
 s=importlib.util.spec_from_file_location(n,f);m=importlib.util.module_from_spec(s);s.loader.exec_module(m);return m
def engine(rev):
 # Reuse actual previous Inline interpreter. Only exact filled object[6]
 # initializer and existing guarded wide long-to-int are added here.
 p=mod('inline_ui_nico',rev/'v2.7.3-dev.114/tests/verify_nicolive.py').engine(rev)
 f=rev/'v2.7.3-dev.110/tests/verify_comment_sources.py';s=f.read_text()
 need(hashlib.sha256(f.read_bytes()).hexdigest()=='62b67ec843c5d57952b36102757f3e8ab2a88f5ffeaed127028003f62b76e1c4','exact pinned typed predecessor')
 marker="    v=types.ModuleType('comment_current_proof_engine')"
 rules=[
  ("('[Ljava/lang/Object;',1),","('[Ljava/lang/Object;',1),('[Ljava/lang/Object;',6),"),
 ]
 # filled range converted to an explicit register list in proof only (exact
 # six consecutive register operands, [Ljava/lang/Object; only).
 need(s.count(marker)==1,'exact predecessor extension')
 s=s.replace(marker,''.join(f"    once({a!r},{b!r})\n" for a,b in rules)+marker)
 anchor="('int-to-float','float-to-int','long-to-float','int-to-long','float-to-double')"
 need(s.count(anchor)==1,'exact wide conversion anchor')
 s=s.replace(anchor,"('int-to-float','float-to-int','long-to-float','int-to-long','float-to-double','long-to-int')")
 cc=types.ModuleType('inline_ui_typed');exec(compile(s,str(f),'exec'),cc.__dict__)
 p.u.cc=cc;p.u.v=p.v=cc.engine(rev/'v2.7.3-dev.109/tests/proof_engine.py')
 return p
def finite(p,a,b,ca=None,cb=None):
 ca=ca or {};cb=cb or {};ac=p.v.parse(a)[-1];bc=p.v.parse(b)[-1]
 need([x[0] for x in ac]==[x[0] for x in bc],'exact typed catch order')
 def paths(body,cuts,start,prefix=(),throw_at=None):
  out={}
  def walk(q):
   try:out[q]=p.v.trace(body,q,max_branches=35,cuts=cuts,start=start,throw_at=throw_at)
   except p.v.NeedChoice:
    need(len(q)<35,'complete branch proof');walk(q+(False,));walk(q+(True,))
  walk(prefix);return out
 total=exceptions=0
 for start in [None]+[x[0] for x in ca.values()]:
  ap,bp=paths(a,ca,start),paths(b,cb,start);need(ap==bp,'all ordered normal effects incl cutpoint/handlers')
  total+=len(ap)
  for typ in dict.fromkeys(x[0] for x in ac):
   sub=lambda s:'\n'.join(l for l in s.splitlines() if not l.strip().startswith(('.catch ','.catchall ')) or l.strip().startswith('.catch '+typ+' ') or (typ=='Ljava/lang/Throwable;' and l.strip().startswith('.catchall ')))
   aa,bb=sub(a),sub(b)
   ar,br=paths(aa,ca,start),paths(bb,cb,start);need(ar==br and len(ar)==len(ap),'complete individual catch protection')
   seen=set()
   for path,events in ar.items():
    for i,(ev,hs) in enumerate(events):
     if not hs:continue
     need(hs==(typ,),'single caught type')
     pre=path[:sum(x[0][0]=='branch' for x in events[:i])]
     if (i,pre) in seen:continue
     seen.add((i,pre));x,y=paths(aa,ca,start,pre,i),paths(bb,cb,start,pre,i);need(x==y,'all caught continuation effects');exceptions+=len(x)
 return total,exceptions
def prove(rev,k,a,b,mode):
 old=mod('inline_prev_more',rev/'v2.7.3-dev.117/tests/verify_inline_more.py')
 p=engine(rev);need(a.splitlines()[0]==b.splitlines()[0] and p.v.parse(a)[3]==p.v.parse(b)[3],'exact method ABI/annotations')
 if p.u.cc.norm(p.v,a)==p.u.cc.norm(p.v,b):return 'exact',0,0
 n=k.split('(')[0];need(n in {'relatedListHost279', 'decodeInfo248', 'ambientTab37', 'valid248', 'fromFeed257', 'pendingAnchor313', 'inlinePlayerView', 'showInfoLoading266', 'dispatchInfo311', 'tablet', 'startup248', 'onTitle248', 'updateInlineViewport', 'loadInfo', 'predictiveLabel312', 'snapshot', 'uniqueReturnHost248', 'fitInlineChrome', 'ensureArea', 'relatedSnapshot279'},'exact assigned UI proof scope');aa,bb=[p.u.cc.as_static(x,'Le/e/a/'+D+';') for x in (a,b)]
 if n in {'predictiveLabel312','updateInlineViewport','snapshot'}:
  q,e=finite(p,aa,bb);return 'complete-typed-effects',q,e
 if n=='relatedSnapshot279':
  rg=r'(?m)^    filled-new-array/range \{v(\d+) \.\. v(\d+)\}, \[Ljava/lang/Object;$'
  def expand(match):
   lo,hi=map(int,match.groups());need(hi-lo==5,'exact six captured object values')
   return '    filled-new-array {'+', '.join('v'+str(i) for i in range(lo,hi+1))+'}, [Ljava/lang/Object;'
  bb,count=re.subn(rg,expand,bb);need(count==1,'one reviewed filled range')
  q,e=finite(p,aa,bb);return 'object-array-exact-effects',q,e
 if n=='inlinePlayerView' and mode=='release':
  ca={':goto_9':('parent',['p0','v1'],{'v0':0}),':goto_18':('context',['p0','v1','v4'],{'v0':0,'v2':0,'v3':1})};cb=ca
  q,e=finite(p,aa,bb,ca,cb);return 'two-loop-cut',q,e
 if n=='uniqueReturnHost248' and mode=='release':
  ca={':cond_6a':('hosts',['p0','p1'],{'v0':0,'v2':'com.sauzask.nicoid.NicoidVideoListActivity'})};cb={':goto_69':ca[':cond_6a']}
  q,e=finite(p,aa,bb,ca,cb);return 'host-loop-cut',q,e
 if n=='relatedListHost279':
  need(mode=='debug','debug retains exact SDK_INT field read')
  ca={':cond_6c':('hosts',['p0','v1'],{'v0':0})};cb={':goto_6b':ca[':cond_6c']}
  q,e=finite(p,aa,bb,ca,cb);return 'host-loop-cut',q,e
 if n=='startup248':
  need(mode=='debug','debug retains exact SDK_INT field read')
  guard='    sget v0, Landroid/os/Build$VERSION;->SDK_INT:I\n\n    const/16 v1, 0x13\n\n    const/4 v2, 0x0\n\n    if-lt v0, v1, :cond_94'
  need(aa.count(guard)==1 and bb.count('Landroid/os/Build$VERSION;->SDK_INT:I')==1,'exact obsolete API19 guard under min26')
  aa=aa.replace(guard,'    sget v0, Landroid/os/Build$VERSION;->SDK_INT:I\n\n    const/4 v2, 0x0')
  ca={':goto_47':('lists',['p0','p1','p2','v2'],{})};cb={':goto_42':('lists',['p0','p1','p2','v1'],{})}
  q,e=finite(p,aa,bb,ca,cb);return 'api26-list-loop-cut',q,e
 if n=='ensureArea':
  need(mode=='debug','debug retains exact SDK_INT field read')
  guard='    sget v0, Landroid/os/Build$VERSION;->SDK_INT:I\n\n    const/16 v1, 0x13\n\n    if-lt v0, v1, :cond_113'
  terminal='    :cond_113\n    new-instance v0, Ljava/lang/IllegalStateException;'
  need(aa.count(guard)==1 and aa.count(':cond_113')==2 and terminal in aa and 'Inline shell requires API 19' in aa and bb.count('Landroid/os/Build$VERSION;->SDK_INT:I')==1,'exact unreachable legacy API19 throw')
  aa=aa.replace(guard,'    sget v0, Landroid/os/Build$VERSION;->SDK_INT:I')
  q,e=finite(p,aa,bb);return 'api26-unreachable-guard',q,e
 return old.proof(p,k,a,b)
def inspect_workers(rev,actual,debug,public):
    """Retain the exact old EnclosingMethod metadata of worker $4 only.
    Actual runtime class is not replaced: dispatchInfo311 now genuinely
    contains the Java allocation, while the approved existing DEX still
    carries loadInfo as its historical enclosing method. Check both raw
    pins and run ALL prior worker metadata/method/callback/target proofs on
    one in-memory-compatible, otherwise byte-identical projection.
    """
    import tempfile
    old=mod('inline_worker_predecessor',rev/'v2.7.3-dev.117/tests/verify_inline_more.py')
    original=actual/(D+'$4.smali');generated=debug/(D+'$6.smali')
    a,b=original.read_text(),generated.read_text()
    old_annotation='.annotation system Ldalvik/annotation/EnclosingMethod;\n    value = Le/e/a/VideoTabInlineController248;->loadInfo(Le/e/a/VideoTabInlineController248$Request;)V\n.end annotation'
    new_annotation=old_annotation.replace('->loadInfo(','->dispatchInfo311(')
    need(a.count(old_annotation)==1 and new_annotation not in a and b.count(new_annotation)==1 and old_annotation not in b,'exact old/new EnclosingMethod annotations')
    z=b.replace(new_annotation,old_annotation,1)
    need(z.replace(old_annotation,new_annotation,1)==b,'only reviewed enclosing metadata projection')
    with tempfile.TemporaryDirectory(dir=debug.parent) as t:
        t=Path(t)
        (t/(D+'$6.smali')).write_text(z)
        (t/(D+'$6$1.smali')).write_bytes((debug/(D+'$6$1.smali')).read_bytes())
        rows,bindings=old.inspect_workers(rev,actual,t,public)
    row=rows[D+'$4'];need(row['actual_sha256']==old.digest(original) and row['generated_sha256']==old.sha(z),'exact historical/reconciled worker raw pins')
    row['projected_sha256']=row['generated_sha256']
    row['generated_sha256']=old.digest(generated)
    row['enclosing_method_compatibility']={'actual_annotation_sha256':old.sha(old_annotation),'generated_annotation_sha256':old.sha(new_annotation),'old':'loadInfo','new':'dispatchInfo311','runtime_metadata_retained':True}
    return rows,bindings
