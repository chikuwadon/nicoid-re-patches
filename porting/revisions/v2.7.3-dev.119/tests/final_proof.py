from pathlib import Path
import importlib.util,re
def load(p):
 spec=importlib.util.spec_from_file_location('previous_routes',p);m=importlib.util.module_from_spec(spec);spec.loader.exec_module(m);return m
def engine(R):
 # Same exact prior engine except verified alias/known-constant cut state.
 import types
 path=R/'v2.7.3-dev.109/tests/verify_media.py';s=path.read_text()
 def once(a,b):
  nonlocal s
  if s.count(a)!=1:raise ValueError('cutpoint engine anchor '+a)
  s=s.replace(a,b,1)
 once(r'(\[L[^;]+;)',r'(\[L[^;]+;|\[I)')
 once("check=event(('array-write','aput-object',v,i,item))","check=event(('array-write','aput' if typ=='[I' else 'aput-object',v,i,item))")
 once("for kind in ('Ljava/lang/Exception;','Ljava/lang/Throwable;') if '*' in handlers else ('Ljava/lang/Exception;',):","for kind in sorted(set(t for t,*_ in ac if t!='*')|({'Ljava/lang/Throwable;'} if '*' in handlers else set())) if '*' in handlers else tuple(dict.fromkeys(handlers)):")
 once("elif isinstance(r[1],tuple) and r[1][0]=='length-of':put(r[0],('len',get(r[1][1])))","elif isinstance(r[1],tuple) and r[1][0]=='alias-of':put(r[0],get(r[1][1]))\n                elif isinstance(r[1],tuple) and r[1][0]=='length-of':put(r[0],('len',get(r[1][1])))")
 once("elif isinstance(r[1],tuple) and r[1][0]=='length-of':need(get(r[0])==('len',get(r[1][1])),'cutpoint cached length invariant')","elif isinstance(r[1],tuple) and r[1][0]=='alias-of':need(get(r[0])==get(r[1][1]),'cutpoint exact register alias')\n                    elif isinstance(r[1],tuple) and r[1][0]=='length-of':need(get(r[0])==('len',get(r[1][1])),'cutpoint cached length invariant')")
 once("else:values.append(get(r))","else:values.append(known.get(get(r),get(r)))")
 m=types.ModuleType('current_dialogs_engine');exec(compile(s,str(path),'exec'),m.__dict__);return m
def proof(R,k,a,b):
 m=engine(R)
 n=k.split('(')[0]
 if n=='glassDrawerDraw31':
  return list(m.compare(a,b,max_branches=40,nested=True))
 elif n=='glassTabInset33':
  ca={':goto_103':('select',['v12','p1','v1',('p2',('alias-of','v1')),'v2','v3','v5','v10','v6','v0',('v4',0x7e024854),('v7',1),('v8',0),('v9',0)]),
      ':cond_150':('reserve',['p1','p2','v2','v3','v5','v10','v6','v0','v14','v15',('v4',0x7e024854),('v16',1),('v8',0),('v9',0),('v11',4),('v13',2)]),
      ':cond_19c':('padding',['v2','v3','v5','v10','v6','v0','v14','v15','p3',('v4',0x7e024854),('v16',1),('v8',0),('v9',0),('v11',4),('v13',2)])}
  cb={':goto_f3':('select',['v0','v1','v2','v3','v7','v9','v12','v10','v13',('v8',0x7e024854),('v4',1),('v11',0),('v11',0)]),
      ':cond_142':('reserve',['v1','v2','v3','v7','v9','v12','v10','v13','v15','v16',('v8',0x7e024854),('v4',1),('v11',0),('v11',0),('v17',4),('v6',2)]),
      ':cond_186':('padding',['v3','v7','v9','v12','v10','v13','v15','v1','v0',('v8',0x7e024854),('v4',1),('v11',0),('v11',0),('v17',4),('v6',2)])}
  # Under independent cutpoint execution the old zero registers are both
  # initialized explicitly; the new one same register, exact fixed value.
 elif n=='glassSortCopy38':
  # live parent scan + preserved bitmap/installed cleanup state. Both
  # loop entry and backedge are checked, all exit/throw paths compared.
  live=['v0','v1','v2','v3','v4','v6','v7','v8','v12',('v5',0),('v11',5),('p1',4),('v17',0),('v18',1)]
  ca={':goto_1bf':('parents',live)}
  cb={':goto_1be':('parents',live)}
 else:raise ValueError(n)
 results=[]
 for st in [None,*[x[0] for x in ca.values()]]:
  r=m.compare(a,b,max_branches=40,cuts_a=ca,cuts_g=cb,start=st,nested=True);print(n,st,r,flush=True);results.append(r)
 return [sum(x[0] for x in results),sum(x[1] for x in results)]
if __name__=='__main__':
 import sys
 D=Path(__file__).parent;R=Path('/tmp/nre273-p5b3-repo/porting/revisions')
 m=engine(R)
 a=m.methods(Path('/workspace/scratch/0fea9a141dcc/nre273-p5b8-output/checkpoint/phase5-batch8/overlay/after/e/e/a/UiDialogs.smali').read_text())
 b=m.methods((D/'decoded-debug26/e/e/a/UiDialogs.smali').read_text())
 for n in sys.argv[1:]:
  k=next(k for k in a if k.startswith(n+'('))
  try:print('TOTAL',n,proof(R,k,a[k],b[k]),flush=True)
  except Exception as e:print('FAIL',n,type(e).__name__,e,flush=True)
