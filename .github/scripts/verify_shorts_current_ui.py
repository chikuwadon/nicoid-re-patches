"""Verify actual extraction from the reviewed new Java source, no extra build."""
import csv,hashlib,json,subprocess,tempfile,importlib.util
from pathlib import Path
from zipfile import ZipFile

SOURCE='porting/revisions/v2.7.3-dev.105/trace-java/e/e/a/ShortsBrowser.java'
# Independently measured via the Java compiler AST at the source manifest SHA.
POSITIONS={(41,86),(42,86),(43,84),(86,43),(94,55),(164,45),(165,36),(166,32),(213,45)}

def need(ok,msg):
    if not ok:raise ValueError(msg)

def source(root,db,manifest):
    spec=json.loads(manifest.read_text())
    module_spec=importlib.util.spec_from_file_location('combined_shorts_trace_input',manifest.with_name('shorts_trace_input.py'))
    module=importlib.util.module_from_spec(module_spec);module_spec.loader.exec_module(module)
    lock,expected=module.contract(root)
    need(lock==spec and {tuple(v) for v in spec['lambda_positions']}==POSITIONS,'combined source manifest/AST drift')
    path=root/SOURCE
    need(path.is_file() and path.resolve()==path and spec['source']==SOURCE,'unexpected combined source ownership')
    raw=path.read_bytes();need(raw==expected and hashlib.sha256(raw).hexdigest()==spec['sha256'],'combined source SHA drift')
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
