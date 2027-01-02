"""Verify actual current source archive and real CodeQL DB AST positions."""
import csv,hashlib,json,subprocess,tempfile
from pathlib import Path
from zipfile import ZipFile
from verify_shorts_current_ui import validate,need

def verify(root,cli,db,manifest):
    root=Path(root);db=Path(db);s=json.loads(Path(manifest).read_text());successor='replaced' in s;spec={x['path']:x for x in (s['sources'] if successor else s['trace']['sources']).values()}
    need(len(spec)==(11 if successor else 7),'exact current queue/Glass/legacy source trace scope')
    with ZipFile(db/'src.zip') as z:
        if successor:
            for old in s['replaced']:need(not any(n==old or n.endswith('/'+old) for n in z.namelist()),'superseded duplicate UI source '+old)
        for path,x in spec.items():
            raw=(root/path).read_bytes();need(hashlib.sha256(raw).hexdigest()==x['sha256'],'reviewed current source SHA')
            members=[n for n in z.namelist() if n==path or n.endswith('/'+path)];need(len(members)==1 and z.read(members[0])==raw,'actual source archive '+path)
    with tempfile.TemporaryDirectory() as tmp:
        b=Path(tmp)/'proof.bqrs';c=Path(tmp)/'proof.csv'
        subprocess.run([str(cli),'query','run','--database',str(db),'--output',str(b),str(root/'.github/codeql/kotlin-trace/VerifyPhase5UiCurrent.ql')],check=True,cwd=root)
        subprocess.run([str(cli),'bqrs','decode','--format=csv','--output',str(c),str(b)],check=True)
        with c.open(newline='',encoding='utf-8') as f:rows=list(csv.reader(f))
    need(rows and len(rows[0])==8 and all(len(r)==8 and r[0] in spec and r[1] in ('lambda','reference','body') for r in rows[1:]),'actual current Java AST extraction row schema')
    l=m=ref=0
    for path,x in spec.items():
        raw=(root/path).read_text();lines=raw.splitlines();rs=[r for r in rows[1:] if r[0]==path];lam=[r for r in rs if r[1]=='lambda'];need(len(lam)==len(x['lambdas']) and all(r[2:4]==['','-1'] for r in lam),'exact lambda scope '+path)
        if lam:l+=validate([[r[0],*r[4:]] for r in lam],raw,path,{tuple(t[:2]) for t in x['lambdas']})
        refs=[r for r in rs if r[1]=='reference'];need(len(refs)==len(x['references']),'exact method reference inventory');need({(r[2],int(r[3]),int(r[4]),int(r[5])) for r in refs}=={(t['name'],0,*t['body'][:2]) for t in x['references']},'actual bound method reference target and position');ref+=len(refs)
        spans=x['bodies'];seen=set()
        for r in rs:
            if r[1]!='body':continue
            name,arity=r[2],int(r[3]);a,b,c,d=map(int,r[4:]);match=[i for i,z in enumerate(spans) if name==z['name'] and arity==z['arity'] and tuple(z['body'][:2])<(a,b)<=(c,d)<tuple(z['body'][2:])]
            need(len(match)<=1,'ambiguous selected body extraction '+path);seen.update(match)
        need(seen==set(range(len(spans))),'missing actual current selected method body(s) '+path+' '+str([spans[i] for i in set(range(len(spans)))-seen]));m+=len(seen)
    need([l,ref,m]==(s['counts'] if successor else [21,1,107]),'exact actual current source proof coverage')
    print('PASS CodeQL actual Phase5 current UI',l,'natural lambdas',ref,'method references',m,'body positions',len(spec),'source archives',flush=True)
