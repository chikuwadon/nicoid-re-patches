"""Prove actual current source body aliases, lambda and forwarding call locations."""
import csv,hashlib,json,subprocess,tempfile,importlib.util
from pathlib import Path
from zipfile import ZipFile
from verify_shorts_current_ui import validate,need

def verify(root,cli,db,manifest,owner):
    modspec=importlib.util.spec_from_file_location('modern_projection_trace_input',manifest.with_name('modern_trace_input.py'))
    module=importlib.util.module_from_spec(modspec);modspec.loader.exec_module(module)
    spec,expected=module.contract(root)
    doc=json.loads(owner.read_text())
    need(spec['original_source']==doc['source']['path'] and spec['original_sha256']==doc['source']['sha256'] and set(spec['classes'])==set(doc['classes']),'Modern original and derived source ownership')
    positions={tuple(x) for x in spec['lambda_positions']}
    need(len(positions)==len(spec['lambda_positions'])==17,'actual Modern lambda inventory')
    path=spec['source'];raw=(root/path).read_bytes()
    need(raw==expected and hashlib.sha256(raw).hexdigest()==spec['sha256'],'exact derived source SHA')
    with ZipFile(db/'src.zip') as z:
        members=[n for n in z.namelist() if n==path or n.endswith('/'+path)]
        need(len(members)==1 and z.read(members[0])==raw,'Modern actual archive')
    with tempfile.TemporaryDirectory() as t:
        b=Path(t)/'proof.bqrs';c=Path(t)/'proof.csv'
        subprocess.run([cli,'query','run','--database',db,'--output',b,root/'.github/codeql/kotlin-trace/VerifyModernProjection.ql'],check=True,cwd=root)
        subprocess.run([cli,'bqrs','decode','--format=csv','--output',c,b],check=True)
        with c.open(newline='',encoding='utf-8') as f:rows=list(csv.reader(f))
    need(rows and len(rows[0])==6 and all(len(r)==6 and r[0]==path for r in rows[1:]),'Modern proof shape')
    count=validate([[r[0],*r[2:]] for r in rows[1:] if r[1]=='lambda'],raw.decode(),path,positions)
    wrappers={x['name']:(x['line'],x['column']) for x in spec['wrapper_positions']}
    need(set(wrappers)=={'addMenu','cookie'} and len(spec['wrapper_positions'])==2,'wrapper position manifest')
    found={}
    for r in rows[1:]:
        if r[1]=='lambda':continue
        name=r[1];l,c,el,ec=map(int,r[2:])
        need(name in wrappers and name not in found and (l,c)==wrappers[name] and (l,c)<=(el,ec) and el<=len(raw.decode().splitlines()),'actual ABI forwarding call location')
        found[name]=(l,c)
    need(found==wrappers,'actual two ABI wrapper call edges absent')
    print(f'PASS CodeQL actual {count} distinct current ModernShorts natural lambda positions, two real ABI forwarding call edges, and reversible manifest-pinned source archive',flush=True)
