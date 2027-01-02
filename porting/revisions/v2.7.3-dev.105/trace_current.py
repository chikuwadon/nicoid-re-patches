"""Trace the current mixed Java/Kotlin owners and actual proof-only sources."""
import sys
from pathlib import Path
from compose import ROOT,REV,VERSION,module,prior104,owners,support_paths,run
def main(work,android,history,cache,javac):
    inherited,seq,stages,allseq,novel,life,cards=owners()
    trace=module('integrated_current_trace105',REV/'v2.7.3-dev.102/trace_current.py')
    trace.main(work,android,history,cache,javac,successor={'version':VERSION,'owners':(inherited,allseq,novel),'combined_shorts_trace':True})
    area=work/'related-glass';area.mkdir()
    from glass_fix import compile
    compile(cache,area,run,javac=javac)
    abi=work/'mixed/compiler-only.jar'
    life_area=work/'modern-lifecycle';life_area.mkdir()
    life.compile(abi,cache,life_area,run,javac=javac)
    from shorts_trace_input import compile as combined_compile
    combined_compile(ROOT,abi,cache,work/'shorts-current-ui',run,support_paths(work,inherited[2],stages,trace=True,allseq=allseq),javac)
    print('PASS actual current complete lifecycle, Cards/OrderRow and selected Shorts order source trace',flush=True)
if __name__=='__main__':main(*map(Path,sys.argv[1:]))
