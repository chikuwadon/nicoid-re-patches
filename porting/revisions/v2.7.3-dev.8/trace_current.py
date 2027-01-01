"""Trace all authoritative current source owners; retain separate historical audits."""
import sys,tempfile
from pathlib import Path
from reproduce import ROOT,REV,VERSION,BASE,need,run,module,previous,owners

def main(work,android,history,cache,javac):
    work.mkdir(parents=True,exist_ok=False)
    ui,groups,leaves,callback,factory,lists=owners()
    ci=module('current_leaf_successor_trace',ROOT/'porting/patcher-compat/ci/current_build.py')
    contract,_,_=ci.load(ROOT)
    need(contract['source_owner']==VERSION and contract['public_parent']['sha256']==BASE,
         'wrong authoritative phase-4 batch 6 trace recipe')
    run(sys.executable,'-B',REV/'v2.6.8-dev.15/trace_current.py',work/'accepted',android,history,cache,javac)
    phase1=module('search_owner',ROOT/'porting/source-ownership/owner.py').load(
        ROOT,ROOT/'porting/canonical/2.7.1',inherited=True)
    compiler=module('search_compiler',REV/'v2.7.1-dev.2/reproduce.py')
    search=work/'search';search.mkdir()
    search_program,_=phase1.compile_search(compiler,cache,search,javac=javac)
    parent=ci.fetch(cache,contract['public_parent'])
    area=work/'mixed';area.mkdir()
    cp=previous.prior.ensure(cache,full=False)
    # Reuse the already verified compile-only Media3 projected ABI from the
    # preceding historical code security trace. Its pinned DEX is unchanged
    # in the actual current public parent, verified explicitly here.
    from zipfile import ZipFile
    import hashlib
    with ZipFile(parent) as z:
        need(hashlib.sha256(z.read('nicoid/helpers-media3.mpe')).hexdigest()==
             '4b4076188aaef2576e20f0a8b69e455656e660e85ea870db6669f204d3d6d1da','current Media3 trace ABI drift')
    media3=work/'accepted/current-abi/media3-compiler-only.jar'
    need(media3.is_file() and media3.resolve()==media3,'missing verified Media3 trace ABI')
    with tempfile.TemporaryDirectory(dir=work) as t:
        roots=previous.inputs(parent,Path(t),cp);previous.check_inherited_owners(roots)
        mixed,abi,_=previous.compile_sources(roots,area,cache,javac=javac)
        for index,group in enumerate([ui,*groups]):
            ui_dir=work/('ui-'+str(index));ui_dir.mkdir()
            extra=(media3,) if 'SeriesProgress268' in group.names else ()
            if 'CommentSearchUi268' in group.names:
                group.compile(abi,cache,ui_dir,run,javac=javac,trace_abi=extra,
                              supplemental_reuse=(phase1.source,search_program))
            else:group.compile(abi,cache,ui_dir,run,javac=javac,trace_abi=extra)
        pure=work/'runtime-leaves';pure.mkdir()
        for i,stage in enumerate(leaves.stages):
            out=pure/str(i);out.mkdir();stage.compile(cache,out,run,javac=javac,abi=abi)
        fwork=work/'shorts-factory';fwork.mkdir();factory.compile(abi,cache,fwork,run,javac=javac)
        lwork=work/'list-factory';lwork.mkdir();lists.compile(abi,cache,lwork,run,javac=javac)
    # Callback Java already participates in canonical Gradle helper javac.
    # Its actual lambda expressions are proved separately in the CodeQL DB.
    need(len(callback.defs)==32 and len(factory.defs)==16 and len(lists.defs)==25 and mixed==area/'program','unexpected callback/mixed trace output')
    print('PASS actual current Java UI/series/NG/bookmark/comment/data-fragment/leaf sources, Java bridge, Kotlin parser and CommentSearch; historical audit retained',flush=True)
if __name__=='__main__':main(*map(Path,sys.argv[1:]))
