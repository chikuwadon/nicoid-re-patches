"""Current multifaceted listener and selected outer dialog methods; source proof only."""
from pathlib import Path
import importlib.util,hashlib,re,types,json,sys
def need(ok,msg):
 if not ok:raise ValueError(msg)
def sha(s):return hashlib.sha256(s.encode()).hexdigest()
def digest(p):return hashlib.sha256(Path(p).read_bytes()).hexdigest()
def engine(revs):
 file=revs/'v2.7.3-dev.115/tests/verify_insets_dialogs.py'
 s=importlib.util.spec_from_file_location('prior_dialog_proof',file);m=importlib.util.module_from_spec(s);s.loader.exec_module(m)
 src=file.read_text()
 def once(a,b):
  nonlocal src
  need(src.count(a)==1,'exact prior engine anchor '+a);src=src.replace(a,b,1)
 once('java/lang/(?:Object|String|Class)|android/view/View);)',r'java/lang/(?:Object|String|Class)|android/view/View);|\\[I)')
 once("('[Landroid/view/View;',3),\")","('[Landroid/view/View;',3),('[I',1),\")")
 once('    once("        elif op.startswith', '''    once("event(('array-write','aput-object',v,ix,item))","event(('array-write','aput' if typ=='[I' else 'aput-object',v,ix,item))")
    once("        elif op.startswith''')
 z=types.ModuleType('expanded_dialog_proof');exec(compile(src,str(file),'exec'),z.__dict__)
 return m,z.engine(revs)
def paired_catches(p,a,b):
 ac=p.v.parse(a)[-1];bc=p.v.parse(b)[-1]
 types=['Ljava/lang/RuntimeException;','Ljava/lang/LinkageError;']
 need([q[0] for q in ac]==types==[q[0] for q in bc],'exact two unrelated catch types and order')
 ar=p.u.exhaustive(a);br=p.u.exhaustive(b);need(ar==br,'normal handlers across all ordered effects')
 count=0
 for typ in types:
  sub=lambda s:'\n'.join(l for l in s.splitlines() if not l.strip().startswith('.catch ') or l.strip().startswith('.catch '+typ+' '))
  n,e=p.u.complete_effects(sub(a),sub(b));need(n==len(ar),'all normal paths retained');count+=e
 return [len(ar),count]
def commuted(t,k):
 if isinstance(t,tuple):
  t=tuple(commuted(q,k) for q in t)
  # These bit operations and the rectangle coordinate integer addition are
  # commutative under exactly the existing 32-bit DEX arithmetic.
  if len(t)==3 and t[0] in ('and-int','or-int','add-int') and k.startswith(('glassAmbientClear37','glassFace17','glassPlate27','glassTabSelection36','glassSortScreenRect253')):
   return (t[0],*sorted(t[1:],key=repr))
  # Only the literal 0.1f times the clamped integer→float *0.01f factor.
  # Inputs are provably finite, including int→float of all signed ints.
  if k.startswith('glassModalRadius258') and len(t)==3 and t[0]=='mul-float' and 1036831949 in t[1:] and any(isinstance(q,tuple) and q[0]=='mul-float' and isinstance(q[1],tuple) and q[1][0]=='int-to-float' and q[2]==1008981770 for q in t[1:]):
   return (t[0],*sorted(t[1:],key=repr))
 return t
def pure_repeated_branch(events):
 # Event ids are renumbered after eliminating identical tests of the same
 # captured isPaddingRelative result. Contradictory paths are infeasible;
 # no call, field, allocation or actual decision is removed.
 out=[];ids={};choices={}
 def remap(t):
  if not isinstance(t,tuple):return t
  if len(t)==3 and t[0]=='event':
   need(t[1] in ids and ids[t[1]] is not None,'no reference to discarded branch event')
   return (t[0],ids[t[1]],t[2])
  return tuple(remap(q) for q in t)
 for i,(event,handlers) in enumerate(events):
  event=remap(event)
  if event[0]=='branch':
   pred,choice=event[1:]
   if pred in choices:
    if choices[pred]!=choice:return None
    ids[i]=None;continue
   choices[pred]=choice
  ids[i]=len(out);out.append((event,handlers))
 return tuple(out)
