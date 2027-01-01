"""Trace one actual source owner per current UI family, preserving earlier audits."""
import sys,tempfile
from pathlib import Path
from reproduce import ROOT,REV,VERSION,BASE,need,run,module,previous,ui_owner

def main(work,android,history,cache,javac):
    work.mkdir(parents=True,exist_ok=False)
    owner=ui_owner()
    ci=module('current_ui_trace',ROOT/'porting/patcher-compat/ci/current_build.py')
    contract,_,_=ci.load(ROOT)
    need(contract['source_owner']==VERSION and contract['public_parent']['sha256']==BASE,
         'wrong authoritative UI trace recipe')
    # v2.7.1 dev.1..7 Java batches now have exactly the current owners checked
    # by JavaFamilies; no other live source is discarded. Earlier audit
    # source sets retain their historical security coverage.
    run(sys.executable,'-B',REV/'v2.6.8-dev.15/trace_current.py',work/'accepted',android,history,cache,javac)
    phase1=module('search_owner',ROOT/'porting/source-ownership/owner.py').load(
        ROOT,ROOT/'porting/canonical/2.7.1',inherited=True)
    compiler=module('search_compiler',REV/'v2.7.1-dev.2/reproduce.py')
    search=work/'search';search.mkdir()
    phase1.compile_search(compiler,cache,search,javac=javac)
    parent=ci.fetch(cache,contract['public_parent'])
    area=work/'mixed';area.mkdir()
    cp=previous.prior.ensure(cache,full=False)
    with tempfile.TemporaryDirectory(dir=work) as t:
        roots=previous.inputs(parent,Path(t),cp);previous.check_inherited_owners(roots)
        mixed,abi,_=previous.compile_sources(roots,area,cache,javac=javac)
        ui=work/'ui';ui.mkdir();classes=owner.compile(abi,cache,ui,run,javac=javac)
    need(mixed==area/'program' and classes==ui/'program','unexpected trace output')
    print('PASS actual current Java UI families, Java bridge, Kotlin parser and CommentSearch; historical audit retained',flush=True)
if __name__=='__main__':main(*map(Path,sys.argv[1:]))
