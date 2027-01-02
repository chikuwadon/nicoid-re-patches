"""Trace unchanged integrated owners plus the authoritative glass-only selector."""
import sys
from pathlib import Path
from compose import REV,VERSION,module,prior103,run
from glass_fix import compile
def main(work,android,history,cache,javac):
    trace=module('integrated_current_trace104',REV/'v2.7.3-dev.102/trace_current.py')
    trace.main(work,android,history,cache,javac,successor={'version':VERSION,'owners':prior103.owners()})
    area=work/'related-glass';area.mkdir()
    compile(cache,area,run,javac=javac)
    print('PASS actual current related native-list glass source extraction',flush=True)
if __name__=='__main__':main(*map(Path,sys.argv[1:]))