def proof(m,p,n,k,a,b):
 restore=n=='UiDialogs$0' and k=='<init>(Landroid/widget/AbsListView$OnScrollListener;Landroid/widget/AbsListView;)V' or n=='UiDialogs' and k.startswith('lambda$inputs$0(')
 if restore:
  need('synthetic ' in a.splitlines()[0] and a.splitlines()[0].replace('synthetic ','')==b.splitlines()[0],'exact compatibility synthetic flags')
  b=b.replace(b.splitlines()[0],a.splitlines()[0],1)
 need(a.splitlines()[0]==b.splitlines()[0],'actual selected declaration')
 if p.u.cc.norm(p.v,a)==p.u.cc.norm(p.v,b):return 'exact',[0,0]
 aa,bb=p.u.cc.as_static(a,'Le/e/a/'+n+';'),p.u.cc.as_static(b,'Le/e/a/'+n+';')
 if len(p.v.parse(aa)[-1])==2:return 'two-catch',paired_catches(p,aa,bb)
 cuts={
 'owner':(':goto_1',':goto_1',['p0','v0'],['p0','v0'],{},{}),
 'glassInlineChild35':(':goto_2',':goto_2',['p0','p1','v1'],['p0','p1','v1'],{'v0':0},{'v0':0}),
 'ownedBackdrop261':(':goto_12',':goto_11',['p0','v0','v1'],['p0','v0','v1'],{'v2':0},{'v2':0}),
 'blackPanels':(':goto_14',':goto_12',['v0','v1'],['p0','v0'],{},{}),
 'glassSafe17':(':goto_1f',':goto_1e',['p0','p1','p2','v0'],['p0','p1','p2','v0'],{'v1':1,'v2':0},{'v1':1,'v2':0}),
 'glassStatic24':(':goto_27',':goto_26',['p0','p1','p2','v0'],['p0','p1','p2','v0'],{'v1':1,'v2':0},{'v1':1,'v2':0})}
 name=k.split('(')[0]
 if n=='UiDialogs' and name in cuts:return 'loop-induction',list(p.u.cuts(aa,bb,*cuts[name]))
 if n=='UiDialogs' and name=='glassSortSameGeometry253':
  ca={':goto_6':('first',['p0','p1','v1'],{'v0':0}),':goto_a':('second',['p0','p1','v2'],{'v0':0})}
  cb={':goto_6':('first',['p0','p1','v1'],{'v0':0}),':goto_9':('second',['p0','p1','v2'],{'v0':0})}
  results=[p.v.compare(aa,bb,cuts_a=ca,cuts_g=cb,start=start,max_branches=20) for start in (None,'first','second')]
  return 'two-loop-induction',[sum(t[0] for t in results),sum(t[1] for t in results)]
 if n=='UiDialogs' and name=='glassSetView24':
  need(aa.count('invoke-virtual {p0}, Landroid/view/View;->isPaddingRelative()Z')==bb.count('invoke-virtual {p0}, Landroid/view/View;->isPaddingRelative()Z')==1,'single actual relative mode observation')
  ap=p.u.exhaustive(aa);bp=p.u.exhaustive(bb)
  a1={x for e in ap.values() if (x:=pure_repeated_branch(e)) is not None};b1={x for e in bp.values() if (x:=pure_repeated_branch(e)) is not None}
  need(len(ap)==8 and len(bp)==4 and len(a1)==len(b1)==2 and a1==b1,'exact two feasible padding directions')
  return 'same-test', [2,0]
 if n=='UiDialogs' and name=='glassSortScreenRect253':
  before='    aget v3, v0, v2\n\n    const/4 v4, 0x1\n\n    aget v5, v0, v4\n\n    aget v2, v0, v2'
  need(aa.count(before)==1,'same local initialized array and immutable repeated index before outside call')
  aa=aa.replace(before,before.replace('    aget v2, v0, v2','    move v2, v3'))
 if n=='UiDialogs' and name in ('glassAmbientClear37','glassFace17','glassPlate27','glassTabSelection36','glassSortScreenRect253','glassModalRadius258'):
  ap=p.u.exhaustive(aa);bp=p.u.exhaustive(bb)
  need({q:tuple(commuted(z,k) for z in e) for q,e in ap.items()}=={q:tuple(commuted(z,k) for z in e) for q,e in bp.items()},'exact ordered effects after limited arithmetic/local-read normalization')
  return 'limited-pure-normalization',[len(ap),0]
 if n=='UiDialogs' and name=='glassSeekLabel22':
  # StringBuilder append(String) / append(int) return this. Prove exactly
  # those three sites: no receiver mutation, no removed call or altered args.
  pairs=[
   ('    move-result-object v0\n\n    invoke-virtual {v0, p1}, Ljava/lang/StringBuilder;->append(I)','    move-object v0, v1\n\n    invoke-virtual {v0, p1}, Ljava/lang/StringBuilder;->append(I)'),
   ('    move-result-object p1\n\n    const-string v0, "%"','    move-object p1, v0\n\n    const-string v0, "%"'),
   ('    move-result-object p1\n\n    invoke-virtual {p1}, Ljava/lang/StringBuilder;->toString()','    move-object p1, p1\n\n    invoke-virtual {p1}, Ljava/lang/StringBuilder;->toString()')]
  need(aa.count('Ljava/lang/StringBuilder;->append(')==bb.count('Ljava/lang/StringBuilder;->append(')==3,'exact fluent append scope')
  for old,new in pairs:need(aa.count(old)==1,'exact append receiver use');aa=aa.replace(old,new,1)
  return 'fluent-this',list(p.u.complete_effects(aa,bb))
 if n=='UiDialogs' and name=='splitRead265':
  old='    if-nez v0, :cond_7\n\n    return v0'
  need(aa.count(old)==1 and 'Landroid/view/View;)Z' in aa,'guard returns its known false value')
  aa=aa.replace(old,'    if-nez v0, :cond_7\n\n    const/4 v0, 0x0\n\n    return v0')
  return 'known-boolean',list(p.u.complete_effects(aa,bb))
 return m.verify_method(p,n,k,a,b)
