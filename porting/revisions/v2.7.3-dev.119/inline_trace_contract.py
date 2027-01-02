"""Derive exact current Inline AST witness from the two manifest-pinned archive paths."""
from pathlib import Path
import hashlib,json,re,subprocess,sys
from collections import Counter
H=Path(__file__).resolve().parent;ROOT=H.parents[2]
def sha(p):return hashlib.sha256(p.read_bytes()).hexdigest()
def need(ok,msg):
 if not ok:raise ValueError(msg)
def derive(d):
 t=d['trace'];parser=H/'InlineNextAst.java'
 need(sha(parser)==t['ast_sha256'],'exact AST parser pin')
 rows=(d['source'],t['historical_dialog_source']);paths=[ROOT/r['path'] for r in rows]
 for path,r in zip(paths,rows):need(sha(path)==r['sha256'],'exact actual archive source pin '+r['path'])
 names=Counter((k.split('(')[0],len(re.findall(r'\[*L[^;]+;|\[*[ZBCSIJFD]',k.split('(')[1].split(')')[0]))) for k in d['methods'] if not k.startswith('<clinit>'))
 actual=Counter();result=[];current=None
 for line in subprocess.check_output(['java',str(parser),*map(str,paths)],text=True).splitlines():
  z=line.split('\t')
  if z[0]=='file':current=z[1];need(current in {p.name for p in paths},'exact source identity');continue
  need(z[0]=='method' and len(z)==7,'actual AST method schema')
  _,owner,n,arity,first,kind,span=z;arity=int(arity)
  if current==paths[0].name:
   if owner=='VideoTabInlineController248':
    if (n,arity) not in names:continue
    actual[n,arity]+=1
   path=rows[0]['path']
  else:
   if owner:continue
   need(n in ('onScrollStateChanged','onScroll'),'only historical listener declarations')
   path=rows[1]['path']
  result.append({'arity':arity,'kind':kind,'name':n,'path':path,'span':list(map(int,span.split(',')))})
 need(actual==names and sum(actual.values())==t['outer_declarations'] and len(result)==t['outer_declarations']+14,'all actual selected AST bodies and historical listener declarations')
 return result
if __name__=='__main__':
 p=H/'inline-final-ownership.json';d=json.loads(p.read_text());rows=derive(d)
 if '--initialize' in sys.argv:
  previous=json.loads((H.parent/'v2.7.3-dev.118/inline-final-ownership.json').read_text())['trace']['declarations'];old=d['trace']['historical_dialog_source']['path']
  a=Counter((r['name'],r['arity'],r['kind']) for r in previous if r['path']!=old);b=Counter((r['name'],r['arity'],r['kind']) for r in rows if r['path']!=old)
  need(not a-b and sum(b.values())-sum(a.values())==len(d['methods'])-204,'all prior selected actual source declarations retained')
  need([r for r in rows if r['path']==old]==[r for r in previous if r['path']==old],'exact original historical declaration spans')
  d['trace']['declarations']=rows;d['trace']['guard_sha256']=sha(Path(__file__));p.write_text(json.dumps(d,sort_keys=True,indent=2)+'\n')
 else:need(d['trace']['guard_sha256']==sha(Path(__file__)) and rows==d['trace']['declarations'],'manifest current AST exact positions')
 print('PASS exact current and historical Inline AST source paths, selected declarations',flush=True)
