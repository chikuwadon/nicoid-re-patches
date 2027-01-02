"""Actual current source extraction, one merged Selection and one merged Shorts source."""
import sys
from pathlib import Path
from compose import ROOT,REV,VERSION,module,owners,run,prior106
def main(work,android,history,cache,javac):
    approved,surface,catalog=owners()
    inherited,seq,stages,oldseq,prior_novel,life,cards,header,allseq,novel=approved
    trace=module('integrated_current_trace106',REV/'v2.7.3-dev.102/trace_current.py')
    trace.main(work,android,history,cache,javac,successor={'version':VERSION,'owners':(inherited,allseq,novel),
               'combined_shorts_trace':True,'combined_selection_trace':True,'catalog_entry_abi':True,'current_surface_trace':True,'combined_catalog_trace':True})
    area=work/'related-glass';area.mkdir()
    sys.path.insert(0,str(REV/'v2.7.3-dev.104'))
    from glass_fix import compile
    compile(cache,area,run,javac=javac)
    abi=work/'mixed/compiler-only.jar'
    surface.compile(abi,cache,work/'surface-current-full',run,javac=javac)
    life_area=work/'modern-lifecycle';life_area.mkdir()
    life.compile(abi,cache,life_area,run,javac=javac)
    programs={l.owner:work/'runtime-leaves'/str(i)/'program' for i,l in enumerate(allseq.stages)}
    header.compile(abi,cache,work/'selection-current-full',run,programs['Le/e/a/SelectionLogic280;'],javac=javac)
    catalog.trace_compile(abi,cache,work/'catalog-current',run,{k:programs[k] for k in catalog.support},javac)
    combined_compile=module('current_shorts_trace107',REV/'v2.7.3-dev.107/shorts_trace_input.py').compile
    support={k:programs[k] for k in ('Le/e/a/ListLayout279;','Le/e/a/ShortsFlow276;','Le/e/a/ShortsList278;','Le/e/a/ShortsMetadata281;')}
    combined_compile(ROOT,abi,cache,work/'shorts-current-ui',run,support,javac)
    print('PASS actual full SelectionD4/Header and current Shorts source trace, catalog/index/metadata helpers',flush=True)
if __name__=='__main__':main(*map(Path,sys.argv[1:]))
