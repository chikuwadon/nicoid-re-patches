"""Prove actual complete current ModernShorts source extraction from CodeQL DB."""
import csv,hashlib,importlib.util,json,subprocess,tempfile
from pathlib import Path
from zipfile import ZipFile
from verify_shorts_current_ui import validate,need
def verify(root,cli,db,manifest,owner):
    root=Path(root).resolve();manifest=Path(manifest);db=Path(db)
    modspec=importlib.util.spec_from_file_location('modern_complete_trace_input',manifest.with_name('modern_trace_input.py'))
    module=importlib.util.module_from_spec(modspec);modspec.loader.exec_module(module)
    spec,expected=module.contract(root,check_ast=False)
    doc=json.loads(Path(owner).read_text())
    need(spec['original_sha256']==doc['source']['sha256'] and set(spec['classes'])==set(doc['classes']),'complete current source ownership')
    path=spec['source'];raw=(root/path).read_bytes()
    need(raw==expected and hashlib.sha256(raw).hexdigest()==spec['sha256'],'exact derived source SHA')
    with ZipFile(db/'src.zip') as z:
        members=[n for n in z.namelist() if n==path or n.endswith('/'+path)]
        need(len(members)==1 and z.read(members[0])==raw,'actual complete trace source archive')
    query=root/'.github/codeql/kotlin-trace/VerifyModernCompleteProjection.ql'
    with tempfile.TemporaryDirectory() as tmp:
        b=Path(tmp)/'proof.bqrs';c=Path(tmp)/'proof.csv'
        subprocess.run([str(cli),'query','run','--database',str(db),'--output',str(b),str(query)],check=True,cwd=root)
        subprocess.run([str(cli),'bqrs','decode','--format=csv','--output',str(c),str(b)],check=True)
        with c.open(newline='',encoding='utf-8') as f:rows=list(csv.reader(f))
    need(rows and len(rows[0])==9 and all(len(r)==9 and r[0]==path for r in rows[1:]),'current projection actual DB query result shape')
    result=rows[1:];need(all(r[1] in {'lambda','callable','edge'} for r in result),'unexpected query row kind')
    expected_lambdas={tuple(x) for x in spec['lambda_positions']}
    lambda_rows=[r for r in result if r[1]=='lambda']
    need(len(expected_lambdas)==len(lambda_rows)==35 and all(r[2:5]==['','','-1'] for r in lambda_rows),'exact lambda query shape')
    count=validate([[r[0],*r[5:]] for r in lambda_rows],raw.decode(),path,expected_lambdas)
    expected_alias={r['name']:r for r in spec['callables']};seen={}
    lines=raw.decode().splitlines()
    for r in result:
        if r[1]!='callable':continue
        name,tar,arity=r[2],r[3],int(r[4]);l,c,el,ec=map(int,r[5:])
        need(name in expected_alias and name not in seen and not tar,'actual unique alias extraction')
        expected_row=expected_alias[name];decl=tuple(expected_row['declaration_position']);name_pos=tuple(expected_row['name_position'])
        need(arity==expected_row['arity'] and decl<=(l,c)<=name_pos and (l,c)<=(el,ec) and 1<=l<=el<=len(lines) and 1<=ec<=len(lines[el-1]),'alias callable signature/source declaration location')
        seen[name]=arity
    need(seen=={name:r['arity'] for name,r in expected_alias.items()} and len(seen)==78,'actual complete alias callable coverage')
    expected_edges={r['target']:r for r in spec['edges']};actual_edges={}
    for r in result:
        if r[1]!='edge':continue
        caller,callee,arity=r[2],r[3],int(r[4]);l,c,el,ec=map(int,r[5:])
        need(callee in expected_edges and callee not in actual_edges and (l,c)<=(el,ec) and 1<=l<=el<=len(lines) and 1<=ec<=len(lines[el-1]),'actual unique ABI edge')
        e=expected_edges[callee];need(caller==e['caller'] and arity==e['arity'] and [l,c]==e['position'][:2],'actual ABI forwarder caller/target/arity/source location')
        actual_edges[callee]=e
    need(actual_edges==expected_edges and len(actual_edges)==78,'actual complete ABI wrapper call edge coverage')
    print(f'PASS actual CodeQL DB {len(seen)} unique current source aliases, {count} natural lambdas, {len(actual_edges)} original ABI forwarding edges and exact source archive bytes',flush=True)
