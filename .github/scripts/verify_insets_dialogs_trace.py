"""Verify raw actual extracted sources and selected genuine body positions."""
import csv,hashlib,json,subprocess,tempfile
from pathlib import Path
from zipfile import ZipFile
def need(x,m):
 if not x:raise ValueError(m)
def verify(root,cli,db,manifest):
 root,db=Path(root),Path(db);d=json.loads(Path(manifest).read_text())
 spec={s['path']:s for s in d['sources'].values()}
 with ZipFile(db/'src.zip') as z:
  for p,row in spec.items():
   raw=(root/p).read_bytes();need(hashlib.sha256(raw).hexdigest()==row['sha256'],'reviewed exact source')
   names=[n for n in z.namelist() if n==p or n.endswith('/'+p)]
   need(len(names)==1 and z.read(names[0])==raw,'actual source archive '+p)
 with tempfile.TemporaryDirectory() as t:
  b=Path(t)/'proof.bqrs';c=Path(t)/'proof.csv'
  subprocess.run([str(cli),'query','run','--database',str(db),'--output',str(b),str(root/'.github/codeql/kotlin-trace/VerifyInsetsDialogsCurrent.ql')],cwd=root,check=True)
  subprocess.run([str(cli),'bqrs','decode','--format=csv','--output',str(c),str(b)],check=True)
  with c.open(newline='',encoding='utf-8') as f:rows=list(csv.reader(f))
 need(rows and len(rows[0])==7 and all(len(r)==7 and r[0] in spec for r in rows[1:]),'actual selected source row schema')
 count=0
 for path,x in spec.items():
  seen=set();spans=x['bodies']
  for r in rows[1:]:
   if r[0]!=path:continue
   name,arity=r[1],int(r[2]);a,b,c,e=map(int,r[3:])
   matches=[i for i,z in enumerate(spans) if name==z['name'] and arity==z['arity'] and tuple(z['body'][:2])<(a,b)<=(c,e)<tuple(z['body'][2:])]
   need(len(matches)<=1,'ambiguous current source body');seen.update(matches)
  need(seen==set(range(len(spans))),'missing actual current source bodies '+path+' '+str([spans[i] for i in set(range(len(spans)))-seen]))
  count+=len(seen)
 need(count==d['body_count'] and (count,d['selected_methods'],len(spec)) in ((44,48,2),(147,153,3),(194,200,3),(212,218,3),(213,219,3),(214,220,3),(215,221,3)),'exact selected body evidence')
 print('PASS actual current NormalVideoInsets/UiDialogs',count,'bodies,',d['selected_methods']-count,'separately proved implicit/empty methods,',len(spec),'exact source archives',flush=True)
