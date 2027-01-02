"""Exact source declaration/body selection for current dialog and inset proofs."""
import json,hashlib,re,subprocess,sys
from collections import Counter
from pathlib import Path
H=Path(__file__).resolve().parent;ROOT=H.parents[2]
def sha(p):return hashlib.sha256(p.read_bytes()).hexdigest()
def need(x,m):
 if not x:raise ValueError(m)
def derive():
 p=H.parent/'v2.7.3-dev.115';old=json.loads((p/'insets-dialogs.json').read_text());previous=H.parent/'v2.7.3-dev.116';before=json.loads((previous/'dialogs-next-ownership.json').read_text());d=json.loads((H/'dialogs-complete-ownership.json').read_text());parser=H/'Phase5B4UiAst.java'
 sources={Path(r['path']).name:{**r,'bodies':[]} for r in [old['sources'][0],d['source'],next(g['source'] for g in before['groups'] if g['id']=='listener')]}
 owners={**{k:v for k,v in old['owners'].items() if k!='UiDialogs'},'UiDialogs':d,'UiDialogs$0':before['owners']['UiDialogs$0']}
 keys={}
 for n,r in owners.items():
  source=('NormalVideoInsets.java' if n.startswith('NormalVideoInsets') else n+'.java')
  s=keys.setdefault(source,set())
  for k in r['methods']:
   m=k.split('(')[0]
   if m=='<clinit>':continue
   s.add((m,len(re.findall(r'\[*(?:L[^;]+;|[ZBCSIJFD])',k[k.index('(')+1:k.index(')')]))))
 raw=subprocess.check_output(['java',str(parser),*[str(ROOT/r['path']) for r in sources.values()]],text=True)
 current=None
 for line in raw.splitlines():
  kind,*rs=line.split('\t')
  if kind=='file':current=rs[0];need(current in sources,'exact source')
  elif kind=='method':
   n,a,span=rs
   if (n,int(a)) in keys[current]:
    sources[current]['bodies'].append({'name':n,'arity':int(a),'body':list(map(int,span.split(',')))})
  else:raise ValueError('unexpected AST '+kind)
 for n,s in sources.items():need(sha(ROOT/s['path'])==s['sha256'] and len({tuple(b['body']) for b in s['bodies']})==len(s['bodies']),'exact unique source body evidence')
 for name,r in json.loads((H.parent/'v2.7.3-dev.118/dialogs-final-trace.json').read_text())['sources'].items():
  a=Counter((b['name'],b['arity']) for b in r['bodies']);b=Counter((b['name'],b['arity']) for b in sources[name]['bodies']);need(not a-b,'retained earlier body identities '+name)
 count=sum(len(s['bodies']) for s in sources.values());total=sum(len(r['methods']) for r in owners.values())
 need(total==221,'exact current selected method total')
 return {'sources':sources,'parser_sha256':sha(parser),'selected_methods':total,'body_count':count,'implicit_or_empty':['NormalVideoInsets.<clinit>','NormalVideoInsets.<init>','NormalVideoInsets$Alignment.onViewAttachedToWindow','UiDialogs.<init>','UiDialogs.glassSortTouch33','UiDialogs$0.a(int)']}
if __name__=='__main__':
 d=derive();p=H/'dialogs-complete-trace.json'
 if '--initialize' in sys.argv:p.write_text(json.dumps(d,sort_keys=True,indent=2)+'\n');print(d['body_count'],d['selected_methods'],{n:len(r['bodies']) for n,r in d['sources'].items()})
 else:need(d==json.loads(p.read_text()),'pinned actual source body provenance')
