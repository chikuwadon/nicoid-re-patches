"""Check real CodeQL lambda locations and source archive, not compile-only stubs."""
import csv,hashlib,json,subprocess,tempfile
from pathlib import Path
from zipfile import ZipFile
from verify_shorts_current_ui import validate,need

def verify(root,cli,db,manifest,owner):
    spec=json.loads(manifest.read_text());doc=json.loads(owner.read_text())
    need(spec['schema']==1 and spec['source']==doc['source']['path'] and spec['sha256']==doc['source']['sha256'] and set(spec['classes'])==set(doc['classes']),'Modern projection trace ownership')
    positions={tuple(x) for x in spec['lambda_positions']}
    need(len(positions)==len(spec['lambda_positions'])==17,'actual Modern lambda inventory')
    path=spec['source'];raw=(root/path).read_bytes()
    need(hashlib.sha256(raw).hexdigest()==spec['sha256'],'source pin')
    with ZipFile(db/'src.zip') as z:
        members=[n for n in z.namelist() if n==path or n.endswith('/'+path)]
        need(len(members)==1 and z.read(members[0])==raw,'Modern actual archive')
    with tempfile.TemporaryDirectory() as t:
        b=Path(t)/'proof.bqrs';c=Path(t)/'proof.csv'
        subprocess.run([cli,'query','run','--database',db,'--output',b,root/'.github/codeql/kotlin-trace/VerifyModernProjection.ql'],check=True,cwd=root)
        subprocess.run([cli,'bqrs','decode','--format=csv','--output',c,b],check=True)
        with c.open(newline='',encoding='utf-8') as f:rows=list(csv.reader(f))
    need(rows and len(rows[0])==5,'Modern proof shape')
    count=validate(rows[1:],raw.decode(),path,positions)
    print(f'PASS CodeQL actual {count} distinct current ModernShorts natural lambda positions and manifest-pinned source archive; retained compile-only ABI shells not counted',flush=True)
