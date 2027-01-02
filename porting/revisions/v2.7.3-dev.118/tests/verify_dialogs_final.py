"""Current combined dialog source proof; all selected and unproved methods explicitly classified."""
import hashlib,json,sys
from pathlib import Path
from dialogs_own_final import proof as own
from verify_routes_extra import proof as route
def digest(p):return hashlib.sha256(Path(p).read_bytes()).hexdigest()
def sha(s):return hashlib.sha256(s.encode()).hexdigest()
def need(x,m):
 if not x:raise ValueError(m)
def inspect(revs,actual,roots,plan):
 sys.path.insert(0,str(revs/'v2.7.3-dev.117/tests'))
 from verify_dialogs_more import engine,dispatch
 old,m,p=engine(revs);oldbase,oldp=old.engine(revs)
 src=Path(actual)/'UiDialogs.smali';raw=src.read_text();a=p.methods(raw)
 g={mode:p.methods((Path(f)/'UiDialogs.smali').read_text()) for mode,f in roots.items()}
 need(all(p.classabi(raw)==p.classabi((Path(f)/'UiDialogs.smali').read_text()) for f in roots.values()),'exact class/field ABI')
 prior=json.loads((revs/'v2.7.3-dev.117/dialogs-more-ownership.json').read_text())['methods']
 need(len(a)==172 and len(plan)==169 and set(prior)<=set(plan)<=set(a),'all previous 151 methods and 18 current, 3 unproved')
 shells={k for k,v in g['debug26'].items() if 'AssertionError' in v}
 need(not shells&set(plan) and set(g['debug26'])==set(plan)|shells,'exact compiler proof scope, no unproved shell counted')
 rows={}
 for k,r in sorted(plan.items()):
  category=r['category'];mode=r['mode'];x,y=a[k],g[mode][k]
  if category in ('old','own','route','sort'):
   result=dispatch(revs,old,m,p,oldbase,oldp,k,x,y,category)
   need((result[0],result[1],sha(x))==(prior[k]['proof'],prior[k]['paths'],prior[k]['actual_sha256']),'exact prior selected proof result '+k)
  elif category=='own-final':result=own(revs,k,x,y,mode)
  elif category=='route-final':
   result=route(revs,k,x,y)
  else:raise ValueError(category)
  rows[k]={'category':category,'mode':mode,'proof':result[0],'paths':result[1],'actual_sha256':sha(x),'generated_sha256':sha(y)}
 return rows,sorted(shells),sorted(set(a)-set(rows))
def verify(revs,actual,roots,d):
 t=inspect(revs,actual,roots,d['methods'])
 need(t==(d['methods'],d['unproved_shells'],d['unproved']),'exact current complete proof scope/pins')
 print('PASS current UiDialogs 169/172; 18 new and all previous 151 proof methods retained; three unproved',flush=True)
