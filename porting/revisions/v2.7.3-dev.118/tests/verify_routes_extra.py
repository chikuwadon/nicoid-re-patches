"""Typed current dialog route proofs. Runtime retains approved compatibility DEX."""
from pathlib import Path
import importlib.util,types,re
def need(x,m):
 if not x:raise ValueError(m)
def load(path,name):
 spec=importlib.util.spec_from_file_location(name,path);m=importlib.util.module_from_spec(spec);spec.loader.exec_module(m);return m
def media_engine(revs):
 path=revs/'v2.7.3-dev.109/tests/verify_media.py';src=path.read_text()
 def once(a,b):
  nonlocal src
  need(src.count(a)==1,'exact media engine anchor '+a);src=src.replace(a,b,1)
 once(r'(\[L[^;]+;)',r'(\[L[^;]+;|\[I)')
 once("check=event(('array-write','aput-object',v,i,item))","check=event(('array-write','aput' if typ=='[I' else 'aput-object',v,i,item))")
 # Compare every explicit catch type. For catchall, include each possible
 # typed outer catch and an uncaught Throwable; bounded nested schedules are
 # required complete by the predecessor engine, never truncated.
 once("for kind in ('Ljava/lang/Exception;','Ljava/lang/Throwable;') if '*' in handlers else ('Ljava/lang/Exception;',):","for kind in sorted(set(t for t,*_ in ac if t!='*')|({'Ljava/lang/Throwable;'} if '*' in handlers else set())) if '*' in handlers else tuple(dict.fromkeys(handlers)):")
 m=types.ModuleType('route_nested_media');exec(compile(src,str(path),'exec'),m.__dict__);return m
def local_array09(p,a,b):
 # The legacy API15 lowering retains an actual Object[9] allocation.
 # Both versions then initialize that private array before any escape.
 # Stores at distinct proven fixed indices are nonthrowing and independent;
 # only their internal order is normalized, not any allocation or call.
 def normalize(events):
  alloc=[i for i,(e,h) in enumerate(events) if e==('new-array',9,'[Ljava/lang/Object;')]
  need(len(alloc)==1,'exact one fresh Object[9]')
  idx=alloc[0];ref=('event',idx,'[Ljava/lang/Object;')
  stores={};out=[];mapping={}
  def remap(x):
   if not isinstance(x,tuple):return x
   if len(x)==3 and x[0]=='event':
    need(x[1] in mapping and mapping[x[1]] is not None,'no read of omitted local store result')
    return ('event',mapping[x[1]],x[2])
   return tuple(remap(t) for t in x)
  def mentions(x):
   return x==ref or isinstance(x,tuple) and any(mentions(t) for t in x)
  escape=False
  for i,(e,h) in enumerate(events):
   if e[0]=='array-write' and e[2]==ref:
    need(not h and not escape and e[1]=='aput-object' and isinstance(e[3],int) and 0<=e[3]<9 and e[3] not in stores,'private fixed initialization')
    stores[e[3]]=remap(e[4]);mapping[i]=None;continue
   if mentions(e):
    need(not escape and e[0]=='call' and e[2]=='Landroid/view/View;->setTag(ILjava/lang/Object;)V' and e[3][2]==ref and e[3][1]==0x7e024830 and set(stores)==set(range(9)),'only fully initialized setTag escape')
    out.append((('local-array-init',tuple(stores[i] for i in range(9))),()))
    escape=True
   mapping[i]=len(out);out.append((remap(e),h))
  need(escape and set(stores)==set(range(9)),'complete nonescaping initialization')
  return out
 aa,bb=p.u.exhaustive(a),p.u.exhaustive(b)
 need(not p.v.parse(a)[-1] and not p.v.parse(b)[-1],'no hidden catch around local nonthrowing stores')
 need({k:normalize(v) for k,v in aa.items()}=={k:normalize(v) for k,v in bb.items()},'exact ordered observable effects and fresh local array mapping')
 return [len(aa),0]
