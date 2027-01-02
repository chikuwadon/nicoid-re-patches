"""Strict current UiDialogs view and popup routing predicates; no runtime donor."""
from pathlib import Path
import importlib.util,re
def need(x,m):
 if not x:raise ValueError(m)
def expanded_arrays(p,s,expected):
 # Scope only the exact concrete primitive/reference initializers observed in
 # these methods. All values already occupy ordinary non-wide registers.
 # The fresh array temporary makes allocation and stores precede the original
 # move-result assignment, including when that assignment overwrites an input.
 header,total,args,_,_,_,_=p.v.parse(s);base=total-len(args)
 need(all(t not in ('J','D') for t in args),'nonwide exact signature')
 need(all(int(i)<base for i in re.findall(r'(?<![A-Za-z0-9_$])v(\d+)(?![A-Za-z0-9_$])',s)),'no explicit v aliases of parameter registers')
 pat=r'(?m)^    filled-new-array(/range)? \{([^}]+)\}, (\[I|\[Ljava/lang/Object;)\n\s*move-result-object ([vp]\d+)'
 seen=[]
 def sub(match):
  ranged,regs,typ,dst=match.groups()
  if ranged:
   q=re.fullmatch(r'([vp])(\d+) \.\. \1(\d+)',regs);need(q and int(q[2])<=int(q[3]),'exact contiguous same-kind initializer range')
   regs=[q[1]+str(i) for i in range(int(q[2]),int(q[3])+1)]
  else:regs=regs.split(', ')
  need(all(re.fullmatch(r'[vp]\d+',r) for r in regs),'valid initializer values')
  seen.append((typ,len(regs)))
  index=f'v{base}';arr=f'v{base+1}'
  out=[f'    const/16 {index}, {len(regs)}',f'    new-array {arr}, {index}, {typ}']
  for ix,r in enumerate(regs):
   out.extend([f'    const/16 {index}, {ix}',f'    '+('aput' if typ=='[I' else 'aput-object')+f' {r}, {arr}, {index}'])
  out.append(f'    move-object {dst}, {arr}')
  return '\n\n'.join(out)
 x=re.sub(pat,sub,s)
 need(seen==expected and 'filled-new-array' not in x,'exact initializer types/count/order')
 x=x.replace(f'    .registers {total}',f'    .registers {total+2}',1)
 return x
def paired(p,a,b,types):
 ac=p.v.parse(a)[-1];bc=p.v.parse(b)[-1]
 need([q[0] for q in ac]==types==[q[0] for q in bc],'exact catch types')
 ar,br=p.u.exhaustive(a),p.u.exhaustive(b);need(ar==br,'normal ordered effects')
 count=0
 for typ in types:
  sub=lambda s:'\n'.join(l for l in s.splitlines() if not l.strip().startswith('.catch ') or l.strip().startswith('.catch '+typ+' '))
  x,y=p.u.complete_effects(sub(a),sub(b));need(x==len(ar),'all normal paths');count+=y
 return [len(ar),count]
def proof(m,p,n,k,a,b):
 name=k.split('(')[0]
 if name=='glassNative17':
  need(a.splitlines()[0]==b.splitlines()[0],'exact ABI')
  ac=p.v.parse(a)[-1];bc=p.v.parse(b)[-1]
  types=['Ljava/lang/Exception;','Ljava/lang/LinkageError;']
  need([q[0] for q in ac]==types==[q[0] for q in bc],'exact reflection exceptions')
  ar,br=p.u.exhaustive(a),p.u.exhaustive(b);need(ar==br,'normal effects incl ordered catch types')
  count=0
  for typ in types:
   sub=lambda s:'\n'.join(l for l in s.splitlines() if not l.strip().startswith('.catch ') or l.strip().startswith('.catch '+typ+' '))
   x,y=p.u.complete_effects(sub(a),sub(b));need(x==len(ar),'all normal paths');count+=y
  return 'reflection-catch',[len(ar),count]
 if name in ('glassDrawerInset35','glassBar27'):
  expect=[('[I',3)] if name=='glassDrawerInset35' else [('[I',4),('[Ljava/lang/Object;',3)]
  aa,bb=expanded_arrays(p,a,expect),expanded_arrays(p,b,expect)
  return 'typed-initializers',paired(p,aa,bb,['Ljava/lang/RuntimeException;','Ljava/lang/LinkageError;']) if name=='glassDrawerInset35' else list(p.u.complete_effects(aa,bb))
 if name=='anchoredSource263':
  return 'extended-finite',list(p.v.compare(a,b,max_branches=40))
 if name=='glassDrawerX31':
  # signed DEX unary negation is exactly reverse-subtraction from zero.
  def neg(s):
   return re.sub(r'(?m)^    neg-int ([vp]\d+), ([vp]\d+)\s*$',r'    rsub-int \1, \2, 0x0',s)
  need(a.count('neg-int ')==b.count('neg-int ')==1,'exact unary negation sites')
  return 'neg-int',list(p.u.complete_effects(neg(a),neg(b)))
 cuts={
 'glassNativeMenu24':(':goto_49',':goto_49',['p0','p1','p2','v0'],['p0','p1','p2','v0'],{'v1':0},{'v1':0}),
 'glassVisibleList25':(':goto_5b',':goto_5a',['p0','p1','p2','p3','v0'],['p0','p1','p2','p3','v0'],{'v1':0},{'v1':0}),
 'glassParent257':(':goto_13',':goto_13',['p0','v0','v1','v2','v3'],['p0','v0','v1','v3','v2'],{},{}),
 }
 if name in cuts:
  need(a.splitlines()[0]==b.splitlines()[0],'exact ABI')
  return 'route-loop',list(p.u.cuts(a,b,*cuts[name]))
 if name=='glassTopOwner7' and k.count('Landroid/view/View;')==4:
  need(a.splitlines()[0]==b.splitlines()[0],'exact ABI')
  ca={':goto_9':('outer',['p0','p1','p2','p3','v1','v2'],{}),':goto_33':('inner',['p0','p1','p2','p3','v1','v2','v3','v4','v5'],{})}
  cb={':goto_9':('outer',['p0','p1','p2','p3','v1','v2'],{'v0':0}),':goto_35':('inner',['p0','p1','p2','p3','v1','v2','v4','v3','v5'],{'v0':0})}
  results=[p.v.compare(a,b,cuts_a=ca,cuts_g=cb,start=start,max_branches=22) for start in (None,'outer','inner')]
  return 'two-loop-induction',[sum(t[0] for t in results),sum(t[1] for t in results)]
 raise ValueError('unreviewed route proof '+k)
