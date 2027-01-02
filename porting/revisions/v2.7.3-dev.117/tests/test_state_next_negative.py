from pathlib import Path
import sys
from verify_state_next import load_context
CASES=[('TabKeepD7','ready(Lcom/sauzask/nicoid/NicoidVideoFragment;Ljava/lang/Object;)I','->pendingFailed:Z','->failed:Z'),('TabKeepD7','abort(Ljava/lang/Object;Ljava/lang/Object;)V','->quietD7(Ljava/lang/Object;)V','->otherD7(Ljava/lang/Object;)V'),('TabKeepD7','rebind(Ljava/lang/Object;Ljava/lang/Object;Ljava/lang/Object;)Z','->pendingErrorReg:Ljava/lang/ref/WeakReference;','->pendingReg:Ljava/lang/ref/WeakReference;'),('TabKeepD7','stopped(Landroid/app/Activity;)V','->a0()V','->a1()V'),('PlaybackTransfer221','complete(Le/e/a/PlaybackTransfer221$Transfer;)V','"Playback transfer ready; position, state and speed preserved"','"Playback transfer ready; position, state and speed lost"'),('PlaybackTransfer221','cancel(Le/e/a/PlaybackTransfer221$Transfer;)V','"pause"','"start"'),('PlaybackTransfer221','policy(Ljava/lang/Object;Z)I','"background"','"popup"'),('PopupReturn244','created(Ljava/lang/Object;)V','->returnMatches248(Landroid/app/Activity;Ljava/lang/Object;)Z','->wrongMatch(Landroid/app/Activity;Ljava/lang/Object;)Z'),('PopupReturn244','deliverMetadata(Le/e/a/PopupReturn244$Pending;Ljava/lang/Object;)V','->metadataDelivered:Z','->adopted:Z')]
def run(rev,actual,generated):
 p,ctx=load_context(rev);mi,c,v,u,e=ctx
 for n,k,x,y in CASES:
  a=v.methods((actual/'e/e/a'/(n+'.smali')).read_text())[k];g=v.methods((generated/'e/e/a'/(n+'.smali')).read_text())[k];p.need(x in g,'mutation anchor '+k)
  try:p.proof(n,k,a,g.replace(x,y,1),ctx)
  except (ValueError,AssertionError):continue
  raise ValueError('unrejected actual source change '+k)
 print('PASS 9 actual transfer/popup/tab guard, metadata, callback, literal and exception mutations rejected',flush=True)
if __name__=='__main__':run(*map(Path,sys.argv[1:]))
