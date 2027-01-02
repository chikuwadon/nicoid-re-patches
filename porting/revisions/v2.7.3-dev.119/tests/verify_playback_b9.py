"""Phase5 batch9: five source-only playback method proofs.
No compiler output is a runtime donor. Original complete DEX is retained.
"""
import sys,inspect,re,json,hashlib
from pathlib import Path
PLAN={'presentation':{'PlaybackPresentation':{'touch(Landroid/app/Activity;Landroid/view/MotionEvent;)Z':'touch-selector','update(Ljava/lang/Object;Landroid/app/Activity;Landroid/view/View;)V':'nested-presentation-debug'}},'icons':{'PlayerIcons':{'apply(Landroid/view/View;Ljava/lang/String;Z)V':'typed-boolean','attach(Landroid/view/View;)V':'loop-array','watchPlayback(Landroid/view/View;)V':'exact','lambda$2(Landroid/view/View;Landroid/view/View;)V':'nested-debug'}}}
def need(x,m):
 if not x:raise ValueError(m)
def sha(x):
 if isinstance(x,Path):x=x.read_bytes()
 if isinstance(x,str):x=x.encode()
 return hashlib.sha256(x).hexdigest()
def context(rev):
 sys.path[:0]=[str(rev/'v2.7.3-dev.118'),str(rev/'v2.7.3-dev.118/tests'),str(rev/'v2.7.3-dev.117/tests'),str(rev/'v2.7.3-dev.116')]
 from phase5_b6_ui_proof import setup
 from verify_playback_remaining import load_context,normalize
 _,ctx=load_context(rev);u6,b5=setup(rev.parents[1])
 return ctx, u6,b5,normalize
def engine9(u6):
 cc=u6.cc;fn=inspect.getsource(cc.engine);anchor='    s=path.read_text()'
 # Existing reference-array proof extended only for exact nested nine row
 # String[][] and existing String[2] rows (fully ordered allocations).
 changes=[
   ("elif op=='filled-new-array':","elif op in ('filled-new-array','filled-new-array/range'):"),
   (r'\{([vp]\d+(?:, [vp]\d+)*)\}, (\[Ljava/lang/(?:Object|String|Class);)',r'\{([vp]\d+(?:(?:, | \.\. )[vp]\d+)*)\}, (\[Ljava/lang/(?:Object|String|Class);|\[\[Ljava/lang/String;)'),
   ("regs=mm[1].split(', ');typ=mm[2];values=[get(r) for r in regs]","regs=mm[1].split(', ');typ=mm[2]\n            if op.endswith('/range'):\n                lo,hi=mm[1].split(' .. ');regs=['v'+str(i) for i in range(reg(lo),reg(hi)+1)]\n            values=[get(r) for r in regs]"),
   ("('[Ljava/lang/Class;',1)}","('[Ljava/lang/Class;',1),('[[Ljava/lang/String;',9)}"),
 ]
 for x,y in changes:fn=fn.replace(anchor,anchor+'\n    assert s.count('+repr(x)+')==1\n    s=s.replace('+repr(x)+','+repr(y)+')')
 marker="    v=types.ModuleType('comment_current_proof_engine')";x="('int-to-float','float-to-int','long-to-float','int-to-long','float-to-double')";y=x[:-1]+",'int-to-double','double-to-float')"
 fn=fn.replace(marker,"    assert s.count("+repr(x)+")==1\n    s=s.replace("+repr(x)+","+repr(y)+")\n"+marker)
 x='            else:val=(kind,x,y)'
 y='''            elif kind=='xor-int' and isinstance(x,int) and isinstance(y,int):val=x^y
            elif kind=='and-int' and (x==0 or y==0):val=0
            elif kind=='and-int' and x==1:val=y
            elif kind=='and-int' and y==1:val=x
            else:val=(kind,x,y)'''
 fn=fn.replace(marker,"    assert s.count("+repr(x)+")==1\n    s=s.replace("+repr(x)+","+repr(y)+")\n"+marker)
 env=dict(cc.__dict__);exec(fn,env);return env['engine'](Path(cc.__file__).resolve().parents[2]/'v2.7.3-dev.109/tests/proof_engine.py')

