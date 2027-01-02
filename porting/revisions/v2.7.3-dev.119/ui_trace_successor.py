"""Exact union of current predecessor and successor source bodies, no duplicate projections."""
import json,hashlib,subprocess,re,sys
from collections import Counter
from pathlib import Path
H=Path(__file__).resolve().parent;ROOT=H.parents[2]
def need(x,m):
 if not x:raise ValueError(m)
def sha(p):return hashlib.sha256(p.read_bytes()).hexdigest()
def derive():
 old=json.loads((H.parent/'v2.7.3-dev.111/phase5-ui-ownership.json').read_text())
 prior=H.parent/'v2.7.3-dev.114';residual=json.loads((prior/'playback-residual.json').read_text());new=json.loads((prior/'phase5-b4-ui-ownership.json').read_text());nico=json.loads((prior/'nicolive-current.json').read_text());mini=json.loads((H.parent/'v2.7.3-dev.115/mini-next-ownership.json').read_text());page=json.loads((H.parent/'v2.7.3-dev.115/phase5-b5-ui-ownership.json').read_text());current=json.loads((H.parent/'v2.7.3-dev.116/phase5-b6-ui-ownership.json').read_text());seventh=json.loads((H.parent/'v2.7.3-dev.117/phase5-b7-ui-ownership.json').read_text())
 groups=old['groups']+[next(g for g in residual['groups'] if g['id']=='ui'),new,nico,next(g for g in mini['groups'] if g['id']=='presentation')]+[{**g,'sources':[g['source']]} for g in page['groups']]+[{**g,'sources':[g['source']]} for g in current['groups']]+seventh['groups']
 sources={};selected={};replacements={}
 eighth=H.parent/'v2.7.3-dev.118';p8=json.loads((eighth/'playback-remaining-ownership.json').read_text())
 groups += [g for g in p8['groups'] if g['id'] in ('presentation','icons')]
 groups += [{**d,'sources':[d['source']]} for d in (json.loads((eighth/'phase5-b8-mypage-ownership.json').read_text()),json.loads((eighth/'phase5-b8-review-ownership.json').read_text()))]
 groups += [{**g,'sources':[g['source']]} for g in json.loads((eighth/'phase5-b8-playlist-ownership.json').read_text())['groups']]
 groups += json.loads((H/'playback-b9-ownership.json').read_text())['groups']
 for g in groups:
  for r in g['sources']:
   n=Path(r['path']).name
   if n in sources and sources[n]['path']!=r['path']:replacements[sources[n]['path']]=r['path']
   sources[n]={k:r[k] for k in ('path','sha256')}
  for name,row in g['owners'].items():
   n=name.split('$',1)[0]+'.java';keys=selected.setdefault(n,set())
   for k in row['methods']:
    m=k.split('(')[0]
    if m.startswith(('lambda$','access$')) or m=='<clinit>':continue
    keys.add((m,len(re.findall(r'\[*(?:L[^;]+;|[ZBCSIJFD])',k[k.index('(')+1:k.index(')')]))))
 need(len(sources)==11 and len(replacements)==20,'exact successor UI source inventory')
 parser=H/'Phase5B4UiAst.java';raw=subprocess.check_output(['java',str(parser),*[str(ROOT/r['path']) for r in sources.values()]],text=True)
 got={};current=None
 for line in raw.splitlines():
  kind,*r=line.split('\t')
  if kind=='file':
   current=r[0];need(current in sources and current not in got,'actual AST source');got[current]={**sources[current],'lambdas':[],'references':[],'bodies':[]}
  elif kind=='lambda':got[current]['lambdas'].append([int(x) for x in r[0].split(',')])
  elif kind=='reference':got[current]['references'].append({'name':r[0],'body':[int(x) for x in r[1].split(',')]})
  elif kind=='method':
   n,a,b=r;body=[int(x) for x in b.split(',')]
   if (n,int(a)) in selected[current]:
    got[current]['bodies'].append({'name':n,'arity':int(a),'body':body})
  else:raise ValueError('unknown AST row')
 need(set(got)==set(sources),'complete source AST')
 for n,r in got.items():
  need(sha(ROOT/r['path'])==r['sha256'],'current source SHA')
  need(len(r['bodies'])==len({tuple(x['body']) for x in r['bodies']}) and len(r['lambdas'])==len({tuple(x[:2]) for x in r['lambdas']}),'unique actual source spans')
 # All earlier selected method and natural-binding identities are kept; changed
 # source positions derive from the exact updated source whose actual DEX was reproved.
 for n,r in json.loads((H.parent/'v2.7.3-dev.118/ui-trace-successor.json').read_text())['sources'].items():
  q=got[n];a=Counter((x['name'],x['arity']) for x in r['bodies']);b=Counter((x['name'],x['arity']) for x in q['bodies'])
  need(not a-b and len(q['lambdas'])>=len(r['lambdas']) and Counter(x['name'] for x in r['references'])==Counter(x['name'] for x in q['references']),'lost predecessor body/adapter '+n+' '+str(a-b))
 return {'sources':got,'replaced':replacements,'parser_sha256':sha(parser),'trace_only_unproved':[], 'counts':[sum(len(r[k]) for r in got.values()) for k in ('lambdas','references','bodies')]}
if __name__=='__main__':
 d=derive();p=H/'ui-trace-successor.json'
 if '--initialize' in sys.argv:p.write_text(json.dumps(d,sort_keys=True,indent=2)+'\n')
 else:need(d==json.loads(p.read_text()),'actual source archive/AST contract')
 print('PASS current UI trace 11 source archives',d['counts'],flush=True)
