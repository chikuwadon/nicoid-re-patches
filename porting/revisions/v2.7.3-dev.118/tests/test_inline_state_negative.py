"""Reject semantically meaningful mutations in actual compiler output."""
import sys,json,re
from pathlib import Path
def verify(p,prev,state,actual,generated):
 am=p.methods(actual);gm=p.methods(prev.rename(generated))
 tests=[
 ('acceptReturn248','0x1194','0x1195'),
 ('backPlayback248','"background"','"popup"'),
 ('intent','"isContinuousPlay"','"isOtherPlay"'),
 ('parkD7','->isPassive(','->isPlaying('),
 ('queueRequest248','0x40','0x41'),
 ('restoring248','nicoid_restore_inline_video248','nicoid_restore_inline_video249'),
 ('resume','->prune248()V','->cancel()V'),
 ('resumeFeed257','nicoid_report_dispatched257','nicoid_report_dispatched258'),
 ('resumeReturn248','0x1194','0x1195'),
 ('route','"ask"','"new"'),
 ('select','->leaveD7(ZZ)Z','->leaveD8(ZZ)Z'),
 ('show248','->shown(','->showX('),
 ('transferred248','->finishTransfer248()Z','->backPlayback248()Z'),
 ]
 for name,x,y in tests:
  k=next(k for k in am if k.startswith(name+'('));b=gm[k];assert x in b,(name,x);b=b.replace(x,y,1)
  try:state.proof(p,prev,k,am[k],b)
  except (ValueError,AssertionError):continue
  raise AssertionError('accepted mutated '+name)
 print('PASS',len(tests),'state route semantic negatives')
