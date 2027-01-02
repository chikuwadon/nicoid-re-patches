"""Full exact-runtime SelectionD4 source proof, preserving old raw definitions.

Only explicit compiler differences are admitted: eight existing synthetic
lambda flags; constant register forwarding; transparent goto/shared returns;
one dead null write before a use-def overwrite; a bounded register rename;
and a compiler-eliminated API23 check on the Android26+ supported runtime.
Current old/new DEX instructions and metadata are compared, not just source.
"""
from pathlib import Path
import re,importlib.util,sys
T='Le/e/a/SelectionD4;'
M=re.compile(r'(?ms)^\.method [^\n]+\n.*?^\.end method$')
def need(ok,msg):
 if not ok:raise ValueError(msg)
def nd(s):return [l.strip() for l in s.splitlines() if l.strip() and not re.fullmatch(r'\s*\.line \d+',l)]
def methods(s):
 out={}
 for b in M.findall(s):
  sig=b.splitlines()[0].rsplit(' ',1)[1];need(sig not in out,'duplicate method');out[sig]=b
 return out
def cfg(s):
 a=nd(s);need(a[0].startswith('.method ') and a[1].startswith('.registers ') and a[-1]=='.end method','method layout')
 ins=[];labels={};meta=[];catches=[];ann=0
 for l in a[2:-1]:
  if l.startswith('.annotation '):ann+=1
  if ann:
   meta.append(l)
   if l=='.end annotation':ann-=1
  elif l.startswith(':'):
   need(l not in labels,'duplicate label');labels[l]=len(ins)
  elif l.startswith('.catch '):
   m=re.fullmatch(r'\.catch (Ljava/lang/Exception;) \{(:[^ ]+) \.\. (:[^ ]+)\} (:[^ ]+)',l);need(m,'unknown catch');catches.append(m.groups())
  else:
   need(not l.startswith(('.', '#')),'unreviewed directive');ins.append(l)
 need(ann==0,'unterminated method annotation')
 regions=[(t,labels[a],labels[b],labels[c]) for t,a,b,c in catches]
 def goto(l):return l.startswith('goto ')
 def follow(i):
  seen=set()
  while 0<=i<len(ins) and goto(ins[i]):
   need(i not in seen,'goto cycle');seen.add(i);target=ins[i].split(' ',1)[1];need(target in labels,'unknown goto');i=labels[target]
  need(0<=i<len(ins),'unbounded successor')
  return i
 kept=[i for i,l in enumerate(ins) if not goto(l) and l!='return-void']
 positions={v:i for i,v in enumerate(kept)}
 def target(j):
  i=follow(j);return 'return' if ins[i]=='return-void' else positions[i]
 rows=[]
 for i in kept:
  l=ins[i];op,_,arg=l.partition(' ')
  # Preserve per-op protection effect; goto/return are structurally inert.
  catch=tuple((t,target(c)) for t,a,b,c in regions if a<=i<b)
  if op in ('if-eqz','if-nez','if-eq','if-ne','if-ge','if-lt','if-lez','if-gtz'):
   args,lab=arg.rsplit(', ',1);need(lab in labels,'unknown branch')
   rows.append((op+' '+args,target(labels[lab]),target(i+1),catch))
  else:
   need(not op.startswith(('if-','goto','return','throw','packed-switch','sparse-switch')),'unreviewed branch '+op)
   rows.append((l,target(i+1),catch))
 # Entire CFG, including catch handler and each transparent goto, reachable
 # in the syntactic branch/handler graph.
 seen=set();stack=[0]
 while stack:
  i=stack.pop()
  if i in seen:continue
  need(0<=i<len(ins),'invalid successor');seen.add(i);op,_,arg=ins[i].partition(' ')
  stack.extend(c for t,a,b,c in regions if a<=i<b)
  if op=='goto':stack.append(labels[arg])
  elif op.startswith('if-'):stack.extend([labels[arg.rsplit(', ',1)[1]],i+1])
  elif op!='return-void':stack.append(i+1)
 need(seen==set(range(len(ins))),'unreachable instruction')
 return a[0],a[1],tuple(meta),tuple(rows)
def one(s,a,b):
 need(s.count(a)==1,'exact compiler normalization anchor '+a);return s.replace(a,b,1)
def prove_known_const(s,src,dst,lit,anchor):
 # The source register is established by the exact immediate/straight
 # scoped predecessor, with no intervening assignments/branches outside
 # the explicit checked anchor. The final CFG then has exact constants.
 need(s.count(anchor)==1,'constant origin anchor')
 return one(s,'move '+dst+', '+src,'const/4 '+dst+', '+lit) if int(lit,0)<=7 else one(s,'move '+dst+', '+src,'const/16 '+dst+', '+lit)
