"""Use the accepted integrated trace with exact successor current source ownership."""
import sys
from pathlib import Path
from compose import REV,VERSION,module,owners
def main(work,android,history,cache,javac):
    trace=module('integrated_current_trace',REV/'v2.7.3-dev.102/trace_current.py')
    trace.main(work,android,history,cache,javac,successor={'version':VERSION,'owners':owners()})
if __name__=='__main__':main(*map(Path,sys.argv[1:]))
