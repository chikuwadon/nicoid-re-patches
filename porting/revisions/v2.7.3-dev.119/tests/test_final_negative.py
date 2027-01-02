"""Three targeted mutations each must violate normal/caught effect proof."""
from pathlib import Path
import sys,re
from final_proof import proof,engine
def run(R,A,G):
 m=engine(R);a=m.methods(A.read_text());b=m.methods(G.read_text())
 for name,old,new in [('glassDrawerDraw31','0x7e02484d','0x7e02484e'),('glassTabInset33','->activeList263(','->activeListBAD('),('glassSortCopy38','->glassBox22(','->glassBoxBAD(')]:
  k=next(k for k in a if k.startswith(name+'('));s=b[k];assert old in s
  try:proof(R,k,a[k],s.replace(old,new,1))
  except ValueError:print('REJECT',name,flush=True)
  else:raise AssertionError('negative accepted: '+name)
if __name__=='__main__':run(*(Path(x) for x in sys.argv[1:]))
