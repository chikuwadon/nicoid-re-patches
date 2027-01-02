from pathlib import Path
import re,sys,hashlib,json
sys.path.insert(0,str(Path(__file__).resolve().parents[2]/'v2.7.3-dev.107/tests'))
from verify_catalog_outer import *
# Separate proof for residual methods, existing proof remains unchanged.
ALIASES={'enterDrag':'lambda$enter$3$e-e-a-CatalogReorder98','enterDrop':'lambda$enter$4$e-e-a-CatalogReorder98','unfiledDrop':'lambda$installUnfiled$5$e-e-a-CatalogReorder98'}
# Each edge is compared from every loop header's universal live state;
# the edge may exit to any other loop header. Uninitialized reads reject.
CUTS={
'attach': [('rows',':goto_3f',':goto_3e',{'page':('p0','p0'),'data':('p1','p1'),'frame':('v0','v0'),'scroll':('v8','v8'),'rows':('v7','v7'),'i':('v2','v2')},{'v1':0,'v4':1},{'v9':0,'v4':1})],
'applySort':[
('kind',':goto_15',':goto_15',{'owner':('p0','p0'),'collator':('v0','v0'),'kind':('v1','v1')},{},{}),
('collect',':goto_23',':goto_23',{'owner':('p0','p0'),'collator':('v0','v0'),'kind':('v1','v1'),'list':('v2','v2'),'iter':('v3','v3')},{},{}),
('replace',':goto_45',':goto_33',{'owner':('p0','p0'),'collator':('v0','v0'),'kind':('v1','v1'),'list':('v2','v2'),'i':('v3','v3'),'j':('v4','v4')},{},{})],
'enter':[('rows',':goto_70',':goto_6c',{'owner':('p0','p0'),'iter':('v2','v2')},{'v0':1,'v1':0,'v3':8},{'v0':1,'v1':0,'v3':8})],
'toggleSelection':[('rows',':goto_42',':goto_40',{'owner':('p0','p0'),'iter':('v1','v1')},{'v0':1,'v2':8,'v3':0},{'v0':1,'v2':8,'v3':0})],
'updateCounts':[
('rows',':goto_6',':goto_6',{'owner':('p0','p0'),'iter':('v0','v0')},{},{}),
('folders',':goto_2d',':goto_2d',{'owner':('p0','p0'),'iter':('v0','v0'),'row':('v1','v1'),'group':('v2','v2'),'index':('v3','v3'),'count':('v4','v4')},{'v5':1,'v6':''},{'v5':1,'v6':''})],
'<init>':[('rows',':goto_6b',':goto_5d',{'owner':('p0','p0'),'page':('p1','p1'),'activity':('p2','p2')},{'p5':0,'p4':2},{'v0':0})]
}
# Own final field reads cannot throw on initialized this and are immutable.
# Class declarations and sole writes are verified at call site.
CTOR_INITIALIZED={'original','shown','moves','selection','snapshot','page','rows','scroll','fab','owner','pref','key'}
FINALS={'head','mode','moves','original','shown','owner','selection','snapshot','sort','status','page','pref','key','fab','scroll','rows'}
def full_proof(b,name,side):
 meta,ins,labels,norm,initial=partition(b)
 cuts={}
 for label,a,z,role,old_fixed,new_fixed in CUTS.get(name,[]):
  pc=labels[(a,z)[side]]
  states={k:norm(v[side]) for k,v in role.items()};fixed={norm(k):v for k,v in (old_fixed,new_fixed)[side].items()}
  need(len(set(states.values()))==len(states) and set(states.values()).isdisjoint(fixed),'cut collision')
  cuts[pc]=(label,states,fixed)
 coverage=set()
 def run(start):
  if start is None:stack=[(0,initial,{},(),None,(),True)];label='entry'
  else:
   label,states,fixed=cuts[start]
   stack=[(start,{**{v:(('this',) if k=='owner' else ('loop',label,k)) for k,v in states.items()},**fixed},{n:('final',n) for n in (CTOR_INITIALIZED if name=='<init>' else FINALS)},(),None,(),True)]
  results=set()
  while stack:
   pc,e,fields,events,pending,seen,first=stack.pop()
   if pc in cuts and not (first and pc==start):
    dest,st,fx=cuts[pc]
    need(all(v in e for v in st.values()),'undefined cut state '+dest)
    if 'owner' in st:need(e[st['owner']]==('this',),'cut owner')
    need(all(e.get(v)==c for v,c in fx.items()),'cut constant '+dest+str([(k,e.get(k),c) for k,c in fx.items()]))
    # Constructor's initialized fields are part of externally visible ordered stores.
    if name=='<init>':
     need(set(fields)==CTOR_INITIALIZED,'ctor cut initialized final-field set')
     results.add(events+(('cut',dest,tuple((k,e[v]) for k,v in st.items()),tuple(sorted(fields.items()))),))
    else:results.add(events+(('cut',dest,tuple((k,e[v]) for k,v in st.items())),))
    continue
   need(0<=pc<len(ins) and pc not in seen,'uncovered cycle/fallthrough '+str(pc));coverage.add(pc);seen=seen+(pc,)
   e=dict(e);fields=dict(fields);events=list(events)
   l=ins[pc];op,_,arg=l.partition(' ');nxt=pc+1;p=arg.split(', ')
   def get(r):
    z=norm(r);need(z in e,'uninitialized '+r+' '+l);return e[z]
   def put(r,v):e[norm(r)]=v
   def ev(*a):events.append(tuple(a))
   def own(obj,desc):return get(obj)==('this',) and desc.startswith('Le/e/a/CatalogReorder98;->') and desc.split('->')[1].split(':')[0] in FINALS
   if op.startswith('move-result'):
    need(pending is not None,'pending result missing');value,desc=pending
    need(op==('move-result-object' if desc.startswith(('L','[')) else 'move-result'),'result category')
    put(arg,value);pending=None
   else:
    pending=None
    if op.startswith('invoke-'):
     m=re.fullmatch(r'\{([^{}]*)\}, (L[^ ]+;->[^ ]+)',arg);need(m,'invoke syntax');regs,target=m.groups()
     if '/range' in op:
      a,z=map(norm,regs.split(' .. '));need(a<=z,'range');aa=tuple(get('v'+str(i)) for i in range(a,z+1))
     else:aa=tuple(get(r) for r in regs.split(', ') if r)
     if name=='<init>' and target=='Ljava/lang/StringBuilder;-><init>(Ljava/lang/String;)V':
      need(len(aa)==2 and aa[1]=='local_catalog_sort98_' and aa[0][0]=='new','specific sort key builder')
      ev('call','invoke-direct','Ljava/lang/StringBuilder;-><init>()V',(aa[0],))
      ev('call','invoke-virtual','Ljava/lang/StringBuilder;->append(Ljava/lang/String;)Ljava/lang/StringBuilder;',aa)
     else:ev('call',op.removesuffix('/range'),target,aa)
     desc=target.rsplit(')',1)[1]
     if desc!='V':
      same=target in ('Ljava/lang/StringBuilder;->append(Ljava/lang/String;)Ljava/lang/StringBuilder;','Ljava/lang/StringBuilder;->append(I)Ljava/lang/StringBuilder;')
      pending=(aa[0] if same else ('result',len(events)-1,desc),desc)
    elif op.startswith('iget'):
     dst,obj,desc=p
     if op=='iget-object' and own(obj,desc):
      field=desc.split('->')[1].split(':')[0]
      if name=='<init>':need(field in fields,'read before own final initialization '+field)
      put(dst,fields.get(field,('final',field)))
     else:ev('read',op,get(obj),desc);put(dst,('read',len(events)-1,desc))
    elif op.startswith('iput'):
     src,obj,desc=p;value=get(src);ev('write',op,get(obj),desc,value)
     if own(obj,desc):
      need(name=='<init>','final write after ctor');key=desc.split('->')[1].split(':')[0]
      need(key not in fields,'own final reassignment '+key);fields[key]=value
    elif op.startswith('sget'):
     dst,desc=p
     if name=='enterDrag' and desc=='Landroid/os/Build$VERSION;->SDK_INT:I':
      # Supported API range starts at 26, legacy API<24 arm proven unreachable.
      put(dst,26)
     else:ev('static-read',op,desc);put(dst,('static-read',len(events)-1,desc))
    elif op.startswith('sput'):src,desc=p;ev('static-write',op,desc,get(src))
    elif op=='new-instance':dst,desc=p;ev('new',desc);put(dst,('new',len(events)-1,desc))
    elif op=='new-array':dst,z,desc=p;ev('new-array',desc,get(z));put(dst,('array',len(events)-1,desc))
    elif op=='filled-new-array':
     need(name=='<init>','filled-new-array scope')
     mat=re.fullmatch(r'\{([^}]+)\}, (\[Ljava/lang/String;)',arg);need(mat,'String array scope')
     vals=tuple(get(r) for r in mat.group(1).split(', '));need(len(vals)==3,'constructor label array size')
     ev('new-array',mat.group(2),3);array=('array',len(events)-1,mat.group(2))
     for i,val in enumerate(vals):ev('array-write','aput-object',array,i,val)
     pending=(array,mat.group(2))
    elif op.startswith('aget'):dst,arr,idx=p;ev('array-read',op,get(arr),get(idx));put(dst,('array-read',len(events)-1))
    elif op.startswith('aput'):src,arr,idx=p;ev('array-write',op,get(arr),get(idx),get(src))
    elif op=='check-cast':r,desc=p;ev('cast',get(r),desc)
    elif op=='instance-of':dst,r,desc=p;ev('instance-of',get(r),desc);put(dst,('instance-of',get(r),desc))
    elif op=='const-class':dst,desc=p;put(dst,('class',desc))
    elif op.startswith('const-string'):dst,val=arg.split(', ',1);put(dst,json.loads(val))
    elif op.startswith('const'):dst,val=p;put(dst,int(val,0))
    elif op.startswith('move'):dst,src=p;put(dst,get(src))
    elif op=='nop':pass
    elif op in ('int-to-float','float-to-int','neg-int'):
     dst,r=p;put(dst,(op,get(r)))
    elif re.fullmatch(r'(?:add|sub|xor|mul|div|and|or)-(?:int|float)(?:/2addr|/lit8|/lit16)?',op):
     base=op.split('/')[0]
     if op.endswith('/2addr'):dst,r=p;a,z=get(dst),get(r)
     elif '/lit' in op:dst,r,val=p;a,z=get(r),int(val,0)
     else:dst,r,s=p;a,z=get(r),get(s)
     if base=='div-int':ev('division',a,z)
     if base in ('add-int','xor-int','and-int','or-int'):a,z=sorted([a,z],key=repr)
     put(dst,(base,a,z))
    elif op in ('cmpg-float','cmpl-float'):
     dst,a,z=p;put(dst,(op,get(a),get(z)))
    elif op.startswith('if-'):
     if op in ('if-eqz','if-nez'):condition=('zero',get(p[0]));yes=op=='if-eqz'
     elif op in ('if-eq','if-ne'):condition=('equal',*sorted([get(p[0]),get(p[1])],key=repr));yes=op=='if-eq'
     elif op in ('if-lez','if-gtz','if-ltz','if-gez'):
      key=op[3:-1];kind='le' if key in ('le','gt') else 'lt';condition=(kind,get(p[0]),0);yes=key==kind
     elif op in ('if-le','if-gt','if-lt','if-ge'):
      key=op[3:];kind='le' if key in ('le','gt') else 'lt';condition=(kind,get(p[0]),get(p[1]));yes=key==kind
     else:raise ValueError('branch '+op)
     known=None
     if condition[0]=='zero' and isinstance(condition[1],int):known=condition[1]==0
     elif condition[0] in ('equal','le','lt') and all(isinstance(v,int) for v in condition[1:]):
      a,z=condition[1:];known=a==z if condition[0]=='equal' else a<=z if condition[0]=='le' else a<z
     if known is not None:stack.append((labels[p[-1]] if known==yes else nxt,dict(e),dict(fields),tuple(events),None,seen,False))
     else:
      for truth in (False,True):stack.append((labels[p[-1]] if truth==yes else nxt,dict(e),dict(fields),tuple(events)+(('branch',condition,truth),),None,seen,False))
     continue
    elif op.startswith('goto'):nxt=labels[arg]
    elif op.startswith('return'):
     if name=='<init>':need(set(fields)==FINALS,'ctor return all final fields initialized')
     results.add(tuple(events)+((op,get(arg) if arg else None),));continue
    else:raise ValueError('unsupported '+l)
   stack.append((nxt,e,fields,tuple(events),pending,seen,False))
   need(len(results)+len(stack)<200000,'path cap')
  need(results,'no path');return label,results
 out=dict(run(start) for start in (None,*cuts))
 unused=set(range(len(ins)))-coverage
 if name=='enterDrag' and side==0:
  need(len(unused)==1 and '->startDrag(' in ins[next(iter(unused))],'legacy guard only')
 else:need(not unused,'unexamined '+str(unused))
 return meta,out
