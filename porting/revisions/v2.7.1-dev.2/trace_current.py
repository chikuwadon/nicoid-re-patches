from pathlib import Path
import sys
import reproduce as compiler
from reproduce import ROOT,REV,run,inputs,compile_sources,compile_search,prior,module
def main(work,android,previous,cache,javac):
    work.mkdir(parents=True,exist_ok=False)
    run(sys.executable,'-B',REV/'v2.7.1-dev.1/trace_current.py',work/'accepted',android,previous,cache,javac)
    ci=module('build_contract',ROOT/'porting/patcher-compat/ci/current_build.py')
    contract,recipe,_=ci.load(ROOT)
    parent=ci.fetch(cache,contract['public_parent'])
    area=work/'current-abi';area.mkdir();cp=prior.ensure(cache,full=False)
    roots=inputs(parent,area,cp)
    compile_sources(roots,cache,area,javac=javac)
    search=work/'search-current';search.mkdir()
    # The immutable 2.7.1 recipe requires declared ownership. A missing
    # declaration must not silently trace the older Java. A future canonical
    # recipe can opt into the same protocol by supplying its own manifest.
    if contract['version']=='2.7.1' or (recipe/'ownership.json').exists():
        selected=module('canonical_source_ownership',ROOT/'porting/source-ownership/owner.py').load(ROOT,recipe)
        selected.compile_search(compiler,cache,search,javac=javac)
    else:
        compile_search(cache,search,javac=javac)
if __name__=='__main__':main(*map(Path,sys.argv[1:]))
