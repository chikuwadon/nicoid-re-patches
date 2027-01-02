import json,hashlib,re,subprocess,sys
from pathlib import Path
H=Path(__file__).resolve().parent;ROOT=H.parents[2]
def sha(p):return hashlib.sha256(p.read_bytes()).hexdigest()
def need(x,m):
 if not x:raise ValueError(m)
def derive():
 d=json.loads((H/'insets-dialogs.json').read_text());parser=H/'Phase5B4UiAst.java'
 raw=subprocess.check_output(['java',str(parser),*[str(ROOT/r['path']) for r in d['sources']]],text=True)
 sources={Path(r['path']).name:{**r,'bodies':[]} for r in d['sources']}
 keys={}
 for n,r in d['owners'].items():
  s=keys.setdefault(n.split('$',1)[0]+'.java',set())
  for k in r['methods']:
   m=k.split('(')[0]
   if m=='<clinit>':continue
   s.add((m,len(re.findall(r'\[*(?:L[^;]+;|[ZBCSIJFD])',k[k.index('(')+1:k.index(')')]))))
 current=None
 for line in raw.splitlines():
  kind,*rs=line.split('\t')
  if kind=='file':current=rs[0];need(current in sources,'exact source')
  elif kind=='method':
   n,a,span=rs
   if (n,int(a)) in keys[current]:
    # Selected explicit or implicit empty constructors / onAttach empty body
    # are separately proved by actual DEX and prior callable gate.
    b=list(map(int,span.split(',')));text=(ROOT/sources[current]['path']).read_text().splitlines()
    if n=='<init>' and current=='NormalVideoInsets.java' and a=='0':continue
    if n=='onViewAttachedToWindow':continue
    sources[current]['bodies'].append({'name':n,'arity':int(a),'body':b})
  else:raise ValueError('unexpected AST '+kind)
 for n,s in sources.items():need(sha(ROOT/s['path'])==s['sha256'],'source SHA');need(len({tuple(b['body']) for b in s['bodies']})==len(s['bodies']),'unique selected body spans')
 need(sum(len(s['bodies']) for s in sources.values())==44,'exact normal inset/dialog body inventory')
 return {'sources':sources,'parser_sha256':sha(parser),'selected_methods':48,'body_count':44,'implicit_or_empty':['NormalVideoInsets.<clinit>','NormalVideoInsets.<init>','NormalVideoInsets$Alignment.onViewAttachedToWindow','UiDialogs.<init>']}
if __name__=='__main__':
 d=derive();p=H/'insets-dialogs-trace.json'
 if '--initialize' in sys.argv:p.write_text(json.dumps(d,sort_keys=True,indent=2)+'\n')
 else:need(d==json.loads(p.read_text()),'pinned actual source body provenance')