def residual(generated,accepted,strict=True):
 oldtext=Path(accepted).read_text();newtext=Path(generated).read_text()
 need(nd(M.sub('',oldtext))==nd(M.sub('',newtext)),'whole class/field ABI')
 a=methods(oldtext);g=methods(newtext); ALIAS.update(ALIASES)
 legacy=a[ALIASES['enterDrag']]
 need(legacy.count('sget v0, Landroid/os/Build$VERSION;->SDK_INT:I')==1 and legacy.count('const/16 v1, 0x18')==1 and legacy.count('if-lt v0, v1, :cond_22')==1 and legacy.count('Landroid/widget/ImageButton;->startDrag(')==1,'supported API26+ legacy cutoff')
 for n in FINALS:
  need(len(re.findall(r'^\.field final '+n+r':',Path(accepted).read_text(),re.M))==1,'final declaration '+n)
  for k,m in a.items():
   if k=='<init>':continue
   need(not re.search(r'iput-object .*Le/e/a/CatalogReorder98;->'+n+r':',m),'final write '+n)
 out={}
 expected={'<init>','addSelectionButton','applySort','attach','back','enter','installUnfiled','enterDrag','enterDrop','unfiledDrop','save','tag','toggleSelection','updateCounts'}
 need(set(g)-SELECT[C]==expected and len(a)==46,'residual Catalog method scope')
 for k in sorted(expected):
  old,new=normalize_old(a[ALIAS.get(k,k)],g[k],C,k)
  try:
   if nd(old)==nd(new):count=0
   else:
    a0,x=full_proof(old,k,0);b0,y=full_proof(new,k,1);need(a0==b0,'metadata')
    if x!=y:
     aa=set((lab,p) for lab,paths in x.items() for p in paths);bb=set((lab,p) for lab,paths in y.items() for p in paths)
     za=next(iter(aa-bb),None);zb=next(iter(bb-aa),None)
     if za and zb:
      # compare against the closest corresponding effect trace
      cand=min(bb-aa,key=lambda q:sum(1 for u,v in zip(za[1],q[1]) if u!=v)+abs(len(za[1])-len(q[1]))) if bb-aa else zb
      za0=za[1];zb0=cand[1]
      i=next((i for i,(u,v) in enumerate(zip(za0,zb0)) if u!=v),min(len(za0),len(zb0)))
      if not strict:print(k,'DIFF',za[0],i,'old',str(za0[i:i+3])[:700],'new',str(zb0[i:i+3])[:700])
     need(x==y,'ordered semantics '+k)
    count=sum(len(v) for v in x.values())
   out[g[k].splitlines()[0].split()[-1]]={'accepted_method':a[ALIAS.get(k,k)].splitlines()[0].split()[-1],'sha256':hashlib.sha256(a[ALIAS.get(k,k)].encode()).hexdigest(),'paths':count,'mode':'all-loop-cut-paths' if k in CUTS else 'all-finite-paths' if count else 'exact-nondebug'}
   print(k,'PASS',count)
  except Exception as e:
   print(k,'FAIL',e)
   if strict:raise
 return out
if __name__=='__main__':residual(*sys.argv[1:])