def selector_dead(q,body,allowed):
 # All successor edges from the unique MotionEvent selector definition;
 # the tainted v3 may only be read by the reviewed equality selector.
 # Stop on definite overwrite or return; reject any other use or alias.
 h,total,args,ann,ls,labels,catches=q.parse(body)
 need(total-2>3 and not catches,'no parameter alias or catch edges for selector')
 k=[i for i,line in enumerate(ls) if 'Landroid/view/MotionEvent;->getActionMasked()I' in line];need(len(k)==1,'one selector call')
 i=k[0]+1;need(ls[i]=='move-result v3','actual selector definition')
 allowed=set(allowed);work=[i+1];seen=set();discharged=set()
 while work:
  pc=work.pop()
  if pc in seen:continue
  seen.add(pc);need(0<=pc<len(ls),'selector CFG range')
  line=ls[pc];op,_,arg=line.partition(' ')
  if op.startswith(':'):work.append(pc+1);continue
  if re.search(r'(?<![\w$])v3(?![\w$])',arg):
   if line in allowed:
    need(op.startswith('if-'),'only exact selector comparisons');discharged.add(line)
   else:
    first,*rest=arg.split(', ',1)
    need(first=='v3' and op.startswith(('move-result','const','iget','new-instance','move')) and '/2addr' not in op and (not rest or not re.search(r'(?<![\w$])v3(?![\w$])',rest[0])),'selector live outside dispatch '+line)
    continue
  if op.startswith('return'):continue
  if op.startswith('goto'):work.append(labels[arg]);continue
  # All remaining conditional instructions have one label operand.
  if op.startswith('if-'):work.append(labels[arg.rsplit(', ',1)[-1]])
  need(not op.endswith('switch'),'unproved secondary dispatch')
  work.append(pc+1)
 need(discharged==allowed,'all generated dispatch branches reached')
def touch(q,b5,a,b):
 # Pinned whole-int domain: old packed selector keys 0..5; generated
 # selector recognizes only 0,1,3,5 before entering actual action bodies.
 m=re.search(r'(?ms)^    (:pswitch_data_\w+)\n    \.packed-switch (0x[0-9a-f]+)\n(.*?)^    \.end packed-switch\n',a)
 need(m,'old packed switch')
 table={int(m[2],0)+i:z.strip() for i,z in enumerate([z for z in m[3].splitlines() if z.strip()])}
 need(set(table)==set(range(6)),'old selector domain')
 a=a.replace(m[0],'');sel='    packed-switch v3, '+m[1];need(a.count(sel)==1,'one original selector')
 # Pinned selector register has no effect consumers except control.
 # The prefix checking 0,1,3,5 is the complete generated selector.
 flat=r'move-result v3\s+const/4 v4, 0x1\s+if-eqz v3, :\w+\s+if-eq v3, v4, :\w+\s+const/4 p0, 0x3\s+if-eq v3, p0, :\w+\s+const/4 p0, 0x5\s+if-ne v3, p0, :\w+'
 fm=re.search(flat,b);need(fm,'exact generated complete selector domain')
 selector_dead(q,b,[z.strip() for z in fm[0].splitlines() if z.strip().startswith('if-')])
 need(not re.findall(r'(?m)^    (?:and|xor)-int[^ ]*',a+'\n'+b),'no boolean normalization in touch')
 pattern=r'(invoke-virtual \{p1\}, Landroid/view/MotionEvent;->getActionMasked\(\)I\n\n    move-result v3)'
 def specialize(s,action):
  need(len(re.findall(pattern,s))==1,'single selector result')
  return re.sub(pattern,r'\1\n    const v3, '+str(action),s,count=1)
 paths=exceptions=0
 for action in [-2147483648,-1,0,1,2,3,4,5,6,2147483647]:
  x=a.replace(sel,'    goto '+table[action] if action in table else '    nop')
  selector_dead(q,x,[])
  n,m=b5.cut_effects(q,specialize(x,action),specialize(b,action),{}, {},(None,));paths+=n;exceptions+=m
 return [paths,exceptions]
def attach(q,b5,a,b):
 need(not re.findall(r'(?m)^    (?:and|xor)-int[^ ]*',a+'\n'+b),'no boolean normalization in attach')
 cut={':goto_5f':('child',['p0','v0','v1','v3'],{'v2':0})}
 # Source-independent allocation/loop proof: prefix all captures, then
 # induction over remaining list width; fixed v2 is retained zero.
 n,m=b5.cut_effects(q,a,b,cut,cut,(None,'child'));return [n,m]
