"""Current dialog proof-only successor; exact predecessor engine and narrowly scoped normalizations."""
from pathlib import Path
import re,sys
def need(ok,msg):
 if not ok:raise ValueError(msg)
def bitwise(t):
 if isinstance(t,tuple):
  u=tuple(bitwise(x) for x in t)
  if len(u)==3 and u[0] in ('and-int','or-int'):return(u[0],*sorted(u[1:],key=repr))
  return u
 if isinstance(t,list):return [bitwise(x) for x in t]
 if isinstance(t,dict):return {k:bitwise(v) for k,v in t.items()}
 return t
def terminal_catches(p,a,b,limit=40,canonical=lambda t:t):
 # The only exception continuations are terminal void returns; validate every
 # catch target's exact executable path. All protected effect events include
 # ordered catch types, so compare their complete prefix tree once rather than
 # re-execute millions of duplicate terminal suffixes.
 def terminal(s):
  _,_,_,_,code,labels,handlers=p.v.parse(s)
  need([x[0] for x in handlers]==['Ljava/lang/RuntimeException;','Ljava/lang/LinkageError;'],'only two reviewed catches')
  for _,start,end,target in handlers:
   pc=target;seen=set();moves=0
   while True:
    need(0<=pc<len(code) and pc not in seen,'finite terminal handler');seen.add(pc)
    l=code[pc]
    if l.startswith(':'):pc+=1;continue
    if l.startswith('move-exception '):moves+=1;pc+=1;continue
    if l.startswith('goto '):pc=labels[l.split()[-1]];continue
    need(l=='return-void' and moves==1,'catch consumes its exception and returns void without effect');break
 terminal(a);terminal(b)
 ar=p.u.exhaustive(a,max_branches=limit);br=p.u.exhaustive(b,max_branches=limit)
 need(canonical(ar)==canonical(br),'complete ordered normal paths with protected handler sets')
 # Distinct exception schedules count all prefix/operation/handler combinations
 # once, matching the earlier full caught-continuation explorer's prefix rule.
 work=set()
 for path,evs in ar.items():
  prefix=0
  for i,(ev,hs) in enumerate(evs):
   for h in hs:work.add((i,path[:prefix],h))
   if ev[0]=='branch':prefix+=1
 return [len(ar),len(work)]
def multi_catches(p,a,b,limit=30):
 aa=p.u.exhaustive(a,max_branches=limit);bb=p.u.exhaustive(b,max_branches=limit)
 need(aa==bb,'complete normal paths and handler sets')
 types=['Ljava/lang/RuntimeException;','Ljava/lang/LinkageError;']
 for s in (a,b):
  h=[x[0] for x in p.v.parse(s)[-1]]
  need(h==types*3,'exact three paired catch ranges in popup creation')
 caught=0
 for typ in types:
  sub=lambda s:'\n'.join(l for l in s.splitlines() if not l.strip().startswith('.catch ') or l.strip().startswith('.catch '+typ+' '))
  x,y=sub(a),sub(b);ar=p.u.exhaustive(x,max_branches=limit);br=p.u.exhaustive(y,max_branches=limit)
  need(ar==br and len(ar)==len(aa),'same narrowed protected scope')
  seen=set()
  for path,events in ar.items():
   for i,(ev,hs) in enumerate(events):
    if not hs:continue
    need(hs==(typ,),'actual typed catch selection')
    prefix=path[:sum(z[0][0]=='branch' for z in events[:i])]
    if (i,prefix) in seen:continue
    seen.add((i,prefix))
    u=p.u.exhaustive(x,prefix,i,max_branches=limit);v=p.u.exhaustive(y,prefix,i,max_branches=limit)
    need(u==v,'exact caught cleanup and reset continuation');caught+=len(u)
 return [len(aa),caught]
def proof(revs,k,a,b,mode):
 path=revs/'v2.7.3-dev.117/tests'
 if str(path) not in sys.path:sys.path.insert(0,str(path))
 from own_dialogs_proof import engine,proof as before
 from sort_proof import engine as sort_engine
 old,m,p=engine(revs)
 n=k.split('(')[0];need(a.splitlines()[0]==b.splitlines()[0],'exact current method ABI')
 if n=='inputs':
  from inline_ui_proof import finite
  fixed={'v1':-0x111112,'v2':-0xdfdedc}
  ca={':goto_80':('name',['p0','p1','p2','v0'],fixed),':cond_e3':('controls',['p0','p1','p2'],{**fixed,'v4':0}),':cond_127':('group',['p0','p1','p2'],{'v4':0}),':goto_12f':('children',['v1','p1','p2','v2'],{})}
  cb={':goto_7c':ca[':goto_80'],':cond_df':ca[':cond_e3'],':cond_120':ca[':cond_127'],':goto_126':('children',['p0','p1','p2','v4'],{})}
  return 'four-cut-current-input-traversal',list(finite(p,a,b,ca,cb))
 if n=='glassSortReset253':
  return 'pair-loop',list(p.u.cuts(a,b,':goto_2f',':goto_30',['p0','v0'],['p0','v0'],{},{}))
 if n=='glassAmbient37':
  # SDK compiler keeps the already checked array length, immutable and same
  # non-null array. Between initial read and second index, neither p1 nor v1
  # is assigned; require that exact local-live segment and exact extra read.
  x='array-length v1, p1';e='    sub-int/2addr v1, v5'
  need(b.count(x)==b.count(e)==1 and a.count('array-length')==2,'reviewed repeated immutable array length')
  segment=b.split(x,1)[1].split(e,1)[0]
  need(not re.search(r'(?m)^    (?!if-|invoke-|aput|iput|sput|return|goto|throw)[a-z][^\s]+ (?:v1|p1)(?:,|$)',segment),'no write to retained length or array register')
  b=b.replace(e,'    array-length v1, p1\n\n'+e,1)
  ar,br=p.u.exhaustive(a),p.u.exhaustive(b);need(bitwise(ar)==bitwise(br),'all ordered ambient effects, exact integer bitwise operations')
  return 'immutable-length-and-bits',[len(ar),0]
 if n in ('glassUndoHud263','paintGlass264'):
  if n=='glassUndoHud263':
   # Proof-only debug min15 preserves stock SDK read and guard; product min26
   # makes the exact guard false branch infeasible. Keep the read itself.
   pat=r'(?ms)    const/16 v3, 0x1a\n\s*if-ge v2, v3, :cond_f\n\s*return-void\n'
   need(mode=='debug15' and len(re.findall(pat,b))==1 and b.count('sget v2, Landroid/os/Build$VERSION;->SDK_INT:I')==1,'exact API26 guard preserving SDK read')
   b=re.sub(pat,'',b,count=1)
  return 'terminal-typed-catches',terminal_catches(p,a,b,40,bitwise)
 if n=='glassSortPopup37':
  _,(_,q)=sort_engine(revs)
  return 'three-paired-catch-ranges',multi_catches(q,a,b)
 need(n in ('actionButton','cropGlass264'),'reviewed own method set')
 return before(revs,old,m,p,k,a,b)
