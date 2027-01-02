"""Actual CodeQL DB/source archive validation, no duplicate source compilation."""
import csv,hashlib,json,subprocess,tempfile
from pathlib import Path
from zipfile import ZipFile
from verify_shorts_current_ui import validate,need

def validate_rows(rows,raw,spec):
    path=spec['source'];lines=raw.splitlines();need(all(len(r)==8 and r[0]==path and r[1] in ('lambda','body','constructor') for r in rows),'unexpected actual CodeQL source row')
    lam=[r for r in rows if r[1]=='lambda'];need(len(lam)==40 and all(r[2:4]==['','-1'] for r in lam),'exact 40 CodeQL LambdaExpr shape')
    positions={tuple(x[:2]) for x in spec['lambda_spans']}
    count=validate([[r[0],*r[4:]] for r in lam],raw,path,positions)
    body=[r for r in rows if r[1]=='body'];spans=spec['body_spans'];seen=set()
    for r in body:
        name,arity=r[2],int(r[3]);l,c,el,ec=map(int,r[4:]);need((l,c)<=(el,ec) and 1<=l<=el<=len(lines) and 1<=c<=len(lines[l-1]) and 1<=ec<=len(lines[el-1]),'actual method statement location')
        match=[i for i,s in enumerate(spans) if name==s['name'] and arity==s['arity'] and tuple(s['body'][:2])<(l,c)<=(el,ec)<tuple(s['body'][2:])]
        need(len(match)<=1,'ambiguous actual method body statement')
        seen.update(match)
    need(seen==set(range(len(spans))) and len(seen)==61,'missing actual selected current source method body(s) '+str([spans[i] for i in set(range(len(spans)))-seen]))
    constructors=spec['constructor_spans'];found=set()
    for r in rows:
        if r[1]!='constructor':continue
        need(r[2]=='','constructor query name');arity=int(r[3]);l,c,el,ec=map(int,r[4:]);need((l,c)<=(el,ec) and 1<=l<=el<=len(lines) and 1<=c<=len(lines[l-1]) and 1<=ec<=len(lines[el-1]),'actual constructor statement location')
        match=[i for i,s in enumerate(constructors) if arity==s['arity'] and tuple(s['body'][:2])<(l,c)<=(el,ec)<tuple(s['body'][2:])]
        need(len(match)<=1,'ambiguous constructor source span');found.update(match)
    need(found==set(range(len(constructors))) and len(found)==5,'missing actual constructor source bodies '+str([constructors[i] for i in set(range(len(constructors)))-found]))
    return count,len(seen),len(found)

def verify(root,cli,db,manifest):
    root=Path(root).resolve();db=Path(db);spec=json.loads(Path(manifest).read_text());path=spec['source']
    need(path=='porting/source-ownership/fragments/phase5-batch3-video/java/e/e/a/VideoDetails.java','exact VideoDetails source scope');raw=(root/path).read_bytes()
    need(hashlib.sha256(raw).hexdigest()==spec['source_sha256'],'exact actual current source input SHA')
    with ZipFile(db/'src.zip') as z:
        members=[n for n in z.namelist() if n==path or n.endswith('/'+path)]
        need(len(members)==1 and z.read(members[0])==raw,'actual current CodeQL source archive')
    query=root/'.github/codeql/kotlin-trace/VerifyVideoDetailsComplete.ql'
    with tempfile.TemporaryDirectory() as t:
        b=Path(t)/'proof.bqrs';c=Path(t)/'proof.csv'
        subprocess.run([str(cli),'query','run','--database',str(db),'--output',str(b),str(query)],check=True,cwd=root)
        subprocess.run([str(cli),'bqrs','decode','--format=csv','--output',str(c),str(b)],check=True)
        with c.open(newline='',encoding='utf-8') as f:rows=list(csv.reader(f))
    need(rows and len(rows[0])==8,'actual current CodeQL output shape');l,m,c=validate_rows(rows[1:],raw.decode(),spec)
    print(f'PASS CodeQL actual current VideoDetails source {l} natural lambda positions and {m} selected named + {c} constructor bodies, exact SHA archive',flush=True)