def apply(q,b5,a,b):
 # Actual param p2 is Z, so all legal values are exhausted. In generated
 # body the only normalized ops here are 1^bool and bool&0/1.
 ab=[z.strip() for z in a.splitlines() if re.match(r'\s+(and|xor)-int',z)]
 gb=[z.strip() for z in b.splitlines() if re.match(r'\s+(and|xor)-int',z)]
 need(ab==['xor-int/2addr v2, v3'] and gb==['xor-int/lit8 v1, v1, 0x1','xor-int/lit8 p2, p2, 0x1','and-int/2addr p2, v1'],'only reviewed typed boolean operations')
 need(re.search(r'const/4 v3, 0x1\s+new-instance v1, Le/e/a/PlayerIcons\$Icon;\s+invoke-virtual \{p0\}, Landroid/view/View;->getParent\(\)Landroid/view/ViewParent;\s+move-result-object v2\s+instance-of v2, v2, Landroid/widget/RelativeLayout;\s+xor-int/2addr v2, v3',a),'old XOR is exact typed instanceof complement')
 need(re.search(r'instance-of v1, v1, Landroid/widget/RelativeLayout;\s+xor-int/lit8 v1, v1, 0x1\s+xor-int/lit8 p2, p2, 0x1\s+and-int/2addr p2, v1\s+invoke-direct \{v0, p1, p2\}, Le/e/a/PlayerIcons\$Icon;-><init>\(Ljava/lang/String;Z\)V',b),'new AND only consumes two boolean complements')
 n=m=0
 for flat in (0,1):
  def spec(s):
   needle=r'(?m)^(    \.registers \d+)$'
   need(len(re.findall(needle,s))==1,'one register declaration')
   return re.sub(needle,r'\1\n    const/4 p2, '+str(flat),s,count=1)
  i,j=b5.cut_effects(q,spec(a),spec(b),{}, {},(None,));n+=i;m+=j
 return [n,m]
