"""Trace the actual pinned Kotlin compiler and authoritative Java bridge first."""
import json,sys,tempfile
from pathlib import Path
from reproduce import ROOT,REV,VERSION,BASE,need,sha,run,module,prior,inputs,compile_sources,check_inherited_owners
def main(work,android,previous,cache,javac):
    work.mkdir(parents=True,exist_ok=False)
    ci=module('canonical_mixed_trace',ROOT/'porting/patcher-compat/ci/current_build.py')
    contract,_,_=ci.load(ROOT)
    need(contract['source_owner']==VERSION and contract['public_parent']['sha256']==BASE,'wrong mixed trace recipe')
    parent=ci.fetch(cache,contract['public_parent'])
    area=work/'mixed';area.mkdir()
    cp=prior.ensure(cache,full=False)
    with tempfile.TemporaryDirectory(dir=work) as t:
        roots=inputs(parent,Path(t),cp);check_inherited_owners(roots)
        classes,_,_=compile_sources(roots,area,cache,javac=javac)
    trace=module('mixed_trace_contract',ROOT/'porting/source-ownership/mixed_trace.py')
    need(classes==area/'program','unexpected trace program output')
    (work/'mixed-trace.json').write_text(json.dumps({'source_owner':VERSION,'classes':sorted(trace.CLASSES)}))
    need(trace.program(ROOT,work)==classes,'mixed trace inventory')
    # Other historical batches must use the newly compiled family, not extract
    # competing superseded ShortsCard274 copies from previous revisions.
    run(sys.executable,'-B',REV/'v2.7.2-dev.1/trace_current.py',work/'accepted',android,previous,cache,javac)
    print('PASS actual current Kotlin source and Java bridge traced; inherited other source batches retained',flush=True)
if __name__=='__main__':main(*map(Path,sys.argv[1:]))
