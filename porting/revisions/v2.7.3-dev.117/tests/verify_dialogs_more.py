"""Exact current cumulative UiDialogs source ownership; no proof definition ships."""
import json,sys,hashlib
from pathlib import Path
from own_dialogs_proof import engine,proof as own,need
import verify_routes as route
from sort_proof import prove as sort
ROUTE_CUSTOM={'glassNative17','anchoredSource263','glassDrawerX31','glassNativeMenu24','glassVisibleList25','glassParent257','glassTopOwner7','glassDrawerInset35','glassBar27'}
def sha(s):return hashlib.sha256(s.encode()).hexdigest()
def digest(p):return hashlib.sha256(Path(p).read_bytes()).hexdigest()
def dispatch(revs,old,m,p,oldbase,oldp,k,a,b,category):
 n=k.split('(')[0]
 if category=='old':return old.proof(oldbase,oldp,'UiDialogs',k,a,b)
 if category=='own':return own(revs,old,m,p,k,a,b)
 if category=='route':return route.proof(oldbase,oldp,'UiDialogs',k,a,b) if n in ROUTE_CUSTOM else old.proof(oldbase,oldp,'UiDialogs',k,a,b)
 if category=='sort':return sort(revs,k,a,b)
 raise ValueError('unreviewed method category')
def verify(revs,actual,roots,plan,lock=None):
 old,m,p=engine(revs);oldbase,oldp=old.engine(revs)
 source=Path(actual)/'UiDialogs.smali';raw=source.read_text();a=p.methods(raw)
 generated={mode:p.methods((Path(r)/'UiDialogs.smali').read_text()) for mode,r in roots.items()}
 full=Path(roots['release26'])/'UiDialogs.smali'
 need(p.classabi(raw)==p.classabi(full.read_text()),'exact current field/class declaration')
 prior=json.loads((revs/'v2.7.3-dev.116/dialogs-next-ownership.json').read_text())['owners']['UiDialogs']['methods']
 need(len(a)==172 and len(plan)==151 and set(prior)<=set(plan)<=set(a),'exact cumulative selected method inventory')
 need(all(plan[k]['category']=='old' and plan[k]['mode']=='release26' for k in prior),'exact 104 prior method ownership')
 shells={k for k,v in generated['release26'].items() if 'AssertionError' in v}
 need(not shells&plan.keys() and set(generated['release26'])==plan.keys()|shells,'all proof compiler methods classified, no unproved body counted')
 for k in shells:need(k in a and a[k].splitlines()[0]==generated['release26'][k].splitlines()[0],'exact compile-only declaration '+k)
 rows={}
 for k,row in sorted(plan.items()):
  mode=row['mode'];category=row['category'];g=generated[mode];need(k in g,'actual selected generated definition')
  x=a[k];y=g[k];selected=dispatch(revs,old,m,p,oldbase,oldp,k,x,y,category)
  rows[k]={'category':category,'mode':mode,'proof':selected[0],'paths':selected[1],'actual_sha256':sha(x),'generated_sha256':sha(y)}
  if category=='old':need(rows[k]['actual_sha256']==prior[k]['actual_sha256'] and selected== (prior[k]['mode'],prior[k]['paths']),'exact predecessor proof result')
  if lock is not None:need(rows[k]==lock[k],'pinned actual method proof '+k)
 need(len(rows)==151,'selected proof cardinality');print('PASS current UiDialogs 151/172 methods; 47 new; 104 prior proofs retained; compiler shells excluded',flush=True)
 return rows,sorted(shells)
