"""Derive the exact current ModernShorts CodeQL source with reviewed callable aliases."""
import hashlib,json,importlib.util
from pathlib import Path
HERE=Path(__file__).resolve().parent
def contract(root:Path):
    from pathlib import Path
    root=Path(root)
    doc=json.loads((HERE/'modern-projection.json').read_text())
    spec=json.loads((HERE/'modern-projection-trace.json').read_text())
    need=lambda ok,msg: (_ for _ in ()).throw(ValueError(msg)) if not ok else None
    need(spec['schema']==2 and spec['original_source']==doc['source']['path'] and spec['original_sha256']==doc['source']['sha256'] and set(spec['classes'])==set(doc['classes']),'Modern original source ownership')
    need(spec['source']=='porting/revisions/v2.7.3-dev.108/trace-java/e/e/a/ModernShorts.java','derived trace scope')
    raw=(root/spec['original_source']).read_bytes()
    need(hashlib.sha256(raw).hexdigest()==spec['original_sha256'],'original actual source SHA')
    p=root/'porting/source-ownership/trace_projection.py'
    need(hashlib.sha256(p.read_bytes()).hexdigest()==spec['projection_sha256'],'trace projection helper SHA')
    modspec=importlib.util.spec_from_file_location('trace_projection_current',p)
    m=importlib.util.module_from_spec(modspec);modspec.loader.exec_module(m)
    need({(r['name'],r['alias']) for r in spec['aliases']}=={('addMenu','nicoidTraceCurrentAddMenu'),('cookie','nicoidTraceCurrentCookie')},'reviewed shared methods')
    out=m.derive(raw,spec['aliases'])
    need(hashlib.sha256(out).hexdigest()==spec['sha256'],'derived exact trace SHA')
    return spec,out