def verify(rev,actual,roots,debug,previous,lock=None,presentation_debug=None):
 ctx,u6,b5,normalize=context(rev);mi,c,v,u,e=ctx;q=engine9(u6);A=Path(actual)/'e/e/a'
 prior=json.loads((rev/'v2.7.3-dev.118/phase5-scope.json').read_text())['phase5_partial_selected_methods']
 # Synthetic IDs are tied to exact callback signature and target, not numeric order.
 PA={'PlaybackPresentation$0':'PlaybackPresentation$$ExternalSyntheticLambda0','PlaybackPresentation$1':'PlaybackPresentation$$ExternalSyntheticLambda1','PlaybackPresentation$2':'PlaybackPresentation$$ExternalSyntheticLambda2'}
 LA={'lambda$0':'lambda$shortsHeader$0','lambda$1':'lambda$shortsRanking$1','lambda$2':'lambda$update$2'}
 def inventory(d,gr,successor=True):
  out={}
  for f in (Path(d)/'e/e/a').glob('*.smali'):
   t=u.alias(f.read_text(),PA,LA) if gr=='presentation' and successor else normalize(f.read_text(),gr,u);n=re.search(r'^\.class (?:.* )?Le/e/a/(.*);$',t,re.M)[1];need(n not in out,'one normalized owner');out[n]=(f,t)
  return out
 result={}
 for gr,plan in PLAN.items():
  gg,oo=inventory(roots[gr],gr),inventory(previous[gr],gr,False)
  need(set(gg)==set(oo),'existing generated class inventory '+gr)
  for n,(f,t) in gg.items():
   before=oo[n][1];am,gm=map(v.methods,(before,t))
   if n=='PlaybackPresentation':
    # Prior proof-only callback factory now naturally occurs in actual update.
    oldshell='fullscreenClick(Landroid/app/Activity;Landroid/view/View;)Landroid/view/View$OnClickListener;'
    need(oldshell in am and oldshell not in gm,'remove only obsolete proof shell');am.pop(oldshell)
   need(set(am)<=set(gm),'prior source method inventory')
   allowed=set(plan.get(n,{}));need((set(gm)-set(am))|{k for k in am if v.nd(am[k])!=v.nd(gm[k])}<=allowed,'preservation of every prior generated body '+n)
   need(v.nd(before.split('.method ',1)[0])==v.nd(t.split('.method ',1)[0]),'predecessor header '+n)
  owners={}
  for n,methods in plan.items():
   f,t=gg[n];a=(A/(n+'.smali')).read_text();am,gm=map(v.methods,(a,t));proved=set(prior.get('Le/e/a/'+n+';',[]));need(not proved&set(methods),'prior scope nonoverlap')
   rr={}
   for k,mode in methods.items():
    aa,bb=am[k],gm[k]
    if mode=='nested-presentation-debug':
     need(presentation_debug is not None,'real debug portrait source generation')
     dg=inventory(presentation_debug,gr);bb=v.methods(dg[n][1])[k];proof=list(e.compare(aa,bb,max_branches=35,nested=True))
     # This naturally generated live adapter must have exact retained ABI,
     # capture fields and constructor/onClick bodies in the debug artifact.
     alias='PlaybackPresentation$$ExternalSyntheticLambda0';da=(A/(alias+'.smali')).read_text();dt=dg[alias][1]
     debug_meta='''# annotations
.annotation runtime Lcom/android/tools/r8/annotations/LambdaMethod;
    holder = "Le/e/a/PlaybackPresentation;"
    method = "lambda$2"
    proto = "(Landroid/app/Activity;Landroid/view/View;Landroid/view/View;)V"
.end annotation
'''
     # Extra D8 debug-only provenance metadata documents the exact
     # compile target; not shipped. All actual class/member ABI preserved.
     need(dt.count(debug_meta)==1,'one exact D8 debug lambda annotation')
     dt=dt.replace(debug_meta,'',1)
     dam,dgm=map(v.methods,(da,dt));need(set(dam)==set(dgm) and v.nd(da.split('.method ',1)[0])==v.nd(dt.split('.method ',1)[0]),'debug adapter metadata')
     for key in dam:
      ar,br=[c.as_static(x,'Le/e/a/'+alias+';') for x in (dam[key],dgm[key])]
      need(e.compare(ar,br,max_branches=35,nested=True)[0]>0,'debug actual callback capture/effects')
    elif mode=='nested-debug':bb=v.methods(inventory(debug,gr)[n][1])[k];proof=list(e.compare(aa,bb,max_branches=35,nested=True))
    elif mode=='exact':need(v.nd(aa)==v.nd(bb),'exact nondebug');proof=[1,0]
    elif mode=='touch-selector':proof=touch(q,b5,aa,bb)
    elif mode=='loop-array':proof=attach(q,b5,aa,bb)
    elif mode=='typed-boolean':proof=apply(q,b5,aa,bb)
    else:raise ValueError(mode)
    rr[k]={'actual_sha256':sha(aa),'generated_sha256':sha(bb),'mode':mode,'proof':proof}
   unfinished=sorted(set(am)-proved-set(methods))
   if not unfinished:
    ah,gh=a.split('.method ',1)[0],t.split('.method ',1)[0]
    if n=='PlaybackPresentation':
     # MemberClasses is unordered as an ownership set. Preserve actual raw
     # annotation; compiler source declaration order differs only here.
     genpair='        Le/e/a/PlaybackPresentation$PortraitMode;,\n        Le/e/a/PlaybackPresentation$RankingButton;'
     oldpair='        Le/e/a/PlaybackPresentation$RankingButton;,\n        Le/e/a/PlaybackPresentation$PortraitMode;'
     need(gh.count(genpair)==1 and ah.count(oldpair)==1,'exact member-class pair')
     gh=gh.replace(genpair,oldpair,1)
    need(set(am)==set(gm) and v.nd(ah)==v.nd(gh),'complete actual class metadata/ABI '+n)
   owners[n]={'actual_sha256':sha(a),'generated_sha256':sha(f),'actual_count':len(am),'complete':not unfinished,'methods':rr,'prior_methods':sorted(proved),'unproven':unfinished}
  result[gr]={'generated':{f.relative_to(Path(roots[gr])).as_posix():sha(f) for f,t in gg.values()},'owners':owners}
 result['debug_icons']={f.relative_to(Path(debug)).as_posix():sha(f) for f,t in inventory(debug,'icons').values()}
 result['debug_presentation']={f.relative_to(Path(presentation_debug)).as_posix():sha(f) for f,t in inventory(presentation_debug,'presentation').values()}
 if lock is not None:need(lock==result,'exact current proof pins')
 print('PASS 6 selected current playback methods; prior complete generated bodies preserved; Icon.draw residual',flush=True)
 return result
if __name__=='__main__':
 rev,actual,presentation,icons,debug,presdebug,oldpres,oldicons,out=map(Path,sys.argv[1:])
 result=verify(rev,actual,{'presentation':presentation,'icons':icons},debug,{'presentation':oldpres,'icons':oldicons},presentation_debug=presdebug)
 out.write_text(json.dumps(result,indent=2,sort_keys=True)+'\n')
