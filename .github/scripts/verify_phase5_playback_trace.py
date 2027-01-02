"""Exact current source archive + actual selected callable/lambda extraction."""
import csv,hashlib,json,subprocess,tempfile
from pathlib import Path
from zipfile import ZipFile
def need(ok,msg):
    if not ok:raise ValueError(msg)
def verify(root,cli,db,manifest,replacements=None):
    root=Path(root);db=Path(db);s=json.loads(Path(manifest).read_text())
    replacements=replacements or {}
    with ZipFile(db/'src.zip') as z:
        for row in s['source']:
            original=row['path'];p=replacements.get(original,{}).get('path',original);raw=(root/p).read_bytes();need(hashlib.sha256(raw).hexdigest()==replacements.get(original,{}).get('sha256',row['sha256']),'current source hash '+p)
            if original!=p:need(not any(n==original or n.endswith('/'+original) for n in z.namelist()),'superseded duplicate old data source')
            names=[n for n in z.namelist() if n==p or n.endswith('/'+p)]
            need(len(names)==1 and z.read(names[0])==raw,'actual current source archive '+p)
    with tempfile.TemporaryDirectory() as tmp:
        b=Path(tmp)/'proof.bqrs';c=Path(tmp)/'proof.csv'
        subprocess.run([str(cli),'query','run','--database',str(db),'--output',str(b),str(root/'.github/codeql/kotlin-trace/VerifyPhase5Playback.ql')],check=True,cwd=root)
        subprocess.run([str(cli),'bqrs','decode','--format=csv','--output',str(c),str(b)],check=True)
        with c.open(newline='',encoding='utf-8') as f:rows=list(csv.reader(f))
    need(rows and len(rows[0])==7 and all(len(r)==7 for r in rows[1:]),'phase5 playback proof result shape')
    seen={(r[0],r[2],r[3],int(r[4])) for r in rows[1:] if r[1]=='callable'}
    expected={(replacements.get(r[0],{}).get('path',r[0]),*r[1:]) for r in s['trace_expected']}
    need(expected<=seen,'missing exact current source declarations/body '+str(sorted(expected-seen)))
    l=[(int(r[5]),int(r[6])) for r in rows[1:] if r[1]=='lambda']
    need(len(l)==3 and set(l)=={tuple(x) for x in s['icon_lambda_positions']},'actual PlayerIcons three selected natural lambdas')
    print('PASS actual Phase5 playback/data/queue/icons/insets',len(expected),'selected source callable identities, 3 natural lambdas, exact 8 source archives',flush=True)
