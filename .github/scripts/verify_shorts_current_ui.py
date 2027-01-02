"""Verify actual extraction from the reviewed new Java source, no extra build."""
import csv,hashlib,json,subprocess,tempfile,importlib.util
from pathlib import Path
from zipfile import ZipFile

SOURCE='porting/revisions/v2.7.3-dev.105/trace-java/e/e/a/ShortsBrowser.java'
# Independently measured via the Java compiler AST at the source manifest SHA.
POSITIONS={(41,86),(42,86),(43,84),(86,43),(94,55),(164,45),(165,36),(166,32),(213,45)}
SUCCESSOR_SOURCE='porting/revisions/v2.7.3-dev.106/trace-java/e/e/a/ShortsBrowser.java'
SUCCESSOR_POSITIONS={(41,86),(42,86),(43,84),(82,43),(90,55),(160,45),(161,36),(162,32),(209,45)}

CURRENT_SOURCE='porting/revisions/v2.7.3-dev.107/trace-java/e/e/a/ShortsBrowser.java'
CURRENT_POSITIONS={(260, 46), (47, 84), (94, 55), (86, 43), (158, 45), (160, 32), (305, 38), (357, 61), (207, 45), (264, 46), (286, 67), (45, 86), (330, 41), (46, 86), (333, 46), (159, 36)}

def need(ok,msg):
    if not ok:raise ValueError(msg)

def source(root,db,manifest):
    spec=json.loads(manifest.read_text())
    module_spec=importlib.util.spec_from_file_location('combined_shorts_trace_input',manifest.with_name('shorts_trace_input.py'))
    module=importlib.util.module_from_spec(module_spec);module_spec.loader.exec_module(module)
    lock,expected=module.contract(root)
    source_name=spec['source'];positions=POSITIONS if source_name==SOURCE else SUCCESSOR_POSITIONS if source_name==SUCCESSOR_SOURCE else CURRENT_POSITIONS
    need(source_name in (SOURCE,SUCCESSOR_SOURCE,CURRENT_SOURCE) and lock==spec and {tuple(v) for v in spec['lambda_positions']}==positions,'combined source manifest/AST drift')
    path=root/source_name
    need(path.is_file() and path.resolve()==path,'unexpected combined source ownership')
    raw=path.read_bytes();need(raw==expected and hashlib.sha256(raw).hexdigest()==spec['sha256'],'combined source SHA drift')
    with ZipFile(db/'src.zip') as z:
        members=[n for n in z.namelist() if n==source_name or n.endswith('/'+source_name)]
        need(len(members)==1 and z.read(members[0])==raw,'missing/ambiguous/mismatched CodeQL factory source')
    return raw.decode('utf-8'),source_name,positions

def validate(rows,raw,source_name=SOURCE,positions=POSITIONS):
    lines=raw.splitlines();seen=set()
    for row in rows:
        need(len(row)==5 and row[0]==source_name,'unexpected factory LambdaExpr query row')
        l,c,end_l,end_c=map(int,row[1:])
        need((l,c) in positions and (l,c) not in seen and l<=end_l<=len(lines) and
             1<=end_c<=len(lines[end_l-1]) and (l,c)<=(end_l,end_c),'invalid factory LambdaExpr source position')
        seen.add((l,c))
    need(seen==positions,'missing unique typed callback lambda extraction')
    return len(seen)

def verify(root,cli,db,manifest):
    root=root.resolve();raw,source_name,positions=source(root,db,manifest)
    query=root/'.github/codeql/kotlin-trace/VerifyShortsCurrentUi.ql'
    with tempfile.TemporaryDirectory() as t:
        bqrs=Path(t)/'factory.bqrs';decoded=Path(t)/'factory.csv'
        subprocess.run([cli,'query','run','--database',db,'--output',bqrs,query],check=True,cwd=root)
        subprocess.run([cli,'bqrs','decode','--format=csv','--output',decoded,bqrs],check=True)
        with decoded.open(newline='',encoding='utf-8') as f:
            rows=list(csv.reader(f))
    need(rows and len(rows[0])==5,'malformed callback factory query output')
    print(f'PASS CodeQL actual {validate(rows[1:],raw,source_name,positions)} distinct natural Shorts Card/order lambda positions and manifest SHA archive',flush=True)
