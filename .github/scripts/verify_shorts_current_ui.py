"""Verify actual extraction from the reviewed new Java source, no extra build."""
import csv,hashlib,json,subprocess,tempfile
from pathlib import Path
from zipfile import ZipFile

SOURCE='porting/source-ownership/fragments/batch8-cards/java/e/e/a/ShortsBrowser.java'
# Independently measured via the Java compiler AST at the source manifest SHA.
POSITIONS={(35,86),(36,86),(37,84),(80,43),(88,55),(152,45),(153,36),(154,32),(201,45)}

def need(ok,msg):
    if not ok:raise ValueError(msg)

def source(root,db,manifest):
    spec=json.loads(manifest.read_text())
    path=root/SOURCE
    need(path.is_file() and path.resolve()==path and spec['source']['path']==SOURCE and len(spec['full_definitions'])==11 and len(spec['outer_methods'])==14,
         'unexpected factory source ownership')
    raw=path.read_bytes();need(hashlib.sha256(raw).hexdigest()==spec['source']['sha256'],'factory source SHA drift')
    with ZipFile(db/'src.zip') as z:
        members=[n for n in z.namelist() if n==SOURCE or n.endswith('/'+SOURCE)]
        need(len(members)==1 and z.read(members[0])==raw,'missing/ambiguous/mismatched CodeQL factory source')
    return raw.decode('utf-8')

def validate(rows,raw):
    lines=raw.splitlines();seen=set()
    for row in rows:
        need(len(row)==5 and row[0]==SOURCE,'unexpected factory LambdaExpr query row')
        l,c,end_l,end_c=map(int,row[1:])
        need((l,c) in POSITIONS and (l,c) not in seen and l<=end_l<=len(lines) and
             1<=end_c<=len(lines[end_l-1]) and (l,c)<=(end_l,end_c),'invalid factory LambdaExpr source position')
        seen.add((l,c))
    need(seen==POSITIONS,'missing unique typed callback lambda extraction')
    return len(seen)

def verify(root,cli,db,manifest):
    root=root.resolve();raw=source(root,db,manifest)
    query=root/'.github/codeql/kotlin-trace/VerifyShortsCurrentUi.ql'
    with tempfile.TemporaryDirectory() as t:
        bqrs=Path(t)/'factory.bqrs';decoded=Path(t)/'factory.csv'
        subprocess.run([cli,'query','run','--database',db,'--output',bqrs,query],check=True,cwd=root)
        subprocess.run([cli,'bqrs','decode','--format=csv','--output',decoded,bqrs],check=True)
        with decoded.open(newline='',encoding='utf-8') as f:
            rows=list(csv.reader(f))
    need(rows and len(rows[0])==5,'malformed callback factory query output')
    print(f'PASS CodeQL actual {validate(rows[1:],raw)} distinct natural Shorts Card/order lambda positions and manifest SHA archive',flush=True)
