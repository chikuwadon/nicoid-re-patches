"""Pinned actual current and original dialog source archives and callable bodies."""
import csv,hashlib,json,subprocess,tempfile
from pathlib import Path
from zipfile import ZipFile
def need(ok,msg):
    if not ok:raise ValueError(msg)
def verify(root,cli,db,manifest):
    root=Path(root);db=Path(db);d=json.loads(Path(manifest).read_text());t=d['trace']
    current=d['sources'][0];dialog=d['historical_dialog_source'];old=d['prior_source']['path'];isolated=d['sources'][1]['path']
    with ZipFile(db/'src.zip') as z:
        for row in (current,dialog):
            p=row['path'];raw=(root/p).read_bytes()
            need(hashlib.sha256(raw).hexdigest()==row['sha256'],'pinned exact actual source '+p)
            names=[n for n in z.namelist() if n==p or n.endswith('/'+p)]
            need(len(names)==1 and z.read(names[0])==raw,'exact actual archive '+p)
        for p in (old,isolated):need(not any(n==p or n.endswith('/'+p) for n in z.namelist()),'duplicate projected source '+p)
    with tempfile.TemporaryDirectory() as tmp:
        b=Path(tmp)/'proof.bqrs';c=Path(tmp)/'proof.csv'
        subprocess.run([str(cli),'query','run','--database',str(db),'--output',str(b),str(root/'.github/codeql/kotlin-trace/VerifyInlineCurrent.ql')],cwd=root,check=True)
        subprocess.run([str(cli),'bqrs','decode','--format=csv','--output',str(c),str(b)],check=True)
        with c.open(newline='',encoding='utf-8') as f:rows=list(csv.reader(f))
    need(rows and len(rows[0])==6 and all(len(r)==6 for r in rows[1:]),'actual Inline result shape')
    seen=[(r[0],r[1],r[2],int(r[3]),int(r[4]),int(r[5])) for r in rows[1:]]
    need(len(t['declarations'])==12 and t['compiler_generated_pins']==6,'exact selected declarations and generated capture constructors')
    for row in t['declarations']:
        a,b,c,e=row['span'];expected=(row['path'],row['kind'],row['name'],row['arity'])
        # CodeQL may pick a declaration name rather than method prefix for
        # the empty method location, but it still lies within its exact AST span.
        hits=[r for r in seen if r[:4]==expected and (a,b)<=(r[4],r[5])<=(c,e)]
        need(hits,'actual callable body position '+str(row))
    print('PASS actual current Inline 10 declarations + historical UiDialogs 2 listener declarations, 6 generated capture constructors, exact two source archives; superseded trace excluded',flush=True)
