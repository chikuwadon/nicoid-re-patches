"""Current state-route source proof; no runtime replacement."""
import re
D='VideoTabInlineController248'
NAMES=set('acceptReturn248 back backPlayback248 installReturn248 intent parkD7 queueRequest248 restoring248 resume resumeFeed257 resumeReturn248 retainedReturn248 route select show248 transferred248'.split())
def proof(p,prev,k,a,b):
 n=k.split('(')[0]
 prev.need(n in NAMES,'selected reviewed route/state method only')
 if n in ('intent','restoring248','select','retainedReturn248'):
  # API26+: exactly one SDK19 branch removed; keep static read.
  pat=r'(?m)(^    sget (\w+), Landroid/os/Build\$VERSION;->SDK_INT:I\n)(?:\s*\n)*    const/16 (\w+), 0x13\n(?:(?:\s*\n)*    const/4 \w+, 0x0\n)?(?:\s*\n)*    if-lt \2, \3, :[\w_]+\n'
  def strip(m):
   z=re.search(r'(?m)^    const/4 \w+, 0x0\n',m[0]);return m[1]+(z[0] if z else '')
  a,count=re.subn(pat,strip,a)
  prev.need(count==1 and 'Landroid/os/Build$VERSION;->SDK_INT:I' in b,'only exact obsolete API19 branch')
  if n=='retainedReturn248':
   orig=p.u.exhaustive
   try:
    p.u.exhaustive=lambda body,prefix=(),throw_at=None,max_branches=22:orig(body,prefix,throw_at,40)
    mode,x,y=prev.proof(p,k,a,b)
   finally:p.u.exhaustive=orig
  else:mode,x,y=prev.proof(p,k,a,b)
  return 'api26-'+mode,x,y
 if n in ('show248','back','installReturn248'):
  sa,sb=[p.u.cc.as_static(t,'Le/e/a/'+D+';') for t in (a,b)]
  cuts={'show248':(':goto_3b',':goto_3a',['p0','p1'],['p0','p1'],{},{}),'back':(':cond_fa',':goto_f8',['p0','v1','v4'],['p0','v1','v4'],{'v0':0,'v2':1},{'v0':0,'v2':1}),'installReturn248':(':cond_5f',':goto_5b',['p0','p1','v0','v6'],['p0','p1','v0','v4'],{'v2':0},{'v2':0})}
  if n=='back':
   ac=p.v.parse(sa)[-1];bc=p.v.parse(sb)[-1]
   prev.need([z[0] for z in ac]==[z[0] for z in bc]==['Ljava/lang/Exception;','Ljava/lang/LinkageError;'],'exact two typed catch table')
   # compare full ordinary paths including active catches before splitting
   old,new,ar,br,af,bf=cuts[n];ca={old:('iteration',ar,af)};cb={new:('iteration',br,bf)}
   aa=p.v.paths(sa,20,cuts=ca);bb=p.v.paths(sb,20,cuts=cb)
   prev.need(aa==bb,'exact normal prefix handler sets')
   def exhaustive(t,cuts,prefix=(),throw=None,start=None):
    rows={}
    def visit(path):
     try:rows[path]=p.v.trace(t,path,max_branches=40,cuts=cuts,start=start,throw_at=throw)
     except p.v.NeedChoice:
      prev.need(len(path)<40,'complete prefix/exception branch proof')
      visit(path+(False,));visit(path+(True,))
    visit(prefix);return rows
   left=exhaustive(sa,ca);right=exhaustive(sb,cb);prev.need(left==right,'all complete prefix paths')
   la=exhaustive(sa,ca,start='iteration');lb=exhaustive(sb,cb,start='iteration');prev.need(la==lb,'all arbitrary iterator paths')
   count=0
   for typ in ('Ljava/lang/Exception;','Ljava/lang/LinkageError;'):
    sub=lambda t:'\n'.join(l for l in t.splitlines() if not l.strip().startswith('.catch ') or l.strip().startswith('.catch '+typ+' '))
    x,y=sub(sa),sub(sb);xx,yy=exhaustive(x,ca),exhaustive(y,cb);prev.need(xx==yy,'typed prefix')
    seen=set()
    for path,events in xx.items():
     for j,(ev,hs) in enumerate(events):
      if not hs:continue
      pre=path[:sum(z[0][0]=='branch' for z in events[:j])]
      if (j,pre) in seen:continue
      seen.add((j,pre));rx,ry=exhaustive(x,ca,pre,j),exhaustive(y,cb,pre,j)
      prev.need(rx==ry,'all typed caught effect continuations');count+=len(rx)
   return 'loop-cut-multicatch',len(left)+len(la),count
  x,y=p.u.cuts(sa,sb,*cuts[n]);return 'loop-cut',x,y
 return prev.proof(p,k,a,b)
