"""Trace all authoritative current source owners; retain separate historical audits."""
import os,sys,tempfile
from pathlib import Path
from reproduce_ui import old,ROOT,REV,HERE,VERSION,need,run
BASE,previous,owners,module=old.base.BASE,old.previous,old.base.owners,old.base.module

def main(work,android,history,cache,javac,*,successor=None):
    work.mkdir(parents=True,exist_ok=False)
    if successor is None:
        ui,groups,leaves,callback,factory,lists=owners()
        version=VERSION
    else:
        source_owners,leaves,_=successor['owners']
        ui,groups,_,callback,factory,lists=source_owners
        version=successor['version']
    ci=module('current_leaf_successor_trace',ROOT/'porting/patcher-compat/ci/current_build.py')
    contract,_,_=ci.load(ROOT)
    need(contract['source_owner']==version and contract['public_parent']['sha256']==BASE,
         'wrong authoritative integrated playback trace recipe')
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
            if successor is not None and successor.get('current_surface_trace') and group.names=={'SelectionSurface263'}:
                need(version in ('2.7.3-dev.107','2.7.3-dev.108','2.7.3-dev.109','2.7.3-dev.110','2.7.3-dev.111','2.7.3-dev.112','2.7.3-dev.113','2.7.3-dev.114','2.7.3-dev.115','2.7.3-dev.116','2.7.3-dev.117','2.7.3-dev.118','2.7.3-dev.119') and set(group.defs)=={'Le/e/a/SelectionSurface263;'},'superseded composite surface trace scope')
                # Old composite owner is still reproduced for historical raw
                # checkpoints, but the current full Java source is traced once.
                continue
            if successor is not None and successor.get('combined_shorts_trace') and group.names=={'ShortsBrowser'}:
                need(version in ('2.7.3-dev.105','2.7.3-dev.106','2.7.3-dev.107','2.7.3-dev.108','2.7.3-dev.109','2.7.3-dev.110','2.7.3-dev.111','2.7.3-dev.112','2.7.3-dev.113','2.7.3-dev.114','2.7.3-dev.115','2.7.3-dev.116','2.7.3-dev.117','2.7.3-dev.118','2.7.3-dev.119') and set(group.defs)=={'Le/e/a/ShortsBrowser$Cards;','Le/e/a/ShortsBrowser$OrderRows;','Le/e/a/ShortsBrowser$1;','Le/e/a/ShortsBrowser$SearchGlyph;'},'unexpected skipped duplicate shell scope')
                # The four owned actual adapter bodies are traced verbatim in
                # one combined compilation with the real Card/OrderRow below
                # the current successor, not the prior compile-only shells.
                continue
            ui_dir=work/('ui-'+str(index));ui_dir.mkdir()
            extra=(media3,) if 'SeriesProgress268' in group.names else ()
            if 'CommentSearchUi268' in group.names:
                group.compile(abi,cache,ui_dir,run,javac=javac,trace_abi=extra,
                              supplemental_reuse=(phase1.source,search_program))
            elif successor is not None and successor.get('combined_selection_trace') and 'SelectionD4' in getattr(group,'names',()):
                need(version in ('2.7.3-dev.106','2.7.3-dev.107','2.7.3-dev.108','2.7.3-dev.109','2.7.3-dev.110','2.7.3-dev.111','2.7.3-dev.112','2.7.3-dev.113','2.7.3-dev.114','2.7.3-dev.115','2.7.3-dev.116','2.7.3-dev.117','2.7.3-dev.118','2.7.3-dev.119') and index==5,'combined Selection trace group mismatch')
                omit=('SelectionD4','CatalogReorder98','PlaylistCatalogD2') if successor.get('combined_catalog_trace') else ('SelectionD4',)
                need(len(omit)==1 or version in ('2.7.3-dev.107','2.7.3-dev.108','2.7.3-dev.109','2.7.3-dev.110','2.7.3-dev.111','2.7.3-dev.112','2.7.3-dev.113','2.7.3-dev.114','2.7.3-dev.115','2.7.3-dev.116','2.7.3-dev.117','2.7.3-dev.118','2.7.3-dev.119'),'combined catalog trace exclusion scope')
                group.compile(abi,cache,ui_dir,run,javac=javac,trace_abi=extra,omit_owners=omit)
            else:group.compile(abi,cache,ui_dir,run,javac=javac,trace_abi=extra)
        pure=work/'runtime-leaves';pure.mkdir()
        for i,stage in enumerate(leaves.stages):
            out=pure/str(i);out.mkdir()
            if successor is not None and successor.get('combined_catalog_trace') and stage.owner=='Le/e/a/CatalogData281;':
                need(version in ('2.7.3-dev.107','2.7.3-dev.108','2.7.3-dev.109','2.7.3-dev.110','2.7.3-dev.111','2.7.3-dev.112','2.7.3-dev.113','2.7.3-dev.114','2.7.3-dev.115','2.7.3-dev.116','2.7.3-dev.117','2.7.3-dev.118','2.7.3-dev.119'),'combined CatalogData trace scope')
                # Real CatalogData and the real current nested Entry are
                # compiled together in the current successor trace.
                continue
            stage_abi=abi
            if successor is not None and successor.get('catalog_entry_abi') and stage.owner=='Le/e/a/CatalogData281;':
                need(version in ('2.7.3-dev.106','2.7.3-dev.107','2.7.3-dev.108','2.7.3-dev.109','2.7.3-dev.110','2.7.3-dev.111','2.7.3-dev.112','2.7.3-dev.113','2.7.3-dev.114','2.7.3-dev.115','2.7.3-dev.116','2.7.3-dev.117','2.7.3-dev.118','2.7.3-dev.119'),'catalog Entry trace scope')
                tool=module('catalog_entry_trace',REV/'v2.7.3-dev.106/entry_abi.py')
                stage_abi=out/'compiler-entry.jar'
                tool.build(abi,work/'ui-5/program/e/e/a/PlaylistCatalogD2$Entry.class',stage_abi,
                           roots['helper'][0]/'e/e/a/PlaylistCatalogD2$Entry.smali')
            stage.compile(cache,out,run,javac=javac,abi=stage_abi)
        fwork=work/'shorts-factory';fwork.mkdir();factory.compile(abi,cache,fwork,run,javac=javac)
        lwork=work/'list-factory';lwork.mkdir();lists.compile(abi,cache,lwork,run,javac=javac)
        playback=work/'playback';playback.mkdir()
        controller=roots['helper'][0]/(old.HELPER+'.smali')
        controller.write_text(old.EDITS[old.HELPER](controller.read_text()))
        playback_abi=previous.prior.make_abi(roots,playback)
        program=playback/'program';program.mkdir()
        run(javac,'--release','8','-g:none','-encoding','UTF-8','-proc:none','-cp',
            os.pathsep.join(map(str,[playback_abi,cache/'deps/api28.jar'])),'-d',program,REV/'v2.7.3-dev.113/java/e/e/a/PlaybackTabReturn.java')
        need({'L'+p.relative_to(program).as_posix()[:-6]+';' for p in program.rglob('*.class')}==old.ADDED,
             'actual playback Java trace program scope')
        print('PASS actual current PlaybackTabReturn and Card Java source trace',flush=True)
    # Callback Java already participates in canonical Gradle helper javac.
    # Its actual lambda expressions are proved separately in the CodeQL DB.
    need(len(callback.defs)==32 and len(factory.defs)==16 and len(lists.defs)==25 and mixed==area/'program','unexpected callback/mixed trace output')
    print('PASS actual current Java UI/series/NG/bookmark/comment/data-fragment/leaf sources, Java bridge, Kotlin parser and CommentSearch; historical audit retained',flush=True)
if __name__=='__main__':main(*map(Path,sys.argv[1:]))