ANNOT='# annotations\n.annotation runtime Lcom/android/tools/r8/annotations/LambdaMethod;\n    holder = "Le/e/a/UiDialogs;"\n    method = "lambda$inputs$0"\n    proto = "(Landroid/widget/AbsListView$OnScrollListener;Landroid/widget/AbsListView;)V"\n.end annotation\n'
def verify(revs,actual,outer,listener,public):
 m,p=engine(revs);rows={}
 for n,root in [('UiDialogs',outer),('UiDialogs$0',listener)]:
  path=actual/(n+'.smali');g=root/(n+'.smali');a,b=path.read_text(),g.read_text()
  am,gm=p.methods(a),p.methods(b);full=n.endswith('$0')
  if full:
   need(a.count(ANNOT)==1 and digest(path)==digest(public/(n+'.smali')),'exact retained natural lambda metadata/public type')
   head=a.replace(ANNOT,'').replace('.class public final synthetic ','.class public final ',1).replace('.field public final synthetic f$', '.field public final f$')
   need(p.classabi(head)==p.classabi(b),'all fields/interfaces/annotations after explicit compatibility metadata only')
   need(am.keys()==gm.keys(),'complete all original listener method inventory')
  else:
   unowned={k for k,v in gm.items() if 'AssertionError' in v}
   need(len(unowned)==15,'exact 15 unowned compile-only methods')
   for k in unowned:need(k in am and am[k].splitlines()[0]==gm[k].splitlines()[0],'exact compile-only collaborator declaration')
  methods={}
  for k,v in sorted(gm.items()):
   if not full and 'AssertionError' in v:continue
   old=am[k];mode,paths=proof(m,p,n,k,old,v);methods[k]={'actual_sha256':sha(old),'generated_sha256':sha(v),'mode':mode,'paths':paths}
  rows[n]={'actual_count':len(am),'complete':full,'actual_sha256':digest(path),'generated_sha256':digest(g),'methods':methods}
 need([len(rows[n]['methods']) for n in ('UiDialogs','UiDialogs$0')]==[104,23],'exact selected proof scope')
 print('PASS UiDialogs outer 104/172 and complete UiDialogs$0 23/23; 105 newly selected, runtime unchanged',flush=True)
 return rows
if __name__=='__main__':
 r=verify(*map(Path,sys.argv[1:6]));print(json.dumps(r,sort_keys=True,indent=2))
