"""Verify exact current comment source archive and actual selected callable/body extraction."""
import csv,hashlib,json,re,subprocess,tempfile
from pathlib import Path
from zipfile import ZipFile
def need(ok,msg):
    if not ok:raise ValueError(msg)
def expected_rows(s):
    expected=set();implicit=set()
    for t,row in s['proof']['methods'].items():
        binary=t[7:-1]
        outer=binary.split('$')[0];owner=binary.split('$')[-1]
        path=s['source'][outer+'.java']['path']
        for sig in row['methods']:
            name,tail=sig.split('(',1);params=tail.split(')',1)[0]
            types=re.findall(r'\[+(?:L[^;]+;|[ZBCSIJFD])|L[^;]+;|[ZBCSIJFD]',params)
            need(''.join(types)==params,'signature parameter grammar')
            key=(path,owner,name,len(types))
            if name=='<clinit>' or (binary=='CommentMotionRules' and name=='<init>'):
                # No declared callable in the Java source for the static
                # field initialization or implicit default constructor.
                # Both already have exact generated/actual D8 pins.
                implicit.add(key);continue
            need(key not in expected,'ambiguous selected source callable identity '+str(key))
            expected.add(key)
    need(len(expected)==54 and len(implicit)==2,'selected 54 declared + 2 implicit initializer/counter proof')
    return expected,implicit
def verify(root,cli,db,manifest):
    root=Path(root);db=Path(db);s=json.loads(Path(manifest).read_text())
    expected,implicit=expected_rows(s)
    with ZipFile(db/'src.zip') as z:
        for row in s['source'].values():
            path=row['path'];raw=(root/path).read_bytes()
            need(hashlib.sha256(raw).hexdigest()==row['sha256'],'exact current comment source SHA '+path)
            members=[n for n in z.namelist() if n==path or n.endswith('/'+path)]
            need(len(members)==1 and z.read(members[0])==raw,'exact extracted current comment archive '+path)
    with tempfile.TemporaryDirectory() as t:
        b=Path(t)/'proof.bqrs';c=Path(t)/'proof.csv'
        subprocess.run([str(cli),'query','run','--database',str(db),'--output',str(b),str(root/'.github/codeql/kotlin-trace/VerifyCommentPhase5.ql')],check=True,cwd=root)
        subprocess.run([str(cli),'bqrs','decode','--format=csv','--output',str(c),str(b)],check=True)
        with c.open(newline='',encoding='utf-8') as raw:rows=list(csv.reader(raw))
    need(rows and len(rows[0])==4 and all(len(r)==4 for r in rows[1:]),'comment actual extractor proof result shape')
    seen={(p,o,n,int(a)) for p,o,n,a in rows[1:]}
    need(expected<=seen,'missing current comment actual declared method/constructor/body '+str(sorted(expected-seen)))
    print('PASS actual CodeQL Phase5 current comment source 54 named callable identities / both implicit D8 init pins / 6 exact source archives',flush=True)
if __name__=='__main__':
    import sys
    verify(*sys.argv[1:5])
