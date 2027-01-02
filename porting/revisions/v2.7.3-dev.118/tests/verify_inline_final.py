"""Current combined Inline source proof; preserve all actual runtime definitions."""
from pathlib import Path
import hashlib,importlib.util,json,re,sys
from verify_inline_state import proof as state
import inline_ui_proof as ui
D='VideoTabInlineController248'
def need(x,m):
 if not x:raise ValueError(m)
def sha(s):return hashlib.sha256(s.encode()).hexdigest()
def digest(p):return hashlib.sha256(Path(p).read_bytes()).hexdigest()
def mod(n,p):
 s=importlib.util.spec_from_file_location(n,p);m=importlib.util.module_from_spec(s);s.loader.exec_module(m);return m
def inspect(rev,actual,release,debug,dialog,public,plan):
 prior=mod('previous_more_inline',rev/'v2.7.3-dev.117/tests/verify_inline_more.py')
 old=json.loads((rev/'v2.7.3-dev.117/inline-more-ownership.json').read_text())
 p=mod('current_inline_engine',rev/'v2.7.3-dev.114/tests/verify_nicolive.py').engine(rev)
 raw=(actual/(D+'.smali')).read_text();a=p.methods(raw)
 texts={m:prior.rename((f/(D+'.smali')).read_text()) for m,f in [('release',release),('debug',debug)]}
 g={m:p.methods(t) for m,t in texts.items()}
 need(len(a)==208 and all(set(t)==set(a) for t in g.values()) and all(p.classabi(raw)==p.classabi(t) for t in texts.values()),'exact outer declaration/member inventory')
 need(len(plan)==204 and set(old['methods'])<=set(plan)<=set(a),'exact 204 selected; no prior proof lost')
 rows={}
 for k,r in plan.items():
  mode=r['generation'];category=r['category'];x,y=a[k],g[mode][k]
  if category=='prior':
   z=prior.proof(p,k,x,y);o=old['methods'][k]
   need((z[0],list(z[1:]),sha(x),mode)==(o['mode'],o['paths'],o['actual_sha256'],o['generation']),'all previous selected proof results')
  elif category=='state':z=state(p,prior,k,x,y)
  elif category=='ui':z=ui.prove(rev,k,x,y,mode)
  else:raise ValueError('unexpected proof group')
  rows[k]={'generation':mode,'category':category,'mode':z[0],'paths':list(z[1:]),'actual_sha256':sha(x),'generated_sha256':sha(y)}
 nested=mod('retained_inline_nested',rev/'v2.7.3-dev.115/tests/verify_inline.py').inspect(rev,actual,release,dialog,public)
 # Exact same nine owner declarations, with old actual raw and selected method
 # proof results retained; generated line positions may shift.
 need(set(nested)==set(old['nested']),'all previous nested owners')
 for k,r in nested.items():need(r['actual_sha256']==old['nested'][k]['actual_sha256'],'retained nested raw')
 workers,worker_bindings=ui.inspect_workers(rev,actual,debug,public)
 direct={};external=set()
 for k in rows:
  for o,t in re.findall(r'(?m)^    invoke-[^ ]+ \{[^}]*\}, Le/e/a/([^;]+);->([^\n]+)$',a[k]):
   f=actual/(o+'.smali');mm=p.methods(f.read_text()) if f.is_file() else {}
   if t in mm:direct[o+'->'+t]=sha(mm[t])
   else:external.add(o+'->'+t)
 return rows,nested,workers,worker_bindings,{'direct':direct,'not_directly_defined_in_helper':sorted(external)},sorted(set(a)-set(rows))
def verify(rev,actual,release,debug,dialog,public,d):
 x=inspect(rev,actual,release,debug,dialog,public,d['methods'])
 need(x==(d['methods'],d['nested'],d['workers'],d['worker_bindings'],d['bindings'],d['unproved']),'exact current combined real proof results')
 print('PASS complete current Inline 204/208 selected; 36 new; retained two workers with exact historical EnclosingMethod metadata; four unproved',flush=True)
