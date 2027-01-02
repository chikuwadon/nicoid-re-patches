"""Small current UiDialogs methods, exact predecessor proof plus narrow loop and catch rules."""
from pathlib import Path
import importlib.util,re,types,inspect
def need(ok,msg):
 if not ok:raise ValueError(msg)
def module(p,n):
 s=importlib.util.spec_from_file_location(n,p);m=importlib.util.module_from_spec(s);s.loader.exec_module(m);return m
def engine(R):
 prev=module(R/'v2.7.3-dev.116/tests/verify_dialogs_next.py','previous_dialog_proof')
 fn=inspect.getsource(prev.engine)
 old="('[Landroid/view/View;',3),('[I',1),"
 new="('[Landroid/view/View;',3),('[I',1),('[I',2),('[I',3),('[I',4),"
 need(fn.count(old)==1,'exact prior allowed primitive array list')
 fn=fn.replace(old,new,1)
 env={'importlib':importlib,'types':types,'need':need};exec(fn,env)
 m,p=env['engine'](R)
 return prev,m,p
def two_catch(p,a,b):
 types=['Ljava/lang/Exception;','Ljava/lang/LinkageError;']
 need([q[0] for q in p.v.parse(a)[-1]]==types==[q[0] for q in p.v.parse(b)[-1]],'exact Exception/LinkageError catch order')
 ar=p.u.exhaustive(a);br=p.u.exhaustive(b);need(ar==br,'normal handlers and ordered effects')
 count=0
 for typ in types:
  sub=lambda s:'\n'.join(l for l in s.splitlines() if not l.strip().startswith('.catch ') or l.strip().startswith('.catch '+typ+' '))
  n,e=p.u.complete_effects(sub(a),sub(b));need(n==len(ar),'all normal paths');count+=e
 return [len(ar),count]
