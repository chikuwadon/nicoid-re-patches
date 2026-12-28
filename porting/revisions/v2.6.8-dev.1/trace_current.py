"""Extract actual reviewed Java, keeping the established previous source trace."""
from pathlib import Path
import os,sys
from reproduce import HERE,REV,ROOT,ensure,inputs,compile_sources,run,need,BASE,BYTES
from importlib.util import spec_from_file_location,module_from_spec
def main(work,android,previous,cache,javac):
    work.mkdir(parents=True,exist_ok=False)
    run(sys.executable,'-B',REV/'v2.6.7-dev.4/trace_current.py',work/'accepted',android,previous,cache,javac)
    sys.path.insert(0,str(ROOT/'porting/patcher-compat/ci'))
    import current_build
    parent=current_build.fetch(cache,{'version':'2.6.7','bytes':BYTES,'sha256':BASE})
    cp=ensure(cache,full=False);area=work/'current-abi';area.mkdir()
    roots=inputs(parent,area,cp)
    compile_sources(roots,area,cache,javac=javac)
    print('PASS v2.6.8 production Java compilation trace from verified public ABI',flush=True)
if __name__=='__main__':main(*map(Path,sys.argv[1:]))
