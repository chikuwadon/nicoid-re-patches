"""Partial source proof: current outer raw definitions retained; compare real D8 generated methods.
Loop proof is by related live state at entry and a universal single iteration/back-edge or exit,
not a bounded unroll. Every non-constant read must be initialized; closed state checked at every edge.
"""
from pathlib import Path
import re,json,sys,hashlib
M=re.compile(r'(?ms)^\.method [^\n]+\n.*?^\.end method$')
ALIAS={
'sortCompare':'lambda$applySort$2$e-e-a-CatalogReorder98',
'clickMode':'lambda$new$1$e-e-a-CatalogReorder98',
'selectChecked':'lambda$toggleSelection$6$e-e-a-CatalogReorder98',
'selectAllCallback':'lambda$toggleSelection$8$e-e-a-CatalogReorder98',
'clearSelectionCallback':'lambda$toggleSelection$9$e-e-a-CatalogReorder98',
'renderCallback':'lambda$toggleSelection$11$e-e-a-CatalogReorder98',
'catalogMoveCallback':'lambda$toggleSelection$10$e-e-a-CatalogReorder98',
'savedCallback':'lambda$save$14$e-e-a-CatalogReorder98',
}
P='PlaylistCatalogD2';C='CatalogReorder98'
# Shared symbolic roles for live state. Constant extra registers are checked at every cut.
LOOPS={
(P,'<init>'): (':goto_2fa',':goto_25d',{'owner':('v0','v0'),'host':('v1','v1'),'table':('v2','v2'),'iter':('v3','v3')},{'v11':0,'v13':1},{'v13':0,'v11':1}),
(P,'apply'): (':goto_69',':goto_64',{'owner':('p0','p0'),'reset':('p1','p1'),'plain':('v0','v0'),'query':('v1','v1'),'iter':('v4','v2'),'folders':('v5','v5'),'lists':('v6','v6')},{'v2':8,'v3':0},{'v3':8,'v4':0}),
(P,'sections'): (':goto_12',':goto_11',{'owner':('p0','p0'),'iter':('p1','p1'),'firstList':('p2','p2'),'firstFolder':('p3','p3')},{'v0':0},{'v0':0}),
(P,'rules'): (':goto_c',':goto_c',{'owner':('p0','p0'),'rows':('v0','v0'),'index':('v1','v1'),'following':('v4','v4')},{'v2':1},{'v2':1,'v3':0}),
(P,'tools'): (':goto_e',':goto_e',{'owner':('p0','p0'),'host':('p1','p1'),'adapter':('v0','v0'),'count':('v1','v1'),'array':('v2','v2'),'sort':('v3','v3'),'index':('v5','v5')},{'v4':0},{'v4':0}),
(C,'layout'): (':goto_b',':goto_b',{'owner':('p0','p0'),'iter':('v0','v0')},{},{}),
(C,'catalogMoveCallback'): (':goto_b',':goto_b',{'owner':('p0','p0'),'items':('v0','v0'),'iter':('v1','v1')},{},{}),
}
SELECT={
P:set('''<clinit> <init> row breakdown catalogSelection detach fold index install match mode normal normalize outside remember saved startBar tailPadding tr wraps apply hideIme place rules section sections tools updateSelection'''.split()),
C:set('''canMoveInto commitCatalog find finish folderMiddle item lambda$addSelectionButton$12 lambda$back$0 lambda$save$13 lambda$toggleSelection$7 onRender reorder row tr validateOrder changed clearHover currentGroup exit ids selectAll stage sortCompare clickMode selectChecked selectAllCallback clearSelectionCallback renderCallback catalogMoveCallback savedCallback layout selectionCount'''.split())
}
def need(ok,msg):
 if not ok:raise ValueError(msg)
def nd(s):return [l.strip().split('    #',1)[0] for l in s.splitlines() if l.strip() and not l.strip().startswith(('.line ','#'))]
def methods(s):
 out={}
 for b in M.findall(s):
  name=b.splitlines()[0].split()[-1].split('(')[0]
  need(name not in out,'duplicate method');out[name]=b
 return out
