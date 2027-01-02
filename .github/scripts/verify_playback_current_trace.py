"""Actual CodeQL source archives, typed continuation lambdas and selected body locations."""
import csv,hashlib,json,subprocess,tempfile
from pathlib import Path
from zipfile import ZipFile
from verify_shorts_current_ui import validate,need
def verify(root,cli,db,manifest):
    root=Path(root);db=Path(db);d=json.loads(Path(manifest).read_text());spec={r['path']:r for r in d['trace']['sources'].values()}
    moved=d.get('natural_popup_bindings_moved',False);need(len(spec)==(3 if moved else 4),'exact current source archives')
    with ZipFile(db/'src.zip') as z:
        if moved:
            old='porting/source-ownership/fragments/phase5-batch3-playback/java/e/e/a/PopupReturnFactories.java';need(not any(n==old or n.endswith('/'+old) for n in z.namelist()),'no duplicate old factory extraction after natural callsite proof')
        for path,r in spec.items():
            raw=(root/path).read_bytes();names=[n for n in z.namelist() if n==path or n.endswith('/'+path)]
            need(hashlib.sha256(raw).hexdigest()==r['sha256'] and len(names)==1 and z.read(names[0])==raw,'actual current archive '+path)
    with tempfile.TemporaryDirectory() as t:
        b=Path(t)/'proof.bqrs';c=Path(t)/'proof.csv'
        subprocess.run([str(cli),'query','run','--database',str(db),'--output',str(b),str(root/'.github/codeql/kotlin-trace/VerifyPlaybackCurrent.ql')],check=True,cwd=root)
        subprocess.run([str(cli),'bqrs','decode','--format=csv','--output',str(c),str(b)],check=True)
        with c.open(newline='',encoding='utf-8') as f:rows=list(csv.reader(f))
    need(rows and len(rows[0])==8 and all(len(r)==8 and r[0] in spec and r[1] in ('lambda','body') for r in rows[1:]),'actual query schema')
    m=l=0
    for path,r in spec.items():
        rs=[z for z in rows[1:] if z[0]==path];lam=[z for z in rs if z[1]=='lambda'];need(len(lam)==len(r['lambdas']) and all(z[2:4]==['','-1'] for z in lam),'exact λ inventory '+path)
        if lam:l+=validate([[z[0],*z[4:]] for z in lam],(root/path).read_text(),path,{tuple(t[:2]) for t in r['lambdas']})
        spans=r['bodies'];seen=set()
        for z in rs:
            if z[1]!='body':continue
            name,arity=z[2],int(z[3]);a,b,c,e=map(int,z[4:])
            match=[i for i,t in enumerate(spans) if name==t['name'] and arity==t['arity'] and tuple(t['body'][:2])<(a,b)<=(c,e)<tuple(t['body'][2:])]
            need(len(match)<=1,'ambiguous selected body trace');seen.update(match)
        need(seen==set(range(len(spans))),'missing current body '+path+' '+str([spans[i] for i in set(range(len(spans)))-seen]));m+=len(seen)
    need(l==2 and m==sum(len(r['bodies']) for r in spec.values()),'exact selected actual body and typed lambda count')
    print('PASS CodeQL actual transfer/popup/tab current source archives',len(spec),'body positions',m,'natural typed continuation λ',l,flush=True)