def proof(revs,k,a,b):
 n=k.split('(')[0]
 need(a.splitlines()[0]==b.splitlines()[0],'exact method ABI')
 if n in ('glassFindOverflow24','glassRadius17','glassNav27','glassPane24','glassDrawerDraw31','glassLiveNav41'):
  m=media_engine(revs)
  if n=='glassLiveNav41':
   # Exact two independent iteration states; range literal is already
   # contiguous typed reference values, the bytecode's shorthand only.
   def ranges(x):
    old='filled-new-array/range {v1 .. v8}, [Ljava/lang/Object;'
    need(x.count(old)==1,'exact eight reference final tag initializer')
    return x.replace(old,'filled-new-array {v1, v2, v3, v4, v5, v6, v7, v8}, [Ljava/lang/Object;')
   a,b=ranges(a),ranges(b)
   first=['p0','p1','v0','v1','v2','v3','v4','v5','v6','v8','v11','v12','v14','v15',('v7',1),('v10',2),('v9',0x7e02485f)]
   last=['p0','p1','v0','v1','v2','v3','v4','v5','v6','v7','v8','v10','v11','v13','v14','v18','v19','v22','v23','v24',('v15',-1),('v17',0),('v16',2)]
   newlast=[('v9' if x=='v7' else x) for x in last]
   ca={':goto_72':('validate',first),':goto_fa':('move',last)}
   cb={':goto_70':('validate',first),':goto_f7':('move',newlast)}
   rows=[m.compare(a,b,max_branches=36,cuts_a=ca,cuts_g=cb,start=st,nested=True) for st in (None,'validate','move')]
   return 'two-layout-loop-induction',[sum(x[0] for x in rows),sum(x[1] for x in rows)]
  if n=='glassPane24':
   ca={':goto_105':('parent',['v1','v0','v2','v3','v12',('v15',0,'fixed')])}
   cb={':goto_116':('parent',['v1','v0','v2','v4','v12'])}
   rows=[m.compare(a,b,max_branches=34,cuts_a=ca,cuts_g=cb,start=st,nested=True) for st in (None,'parent')]
   return 'nested-popup-loop',[sum(x[0] for x in rows),sum(x[1] for x in rows)]
  if n=='glassDrawerDraw31':
   ca={':cond_123':('paint',['p0','p3','v0','v10','v12','v1','v4','v5','v6','v7','v8',('v2',0),('v3',0),('v13',1),('v11',0x7e02484d)])}
   cb={':cond_11c':('paint',['p0','p3','v0','v1','v7','v2','v5','v10','v11','v12','v13',('v3',0),('v4',0),('v8',1),('v6',0x7e02484d),('v9',0x3f800000,'fixed')])}
   rows=[m.compare(a,b,max_branches=40,cuts_a=ca,cuts_g=cb,start=st,nested=True) for st in (None,'paint')]
   return 'drawer-route-cut',[sum(x[0] for x in rows),sum(x[1] for x in rows)]
  if n=='glassFindOverflow24':
   ca={':goto_38':('iteration',['p0','v0','v2',('v4',0)])}
   cb={':goto_37':('iteration',['p0','v0','v1',('v3',0)])}
   rows=[m.compare(a,b,max_branches=30,cuts_a=ca,cuts_g=cb,start=st,nested=True) for st in (None,'iteration')]
   return 'nested-catch-loop',[sum(x[0] for x in rows),sum(x[1] for x in rows)]
  return 'nested-catch-effects',list(m.compare(a,b,max_branches=34,nested=True))
 base=load(revs/'v2.7.3-dev.117/tests/own_dialogs_proof.py','route_own_prior')
 old,m,p=base.engine(revs)
 route=load(revs/'v2.7.3-dev.117/tests/verify_routes.py','route_prior_array')
 if n=='glassBind22':
  return 'fresh-array-local-order',local_array09(p,a,b)
 if n=='glassSettings20':return 'finite-single-catch',list(p.u.complete_effects(a,b))
 if n=='glassInfoButton35':
  a,b=[route.expanded_arrays(p,x,[('[Ljava/lang/Object;',5)]) for x in (a,b)]
 if n=='glassInfoRaise37':
  a,b=[route.expanded_arrays(p,x,[('[I',2),('[Ljava/lang/Object;',3)]) for x in (a,b)]
 return 'full-finite-effects',list(p.v.compare(a,b,max_branches=45))