def partition(b):
 s=nd(b);meta=[];ls=[];labels={};dep=0
 need(s[1].startswith('.registers '),'registers')
 count=int(s[1].split()[1]); sig=s[0]
 args=sig.split('(',1)[1].split(')',1)[0]; ts=re.findall(r'\[*(?:L[^;]+;|[ZBCSIF])',args)
 need(''.join(ts)==args,'unsupported wide or unknown params')
 base=count-len(ts)-(' static ' not in sig)
 def norm(r):
  need(re.fullmatch('[vp][0-9]+',r),'bad register '+r)
  v=int(r[1:])+(base if r[0]=='p' else 0);need(0<=v<count,'out-of-range register');return v
 for l in s[2:-1]:
  if l.startswith('.annotation '):dep+=1
  if dep:
   meta.append(l)
   if l=='.end annotation':dep-=1
  elif l.startswith(':'):need(l not in labels,'label duplicate');labels[l]=len(ls)
  else:need(not l.startswith('.'),'unsupported metadata '+l);ls.append(l)
 need(dep==0,'annotation')
 initial={}
 if ' static ' not in sig:initial[norm('p0')]=('this',)
 for i,t in enumerate(ts,int(' static ' not in sig)):initial[norm('p'+str(i))]=('arg',i,t)
 return meta,ls,labels,norm,initial
