"""Actual current source trace contract for the complete verified ModernShorts owner."""
import importlib.util,json,os
from pathlib import Path
HERE=Path(__file__).resolve().parent;ROOT=HERE.parents[2]
sp=importlib.util.spec_from_file_location('modern_complete_trace_projection',HERE/'modern_complete_trace_projection.py')
projection=importlib.util.module_from_spec(sp);sp.loader.exec_module(projection)
need=projection.need
def contract(root=ROOT,*,check_ast=True):
    manifest=root/'porting/revisions/v2.7.3-dev.109/modern-complete-trace.json'
    spec=json.loads(manifest.read_text())
    need(spec['original_source']=='porting/source-ownership/fragments/batch12-modern/java/e/e/a/ModernShorts.java' and spec['source']=='porting/revisions/v2.7.3-dev.109/trace-java/e/e/a/ModernShorts.java','exact trace path scope')
    spec,derived=projection.contract(root/spec['original_source'],manifest,parser=manifest.with_name('ModernCompleteAst.java'),check_ast=check_ast)
    need(len(spec['aliases'])==78 and len(spec['lambda_positions'])==35 and len(spec['edges'])==78 and
         len(spec['classes'])==6 and len({r['alias'] for r in spec['aliases']})==78,'complete trace scope')
    return spec,derived
def verify_ast(source,spec):
    return projection.validate_ast(source,spec,parser=HERE/'ModernCompleteAst.java')
def compile(root,abi,cache,work,runner,support,javac):
    spec,raw=contract(root);src=root/spec['source'];need(not src.exists() and src.resolve()==src,'trace-only source collision')
    src.parent.mkdir(parents=True,exist_ok=True);src.write_bytes(raw)
    verify_ast(src,spec)
    out=work/'program';out.mkdir(parents=True)
    runner(javac,'-source','8','-target','8','-g:lines,source','-encoding','UTF-8','-proc:none',
           '-cp',os.pathsep.join(map(str,[abi,*support,cache/'deps/api28.jar'])),'-d',out,src)
    need({p.relative_to(out).as_posix() for p in out.rglob('*.class')}==set(spec['classes']),'actual complete source class scope')
    print('PASS actual complete ModernShorts reversible 78 declaration aliases/ABI wrappers and 35 natural lambdas, 6 JVM classes',flush=True)