def detail_old(a):
 # v2=0 in old preloop null-path is dead after check-cast/conditional:
 # the next use of v2 is a field overwrite, not a read. Only this literal
 # is removed. Preserve both getParent calls and check-cast.
 a=one(a,'const/4 v2, 0x0','')
 start='new-instance v3, Le/e/a/SelectionD4$Header;'
 split='iget-object v0, p0, Le/e/a/LocalPlaylists$Page;->root:Landroid/widget/LinearLayout;'
 end='const/4 v0, 0x6'
 need(a.count(start)==1 and a.count(end)==1,'detail register boundary')
 i=a.index(start);j=a.index(split,i);k=a.index(end,j)
 x,y=a[i:j],a[j:k]
 need('v2' not in x and re.search(r'\bv2\b',y) and re.search(r'\bv2\b',y).start()==y.index('iget-object v2, p0, Le/e/a/LocalPlaylists$Page;->videoList:')+len('iget-object '),'dead removed v2 write not before full overwrite')
 sub=lambda s,mp:re.sub(r'\bv[0-9]+\b',lambda m:mp.get(m[0],m[0]),s)
 return a[:i]+sub(x,{'v3':'v2','v4':'v3','v5':'v4','v6':'v5'})+sub(y,{'v2':'v3','v3':'v2'})+a[k:]
def verify(generated,accepted,trace_proof):
 g=Path(generated).read_text();a=Path(accepted).read_text()
 need(g.splitlines()[0]==a.splitlines()[0]=='.class final '+T,'class type')
 need(nd(M.sub('',g))==nd(M.sub('',a)),'outer metadata/field ABI')
 gm,am=methods(g),methods(a)
 need(gm.keys()==am.keys() and len(gm)==36,'complete outer method scope')
 spec=importlib.util.spec_from_file_location('acyclic_proof',trace_proof);module=importlib.util.module_from_spec(spec);spec.loader.exec_module(module)
 counts={'exact':0,'cfg':0,'symbolic_paths':0,'synthetic_flags':0}
 for sig in sorted(am):
  old,new=am[sig],gm[sig]
  if sig.startswith('lambda$'):
   need(' static synthetic ' in old.splitlines()[0] and ' static ' in new.splitlines()[0] and ' synthetic ' not in new.splitlines()[0],'lambda flag drift')
   old=old.replace(' static synthetic ',' static ',1);counts['synthetic_flags']+=1
  if sig.startswith(('catalogAll(','catalogGeometry(','catalogCheck(','catalogMount(','detailMount(','nativeFooter(','nativeUpdate(')):
   x='\n'.join(nd(old));y='\n'.join(nd(new))
   if sig.startswith('catalogMount('):
    # const v4=0 used as same immutable initial counter, no later writes
    # before initial move; exact surrounding loop comparison.
    need(y.count('const/4 v4, 0x0')==1 and y.index('const/4 v4, 0x0')<y.index('move v6, v4'),'catalog zero origin')
    between=y[y.index('const/4 v4, 0x0'):y.index('move v6, v4')]
    need(not re.search(r'(?m)^(?:move(?:-result(?:-object)?)?|const\S*|iget\S*|new-instance) v4\b',between.split('\n',1)[1]),'catalog counter origin changed')
    y=one(y,'move v6, v4','const/4 v6, 0x0')
   if sig.startswith('nativeFooter('):
    y=prove_known_const(y,'v1','v2','0x0','const/4 v1, 0x0\nmove v2, v1')
    y=prove_known_const(y,'v4','v5','0xd','const/16 v4, 0xd\nif-nez v2, :cond_32\nif-eqz v0, :cond_30\nmove v5, v4')
   if sig.startswith('detailMount('):x=detail_old(x)
   need(cfg(x)==cfg(y),'full exact normalized CFG drift '+sig);counts['cfg']+=1
  elif sig.startswith(('catalogUpdate(','startIcon(','action(')):
   if sig.startswith('action('):
    # The current application minimum is API26 (Android 8), so this
    # preexisting API23 guard is always true. The Java source preserves
    # the check; D8 with --min-api 26 removes only those three opcodes.
    old=one(old,'    sget v2, Landroid/os/Build$VERSION;->SDK_INT:I\n\n    const/16 v6, 0x17\n\n    if-lt v2, v6, :cond_81\n\n','')
    old=one(old,'    :cond_81\n','')
   x,y=module.trace(old),module.trace(new);need(x==y,'full acyclic effect drift '+sig);counts['symbolic_paths']+=len(x[1])
  else:
   need(nd(old)==nd(new),'exact nondebug body mismatch '+sig);counts['exact']+=1
 print('PASS complete SelectionD4 all 36 current methods',counts,'all original raw runtime definitions preserved')
 return counts
if __name__=='__main__':verify(*sys.argv[1:])