def proof(b,loop=None,side=0):
 is_apply=b.startswith('.method apply(Z)V')
 is_ctor=b.startswith('.method constructor <init>(Le/e/a/CatalogReorder98;)V')
 is_row=b.startswith('.method row(Landroid/view/View;Le/e/a/CatalogReorder98$Item;Ljava/util/HashMap;)V')
 own_final_types={'host':'Le/e/a/CatalogReorder98;','c':'Landroid/content/Context;','scope':'Ljava/lang/String;','searchBox':'Landroid/widget/LinearLayout;','query':'Landroid/widget/EditText;','total':'Landroid/widget/TextView;','select':'Landroid/widget/ImageButton;','tail':'Le/e/a/PlaylistCatalogD2$Tail;','folderSection':'Landroid/widget/TextView;','listSection':'Landroid/widget/TextView;','empty':'Landroid/widget/TextView;','catalogCount':'Landroid/widget/TextView;'}
 init_fields={f'Le/e/a/PlaylistCatalogD2;->{k}:{v}' for k,v in own_final_types.items() if k not in ('empty','catalogCount')}
 meta,ins,labels,norm,initial=partition(b)
 loop_pc=None;states={};fixed={}
 if loop:
  loop_pc=labels[loop[side]];states={k:norm(v[side]) for k,v in loop[2].items()};fixed={norm(k):v for k,v in loop[3+side].items()}
  need(set(states.values()).isdisjoint(fixed),'state collisions')
 all_cov=set()
 def run(mode):
  paths=set();cov=set();stack=[]
  if mode=='step':stack.append((loop_pc,{**{v:(('this',) if k=='owner' else ('loop',k)) for k,v in states.items()},**fixed},(),None,(),True,{f:('init-field',f) for f in init_fields} if is_ctor else {}))
  else: stack.append((0,initial,(),None,(),False,{}))
  while stack:
   pc,e,events,pending,seen,entered,env_fields=stack.pop()
   if loop and pc==loop_pc and (mode=='prefix' or not entered):
    need(all(v in e for v in states.values()),'undefined cut live state')
    if 'owner' in states:need(e[states['owner']]==('this',),'loop owner invariant')
    need(all(e.get(v)==c for v,c in fixed.items()),'loop constant drift')
    if is_ctor:
     need(set(env_fields)==init_fields,'constructor loop final initialization scope')
     if mode=='step':need(all(env_fields[f]==('init-field',f) for f in init_fields),'constructor loop rewrites final')
    paths.add(events+(('loop-state',tuple((k,e[v]) for k,v in states.items()), tuple(sorted(env_fields.items()))),));continue
   need(0<=pc<len(ins) and pc not in seen,'unexpected loop/fallthrough');cov.add(pc);seen=seen+(pc,)
   if entered:entered=False
   e=dict(e);events=list(events);env_fields=dict(env_fields)
   l=ins[pc];op,_,arg=l.partition(' ');nxt=pc+1;p=arg.split(', ')
   def get(r):
    n=norm(r);need(n in e,'uninitialized '+r+' '+l);return e[n]
   def put(r,v):e[norm(r)]=v
   def ev(*a):events.append(tuple(a))
   if op.startswith('move-result'):
    need(pending is not None,'pending result missing');value,desc=pending
    need(op==('move-result-object' if desc.startswith(('L','[')) else 'move-result'),'result category')
    put(arg,value);pending=None
   else:
    pending=None
    if op.startswith('invoke-'):
     m=re.fullmatch(r'\{([^{}]*)\}, (L[^ ]+;->[^ ]+)',arg);need(m,'invocation syntax')
     regs,target=m.groups()
     if '/range' in op:
      a,b=map(norm,regs.split(' .. '));need(a<=b,'range');aa=tuple(get('v'+str(i)) for i in range(a,b+1))
     else:aa=tuple(get(r) for r in regs.split(', ') if r)
     ev('call',op.removesuffix('/range'),target,aa)
     desc=target.rsplit(')',1)[1]
     if desc!='V':
      fluent=(target.startswith('Ljava/lang/StringBuilder;->append(') and desc=='Ljava/lang/StringBuilder;')
      pending=(aa[0] if fluent else ('result',len(events)-1,desc),desc)
    elif op.startswith('iget'):
     dst,obj,field=p
     # For the apply method, ECJ/D8 can hoist reads of non-volatile final
     # fields on this across an inert branch. Exact field declarations
     # are verified separately, and no boundary invocation is treated pure.
     approved_finals={'host','query','searchBox','select','total','c','empty','tail'}
     own=get(obj)==('this',) and field.startswith('Le/e/a/PlaylistCatalogD2;->') and field.split('->')[1].split(':')[0] in own_final_types
     if is_ctor and op=='iget-object' and own:
      need(field in env_fields,'read uninitialized constructor own final '+field);put(dst,env_fields[field])
     elif (is_apply or is_row) and op=='iget-object' and own and field.split('->')[1].split(':')[0] in approved_finals:
      put(dst,('own-final',field))
     else:ev('read',op,get(obj),field);put(dst,('read',len(events)-1,field))
    elif op.startswith('iput'):
     src,obj,field=p;ev('write',op,get(obj),field,get(src))
     if is_ctor and get(obj)==('this',) and field.startswith('Le/e/a/PlaylistCatalogD2;->'):
      name=field.split('->')[1].split(':')[0];need(name in own_final_types and field not in env_fields,'constructor duplicate/unreviewed field write '+field)
      env_fields[field]=get(src)
    elif op.startswith('sget'):
     dst,field=p;ev('static-read',op,field);put(dst,('static-read',len(events)-1,field))
    elif op.startswith('sput'):
     src,field=p;ev('static-write',op,field,get(src))
    elif op=='new-instance':
     dst,desc=p;ev('new',desc);put(dst,('new',len(events)-1,desc))
    elif op=='new-array':
     dst,z,desc=p;ev('new-array',desc,get(z));put(dst,('array',len(events)-1,desc))
    elif op.startswith('aget'):
     dst,arr,index=p;ev('array-read',op,get(arr),get(index));put(dst,('array-read',len(events)-1))
    elif op.startswith('aput'):
     src,arr,index=p;ev('array-write',op,get(arr),get(index),get(src))
    elif op=='check-cast':
     r,desc=p;ev('cast',get(r),desc)
    elif op=='instance-of':
     dst,r,desc=p;ev('instance-of',get(r),desc);put(dst,('instance-of',get(r),desc))
    elif op=='const-class':
     dst,desc=p;put(dst,('class',desc))
    elif op.startswith('const-string'):
     dst,v=arg.split(', ',1);put(dst,json.loads(v))
    elif op.startswith('const'):
     dst,v=p;put(dst,int(v,0))
    elif op.startswith('move'):
     dst,src=p;put(dst,get(src))
    elif op=='nop':pass
    elif re.fullmatch(r'(?:add|sub|xor|mul|div)-int(?:/2addr|/lit8|/lit16)?',op):
     base=op.split('/')[0]
     if op.endswith('/2addr'):dst,r=p;a,b=get(dst),get(r)
     elif '/lit' in op:dst,r,v=p;a,b=get(r),int(v,0)
     else:dst,r,s=p;a,b=get(r),get(s)
     if base=='div-int':ev('division',a,b)
     if base in ('add-int','xor-int'):a,b=sorted([a,b],key=repr)
     put(dst,(base,a,b))
    elif op.startswith('if-'):
     if op in ('if-eqz','if-nez'):condition=('zero',get(p[0]));yes=op=='if-eqz'
     elif op in ('if-eq','if-ne'):condition=('equal',*sorted([get(p[0]),get(p[1])],key=repr));yes=op=='if-eq'
     elif op in ('if-lez','if-gtz','if-ltz','if-gez'):
      key=op[3:-1];kind='le' if key in ('le','gt') else 'lt';condition=(kind,get(p[0]),0);yes=key==kind
     elif op in ('if-le','if-gt','if-lt','if-ge'):
      key=op[3:];kind='le' if key in ('le','gt') else 'lt';condition=(kind,get(p[0]),get(p[1]));yes=key==kind
     else:raise ValueError('branch '+op)
     # A predicate of immediate constants is known, not an extra observable branch.
     known=None
     if condition[0]=='zero' and isinstance(condition[1],int):known=condition[1]==0
     elif condition[0] in ('equal','le','lt') and all(isinstance(v,int) for v in condition[1:]):
      a,b=condition[1:];known=a==b if condition[0]=='equal' else a<=b if condition[0]=='le' else a<b
     if known is not None:
      stack.append((labels[p[-1]] if known==yes else nxt,dict(e),tuple(events),None,seen,False,dict(env_fields)))
     else:
      for truth in (False,True):stack.append((labels[p[-1]] if truth==yes else nxt,dict(e),tuple(events)+(('branch',condition,truth),),None,seen,False,dict(env_fields)))
     continue
    elif op.startswith('goto'):nxt=labels[arg]
    elif op.startswith('return'):
     if is_ctor:need(len(env_fields)==12,'constructor final writes incomplete')
     paths.add(tuple(events)+((op,get(arg) if arg else None),));continue
    else:raise ValueError('unsupported '+l)
   stack.append((nxt,e,tuple(events),pending,seen,False,env_fields))
   need(len(paths)+len(stack)<10000,'path explosion')
  all_cov.update(cov);need(paths,'no path')
  return paths
 if loop:
  prefix=run('prefix');step=run('step');out=(prefix,step)
 else:out=(run('normal'),)
 need(all_cov==set(range(len(ins))),'unexamined instruction: '+str(set(range(len(ins)))-all_cov))
 return meta,out