def proof(R,prev,m,p,k,a,b):
 n=k.split('(')[0]
 if n=='access$000':
  need(a.splitlines()[0].replace('synthetic ','')==b.splitlines()[0],'exact retained synthetic access compatibility')
  b=b.replace(b.splitlines()[0],a.splitlines()[0],1)
 if n not in ('plainCoords263','glassSearchRows36','glassClear17','glassTrack257','tokenDialog260','glassSearchBind36','pickGlassSlider260','pickGlassSegments281','splitFrost265','glassControlClick20','splitColors265','glassUnderlines34','glassLiveRestore43','style'):
  return prev.proof(m,p,'UiDialogs',k,a,b)
 need(a.splitlines()[0]==b.splitlines()[0],'actual method ABI')
 aa,bb=p.u.cc.as_static(a,'Le/e/a/UiDialogs;'),p.u.cc.as_static(b,'Le/e/a/UiDialogs;')
 if n in ('glassClear17','glassControlClick20','splitFrost265'):
  aa,bb=[re.sub(r'(?m)^    \.line \d+\n','',t) for t in (aa,bb)]
 cuts={
  'plainCoords263':(':goto_2',':goto_2',['p0','p1','v1'],['p0','p1','v1'],{'v0':0},{'v0':0}),
  'glassSearchRows36':(':goto_66',':goto_65',['p0','p1','p2','v0'],['p0','p1','p2','v0'],{},{}),
  'glassClear17':(':goto_76',':goto_73',['p0','p1','v2'],['p0','p1','v2'],{},{}),
  'glassTrack257':(':goto_38',':goto_39',['p0','v0','v1','v2','v3'],['p0','v0','v1','v2','v5'],{}, {'v3':1,'v4':0}),
  'tokenDialog260':(':goto_f',':goto_d',['p0','p1','v1'],['p0','p1','v1'],{'v0':0},{'v0':0}),
  'glassSearchBind36':(':goto_32',':goto_30',['p0','p1','v0'],['p0','p1','v0'],{}, {})}
 if n=='glassClear17':
  # The two tests inspect the exact same v1 (instanceof ListView).
  # Between them there is only a receiver cast and the void setter.
  old='    invoke-virtual {v3, v2}, Landroid/widget/ListView;->setCacheColorHint(I)V\n\n    :cond_19\n    if-nez v1, :cond_54'
  need(aa.count(old)==1 and aa.count('if-eqz v1, :cond_19')==1,'same immutable local instanceof branch')
  aa=aa.replace(old,'    invoke-virtual {v3, v2}, Landroid/widget/ListView;->setCacheColorHint(I)V\n\n    goto :cond_54\n\n    :cond_19')
 if n=='tokenDialog260':
  cuts[n]=(':goto_f',':goto_f',['p0','p1','v1'],['p0','p1','v1'],{'v0':0},{'v0':0})
  need(aa.count('->glassStack257:Ljava/util/ArrayList;')==bb.count('->glassStack257:Ljava/util/ArrayList;')==3,'exact mutable static rereads')
 if n=='glassUnderlines34':
  cuts[n]=(':goto_4b',':goto_47',['p0','p1','v0','v2','v4'],['p0','p1','v0','v2','v4'],{'v1':0,'v3':0x7e024856,'v6':1},{'v1':0,'v3':0x7e024856,'v6':1})
 if n=='glassLiveRestore43':
  # Both paths already used the length to test the bound at the same head.
  # Array length is immutable. No intervening call or mutation.
  aa=re.sub(r'(?m)^    \.line \d+\n','',aa)
  old='    array-length v12, v6\n\n    if-lt v2, v12, :cond_81\n\n    array-length p0, v6'
  need(aa.count(old)==1,'exact immutable array length repeated after branch')
  aa=aa.replace(old,old.replace('array-length p0, v6','move p0, v12'))
  live=['p0','v1','v2','v4','v6','v8','v9','v10','v11']
  fixed={'v0':0,'v3':1,'v5':2,'v7':3}
  cuts[n]=(':goto_41',':goto_3f',live,live,fixed,fixed)
 if n=='style':
  ca={':goto_53':('first',['p0','v0','v1','v6','v8'],{'v3':-1,'v4':-2,'v5':-3,'v7':0}),':goto_96':('second',['p0','v4','v5'],{'v3':-1,'v7':0,'v9':3})}
  cb={':goto_51':('first',['p0','v0','v1','v5','v7'],{'v2':-1,'v3':-2,'v4':-3,'v6':0}),':goto_82':('second',['p0','v9','v0'],{'v2':-1,'v6':0,'v8':3})}
  results=[p.v.compare(aa,bb,cuts_a=ca,cuts_g=cb,start=st,max_branches=20) for st in (None,'first','second')]
  return 'two-button-loop-induction',[sum(t[0] for t in results),sum(t[1] for t in results)]
 if n in cuts:return 'current-loop',list(p.u.cuts(aa,bb,*cuts[n]))
 if n.startswith('pickGlass'):return 'optional-two-catch',two_catch(p,aa,bb)
 if n=='glassControlClick20':
  # Only the final comparison falls through zero nops to the same return.
  old='    if-ne v0, v3, :cond_8c\n\n    nop\n\n    nop\n\n    :cond_8c'
  need(aa.count(old)==1,'exact terminal pure no-op conditional')
  aa=aa.replace(old,'    :cond_8c')
 if n in ('splitColors265','splitFrost265'):
  def canonical(x):
   if isinstance(x,tuple):
    y=tuple(canonical(z) for z in x)
    if len(y)==3 and y[0] in ('and-int','or-int'):return (y[0],*sorted(y[1:],key=repr))
    return y
   if isinstance(x,list):return [canonical(t) for t in x]
   if isinstance(x,dict):return {k:canonical(t) for k,t in x.items()}
   return x
  if n=='splitFrost265':
   need(aa.count('or-int/lit8 v9, v8, 0x0')==1,'sole OR-zero identity')
   aa=aa.replace('or-int/lit8 v9, v8, 0x0','move v9, v8')
   old='    aput v2, v10, v0\n\n    const/4 v0, 0x3\n\n    aput p6, v10, v0'
   need(bb.count(old)==1 and bb.count('new-array v10, v1, [I')==1 and bb.count('aput v0, v10, v1')==1,'exact fresh primitive array, zero at index2 eliminated')
   # Exact preceding const 0x4 alloc and const 0 index maintain v1=0;
   # no reference escapes before completion, in-bounds primitive zero store.
   need('const/4 v1, 0x4\n\n    new-array v10, v1, [I\n\n    const/4 v1, 0x0' in bb,'known size 4 and zero register')
   bb=bb.replace(old,old.replace('    const/4 v0, 0x3','    const/4 v0, 0x2\n\n    aput v1, v10, v0\n\n    const/4 v0, 0x3'))
  ar,br=p.u.exhaustive(aa),p.u.exhaustive(bb)
  need({k:canonical(v) for k,v in ar.items()}=={k:canonical(v) for k,v in br.items()} and not p.v.parse(aa)[-1] and not p.v.parse(bb)[-1],'exact ordered integer effects')
  return 'integer-array', [len(ar),0]
 return 'effects',list(p.u.complete_effects(aa,bb))
