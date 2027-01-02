"""Complete current install source proof. Exact typed handler targets, all finite cutpoint segments and independent arbitrary handler states. Never a DEX donor."""
import re
D='VideoTabInlineController248'
def prove(p,prev,a,b):
 prev.need(a.splitlines()[0]==b.splitlines()[0]=='.method private install(Le/e/a/VideoTabInlineController248$Request;Landroid/os/Bundle;)V','exact actual install ABI')
 a,b=[p.u.cc.as_static(t,'Le/e/a/'+D+';') for t in (a,b)]
 # Every write to persistent registers (including wide pairs) is inventoried.
 # This prevents an exception-entry invariant from assuming an overwritten
 # controller, pending request, null/false or replacing flag.
 def writes(t,r):
  result=[]
  for l in t.splitlines():
   z=l.strip()
   if not z or z[0] in '.:#':continue
   op=z.split()[0]; args=z[len(op):].strip()
   if op.startswith(('invoke-','if-','goto','return','iput','sput','aput','throw','monitor-','packed-switch','sparse-switch','fill-array-data')) or op=='nop':continue
   # all other actual DEX operations write their first register (check-cast
   # and move-exception conservatively included; wide high word included).
   first=args.split(',')[0].strip()
   if first==r:result.append(z)
   if ('wide' in op or op.endswith(('-long','-double'))) and re.fullmatch(r'[vp]\d+',first) and first[0]==r[0] and int(first[1:])+1==int(r[1:]):
    result.append(z)
  return result
 for t,flag,generated,mstart,mend,hstart in ((a,'v6',False,':try_start_198',':try_end_1b9',':goto_32b'),(b,'v5',True,':try_start_196',':try_end_1b7',':goto_32f')):
  prev.need(writes(t,'p0')==[],'controller receiver never overwritten')
  prev.need(writes(t,'p1')==['move-exception p1']*(2 if generated else 1),'request retained until outer cleanup exception assignment')
  prev.need(writes(t,'v1')==['move-result v1','const/4 v1, 0x0'] and writes(t,'v2')==['const/4 v2, 0x0'],'null and zero initialized before first catch scope')
  prev.need(writes(t,flag)==['const/4 '+flag+', 0x1',('move '+flag+', v2' if generated else 'const/4 '+flag+', 0x0')],'replacing flag exactly true then pre-catch false')
  prev.need(t.index('const/4 v1, 0x0')<t.index(':try_start_f') and t.index('const/4 v2, 0x0')<t.index(':try_start_f'),'fixed exception live registers initialized')
  mount=t[t.index(mstart+'\n'):t.index(mend+'\n')]
  prev.need(writes(mount,'v0')==[],'exact mount quiet argument preserved at every exception site')
  tail=t[t.index('\n    '+hstart+'\n'):]
  prev.need(writes(tail,'p2')==[],'primary exception retained through nested catch handlers '+repr(writes(tail,'p2')))
 ca={};cb={}
 def cut(name,olda,newb,ar,br=None,af=None,bf=None):
  ca[olda]=(name,ar,af or {'v1':0,'v2':0,'v6':1});cb[newb]=(name,br or ar,bf or {'v1':0,'v2':0,'v5':1})
 regs=['p0','p1','p2','v3','v4']
 cut('victim',':goto_de',':goto_d9',regs)
 cut('replace',':cond_fb',':cond_f6',regs)
 cut('register',':goto_161',':goto_15e',regs)
 cut('mount-entry',':try_start_198',':try_start_196',regs+['v0'])
 cut('mounted',':goto_1be',':goto_1bc',regs) # generated cond or goto?
 cut('record',':goto_230',':cond_22b',['p0','p1','p2','v3','v4','v9'],['p0','p1','p2','v3','v4','v0'])
 def exhaustive(body,max_branches,cuts,start=None):
  rows={}
  def walk(path):
   try:rows[path]=p.v.trace(body,path,max_branches=max_branches,cuts=cuts,start=start)
   except p.v.NeedChoice:
    prev.need(len(path)<max_branches,'complete acyclic path budget')
    walk(path+(False,));walk(path+(True,))
  walk(())
  return rows
 # tag every handler target with its exact semantic destination, compare
 # ordinary events with destination identity (not merely type). Duplicate
 # generated outer cleanup code is separately proved identical.
 maps=[
 {':catch_329':'preException',':catch_327':'preLinkageError',':catch_325':'postException',':catch_323':'postLinkageError',':catchall_378':'outerThrowable',':catchall_31d':'mountThrowable',':catch_356':'removeException',':catch_354':'removeLinkageError',':catch_36e':'saveRuntimeException',':catch_36c':'saveLinkageError'},
 {':catch_32d':'preException',':catch_32b':'preLinkageError',':catch_31f':'postException',':catch_31d':'postLinkageError',':catchall_321':'outerThrowable',':catchall_37d':'outerThrowable',':catchall_317':'mountThrowable',':catch_35a':'removeException',':catch_358':'removeLinkageError',':catch_372':'saveRuntimeException',':catch_370':'saveLinkageError'}]
 def tag(body,m):
  def one(x):
   typ,ran,dest=x.groups();n=m[dest]
   typ=typ or 'Ljava/lang/Throwable;'
   prev.need(n.endswith(typ.split('/')[-1][:-1]),'exact catch type for destination '+n)
   return '    .catch Lproof/'+n+'; '+ran+' '+dest
  out,num=re.subn(r'(?m)^    \.catch(?: (L[^;]+;)|all) (\{[^}]+\}) (:[^\n]+)$',one,body)
  prev.need(num==sum(l.strip().startswith(('.catch ','.catchall ')) for l in body.splitlines()) and num==(22 if m is maps[0] else 19),'complete catch declaration inventory');return out
 a,b=tag(a,maps[0]),tag(b,maps[1])
 # Compare handler entry continuation starting after the pinned move-exception.
 # New live exception parameter binds the same value regardless of local slot.
 def inject_label(t,dest,label):
  pat=r'(?m)^    '+re.escape(dest)+r'\n\s*move-exception (\w+)\n'
  m=re.search(pat,t);prev.need(m,'exact handler move-exception '+dest)
  return t[:m.end()]+'    '+label+'\n'+t[m.end():],m[1]
 counts=[]
 pairs=[('preE',':catch_329',':catch_32d'),('preL',':catch_327',':catch_32b'),('postE',':catch_325',':catch_31f'),('postL',':catch_323',':catch_31d'),('outer',':catchall_378',':catchall_321'),('outer2',':catchall_378',':catchall_37d'),('mount',':catchall_31d',':catchall_317'),('removeE',':catch_356',':catch_35a'),('removeL',':catch_354',':catch_358'),('saveE',':catch_36e',':catch_372'),('saveL',':catch_36c',':catch_370')]
 for name,ad,bd in pairs:
  xa,er=inject_label(a,ad,':proof_start');xb,fr=inject_label(b,bd,':proof_start')
  if name.startswith('outer'):
   ar=['p0',er];br=['p0',fr];af={'v2':0};bf={'v2':0}
  elif name=='mount':
   ar=['p0','p1',er,'v0'];br=['p0','p1',fr,'v0'];af={'v1':0,'v2':0};bf={'v1':0,'v2':0}
  elif name.startswith(('remove','save')):
   ar=['p0','p1','p2',er];br=['p0','p1','p2',fr];af={'v1':0,'v2':0};bf={'v1':0,'v2':0}
  else:
   ar=['p0','p1',er];br=['p0','p1',fr];af={'v1':0,'v2':0};bf={'v1':0,'v2':0}
   if name.startswith('post'):af['v6']=1;bf['v5']=1
  x=exhaustive(xa,25,cuts={':proof_start':(name,ar,af)},start=name);y=exhaustive(xb,25,cuts={':proof_start':(name,br,bf)},start=name)
  prev.need(x==y,'exact arbitrary caught continuation '+name)
  counts.append((name,len(x)))
 normal=[]
 for start in [None,*[x[0] for x in ca.values()]]:
  x=exhaustive(a,30,cuts=ca,start=start);y=exhaustive(b,30,cuts=cb,start=start)
  prev.need(x==y,'exact normal/loop cutpoint with tagged catch destinations '+str(start))
  normal.append((start,len(x)))
 return ('typed-handler-cutpoint',sum(n for _,n in normal),sum(n for _,n in counts))
