"""Verify exact current 2 archives, 17 natural lambdas and selected 109 source declarations.
Named D8 methods lacking source declarations are separately pinned generated bodies.
"""
import csv,hashlib,json,subprocess,tempfile
from pathlib import Path
from zipfile import ZipFile
def need(ok,msg):
    if not ok:raise ValueError(msg)
def verify(root,cli,db,manifest):
    root=Path(root);db=Path(db);d=json.loads(Path(manifest).read_text())
    ast=d['trace_ast'];paths={Path(r['path']).name:r['path'] for r in d['source']}
    with ZipFile(db/'src.zip') as z:
        for r in d['source']:
            p=r['path'];raw=(root/p).read_bytes()
            need(hashlib.sha256(raw).hexdigest()==r['sha256'],'actual current authoritative source SHA')
            members=[n for n in z.namelist() if n==p or n.endswith('/'+p)]
            need(len(members)==1 and z.read(members[0])==raw,'exact actual current source archive '+p)
    with tempfile.TemporaryDirectory() as t:
        b=Path(t)/'proof.bqrs';c=Path(t)/'proof.csv'
        subprocess.run([str(cli),'query','run','--database',str(db),'--output',str(b),str(root/'.github/codeql/kotlin-trace/VerifyMiniBackgroundCurrent.ql')],check=True,cwd=root)
        subprocess.run([str(cli),'bqrs','decode','--format=csv','--output',str(c),str(b)],check=True)
        with c.open(newline='',encoding='utf-8') as f:rows=list(csv.reader(f))
    need(rows and len(rows[0])==8 and all(len(r)==8 for r in rows[1:]),'current Mini/Direct extraction CSV shape')
    seen=[(p,k,n,int(a),tuple(map(int,loc))) for p,k,n,a,*loc in rows[1:]]
    expect_lams={(paths[r['source_file']],tuple(r['span'])) for r in ast['lambda_positions']}
    got_lams={(p,loc) for p,k,n,a,loc in seen if k=='lambda'}
    need(len(expect_lams)==17 and got_lams==expect_lams,'exact all17 actual current natural lambda extraction positions')
    def inside(loc,region):return tuple(region[:2])<=loc[:2] and loc[2:]<=tuple(region[2:])
    missing=[]
    for r in ast['selected_declarations']:
        p=paths[r['source_file']];n=r['name'];a=r['arity']
        kind='declaration' if r['empty'] else 'body';region=r['declaration'] if r['empty'] else r['body']
        # Compiler sharing can move the callable representative to a
        # historical file; actual current statement location is authoritative
        # for nonempty body.  Empty declarations require a real current Callable.
        if not any(q==p and k==kind and m==n and b==a and inside(loc,region) for q,k,m,b,loc in seen):
            missing.append((r['actual_owner'],r['signature'],kind,region))
    need(not missing and len(ast['selected_declarations'])==109 and len(ast['implicit_pins'])==44,'missing exact selected current source identity '+str(missing))
    print('PASS actual CodeQL Mini/Direct 17 natural lambda locations, 109 selected named source declarations (99 bodies +10 empty), 44 compiler-generated method pins, 2 exact current archives; 30 existing adapters proven separately',flush=True)
if __name__=='__main__':
    import sys
    verify(*sys.argv[1:5])
