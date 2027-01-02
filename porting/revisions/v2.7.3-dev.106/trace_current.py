"""Actual current source extraction, one merged Selection and one merged Shorts source."""
import sys
from pathlib import Path
from compose import ROOT,REV,VERSION,module,prior104,prior105,owners,run
def main(work,android,history,cache,javac):
    inherited,seq,stages,oldseq,prior_novel,life,cards,header,allseq,novel=owners()
    trace=module('integrated_current_trace106',REV/'v2.7.3-dev.102/trace_current.py')
    trace.main(work,android,history,cache,javac,successor={'version':VERSION,'owners':(inherited,allseq,novel),
               'combined_shorts_trace':True,'combined_selection_trace':True,'catalog_entry_abi':True})
    area=work/'related-glass';area.mkdir()
    from glass_fix import compile
    compile(cache,area,run,javac=javac)
    abi=work/'mixed/compiler-only.jar'
    life_area=work/'modern-lifecycle';life_area.mkdir()
    life.compile(abi,cache,life_area,run,javac=javac)
    programs={l.owner:work/'runtime-leaves'/str(i)/'program' for i,l in enumerate(allseq.stages)}
    header.compile(abi,cache,work/'selection-current-full',run,programs['Le/e/a/SelectionLogic280;'],javac=javac)
    from shorts_trace_input import compile as combined_compile
    support={k:programs[k] for k in ('Le/e/a/ListLayout279;','Le/e/a/ShortsFlow276;','Le/e/a/ShortsList278;','Le/e/a/ShortsMetadata281;')}
    combined_compile(ROOT,abi,cache,work/'shorts-current-ui',run,support,javac)
    print('PASS actual full SelectionD4/Header and current Shorts source trace, catalog/index/metadata helpers',flush=True)
if __name__=='__main__':main(*map(Path,sys.argv[1:]))
