"""Reject selected semantics and exception mutations."""
def verify(p,prev,last,actual,generated):
 am=p.methods(actual);gm=p.methods(prev.rename(generated))
 mutations=[('leaveD7','->parkD7(Z)Z','->fooD7(Z)Z'),('leaveD7','Ljava/lang/LinkageError;','Ljava/lang/Error;'),('leaveD7','iput-boolean v0, p0','iput-boolean v1, p0'),('park248','const/4 v0, 0x0','const/4 v0, 0x1'),('park248','Ljava/lang/Exception;','Ljava/lang/RuntimeException;'),('quietD7','->pause()V','->start()V')]
 for n,x,y in mutations:
  k=next(k for k in am if k.startswith(n+'('));b=gm[k];assert x in b
  try:last.proof(p,prev,k,am[k],b.replace(x,y,1))
  except (ValueError,AssertionError):continue
  raise AssertionError('accepted mutated '+n)
 print('PASS',len(mutations),'final controller semantic negatives')
if __name__=='__main__':
 from pathlib import Path
 import sys
 W=Path(__file__).parent;sys.path.insert(0,str(W.parent/'nre273-p5b7-inline'));import verify_inline_more as prev;import verify_inline_last as last
 R=Path('/tmp/nre273-p5b3-repo/porting/revisions');p=prev.module('engine',R/'v2.7.3-dev.114/tests/verify_nicolive.py').engine(R)
 A=W.parent/'nre273-p5b8-output/checkpoint/phase5-batch8/overlay/after/e/e/a';D=prev.D;verify(p,prev,last,(A/(D+'.smali')).read_text(),(W/'debug-decoded/e/e/a'/(D+'.smali')).read_text())
