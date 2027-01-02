import sys
from pathlib import Path
from verify_playback_current import proof,callback,methods,need
G,C,A=map(Path,sys.argv[1:])
def mutation(n,k,old,new,mode):
    x=(A/(n+'.smali')).read_text();y=(G/(n+'.smali')).read_text();a=methods(x)[k];b=methods(y)[k]
    need(old in b,'negative mutation anchor')
    try:proof(n,k,a,b.replace(old,new,1),x,y,mode)
    except (Exception,AssertionError):return
    raise ValueError('negative mutation accepted '+n+' '+k)
mutation('PlaybackTransfer221$2','run()V','0x1d','0x1e','captured-final-read')
mutation('PlaybackTransfer221','portrait(Ljava/lang/Object;)V','nicoid_portrait_restore','wrong_key','effects')
mutation('PlaybackTransfer221','serviceIntent(Landroid/content/Context;Le/e/a/PlaybackTransfer221$Transfer;Z)Landroid/content/Intent;','0x7fffffff','0x7ffffffe','intent-register-layout')
mutation('TabKeepD7','evict(Ljava/util/LinkedHashMap;Ljava/lang/String;)Ljava/lang/String;','Ljava/util/Iterator;->next()Ljava/lang/Object;','Ljava/util/Iterator;->remove()V','evict-loop')
mutation('TabKeepD7','retainLifecycle(Lcom/sauzask/nicoid/NicoidVideoFragment;)Z','isChangingConfigurations()Z','isFinishing()Z','effects')
mutation('PopupReturn244','matches(Landroid/app/Activity;)Z','returnMatches248','otherMatch','effects')
raw=(C/'PopupReturnFactories$0.smali').read_text()
try:callback(raw.replace('lambda$1','lambda$9'),'PopupReturnFactories$0','PopupReturn244$$ExternalSyntheticLambda0','Le/e/a/PopupReturn244;->lambda$1(Le/e/a/PopupReturn244$Pending;Ljava/lang/Object;)V')
except Exception:pass
else:raise ValueError('callback target mutation accepted')
print('PASS seven strict playback current negative mutations')