def normalize_old(old,new,owner,name):
 # Match actual lowered alias and original synthetic flag, while retaining final raw.
 oldsig=old.splitlines()[0];newsig=new.splitlines()[0]
 if name in ALIAS or name.startswith('lambda$'):
  need(' synthetic ' in oldsig and ' synthetic ' not in newsig,'synthetic scope')
  olds=oldsig.replace(' synthetic ',' ',1)
  if name in ALIAS:olds=olds.replace(ALIAS[name]+'(',name+'(',1)
  need(olds==newsig,'callback ABI drift')
  old=old.replace(oldsig,newsig,1)
 else:need(oldsig==newsig,'method signature mismatch')
 if owner==C and name=='selectionCount':
  # StringBuilder.append returns its receiver, already in v1; old move-result
  # twice is an exact same-receiver assignment, no call removed.
  for proto in ['Ljava/lang/String;','I']:
   a='Ljava/lang/StringBuilder;->append('+proto+')Ljava/lang/StringBuilder;\n\n    move-result-object v1'
   need(old.count(a)==1,'StringBuilder result anchor');old=old.replace(a,a.split('\n\n')[0],1)
 return old,new
def verify(generated,accepted):
 d=Path(generated);a=Path(accepted);out={}
 for n in (P,C):
  x=(d/(n+'.smali')).read_text();y=(a/(n+'.smali')).read_text()
  need(nd(M.sub('',x))==nd(M.sub('',y)),'class/field ABI '+n)
  if n==P:
   for field in ('host','query','searchBox','select','total','c','empty','tail','scope','folderSection','listSection','catalogCount'):
    need(len(re.findall(r'^\.field final '+field+r':',y,re.M))==1,'non-final owns pure read '+field)
  gm,am=methods(x),methods(y);actual={}
  for key in sorted(SELECT[n]):
   old,new=normalize_old(am[ALIAS.get(key,key)],gm[key],n,key)
   if nd(old)==nd(new):stats={'mode':'exact-nondebug','paths':0}
   else:
    h0,p0=proof(old,LOOPS.get((n,key)),0);h1,p1=proof(new,LOOPS.get((n,key)),1)
    need(h0==h1,'metadata '+key);need(p0==p1,'ordered semantics '+n+'.'+key)
    stats={'mode':'all-loop-cut-paths' if (n,key) in LOOPS else 'all-finite-paths','paths':sum(map(len,p0))}
   actual[gm[key].splitlines()[0].split()[-1]]={'accepted_method':am[ALIAS.get(key,key)].splitlines()[0].split()[-1],'sha256':hashlib.sha256(am[ALIAS.get(key,key)].encode()).hexdigest(),**stats}
  out[n]=actual
  print('PASS',n,len(actual),'of',len(am),'selected',sum(x['paths'] for x in actual.values()),'symbolic paths')
 return out
if __name__=='__main__':verify(*sys.argv[1:])
