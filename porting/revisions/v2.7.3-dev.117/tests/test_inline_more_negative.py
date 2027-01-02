"""Reject current state, loop, API guard, wide value and exception drifts."""
import sys,json
from pathlib import Path
from verify_inline_more import *
def check(rev,actual,release,debug,data):
    p=module('inline_more_neg',rev/'v2.7.3-dev.114/tests/verify_nicolive.py').engine(rev)
    a=p.methods((actual/(D+'.smali')).read_text());g={k:p.methods(rename((folder/(D+'.smali')).read_text())) for k,folder in [('release',release),('debug',debug)]}
    cases=[
      ('abandonRestore248()V','"nicoid_restore_inline_video248"','"other_restore"','generated'),
      ('activeToken(Landroid/widget/TextView;)Ljava/lang/Object;','->getParent()Landroid/view/ViewParent;','->otherParent()Landroid/view/ViewParent;','generated'),
      ('live()Z','0x13','0x1b','actual'),
      ('livePosition248(Le/e/a/VideoTabInlineController248$Request;)I','0x7fffffff','0x7ffffffe','actual'),
      ('hideInlineChrome(Landroid/app/Activity;Landroid/view/View;Landroid/view/View;)Z','"nicoid-video-tabs"','"wrong-tabs"','generated'),
      ('returnCancelled248(Landroid/app/Activity;Le/e/a/PopupReturn244$Pending;)V','->owner:Ljava/lang/Object;','->wrongOwner:Ljava/lang/Object;','generated'),
      ('detachPlayerControls()V','.catch Ljava/lang/LinkageError;','.catch Ljava/lang/Error;','generated'),
      ('swipeBinding(Le/e/a/MultiTabs227$Host;Le/e/a/SavedTabs227$Tab;ILe/e/a/SavedTabs227$Tab;)Z','->indexOf(','->lastIndexOf(','generated'),
      ('thumbnailOwner319(Landroid/app/Activity;Ljava/lang/Object;Ljava/lang/String;ILandroid/view/View;)Z','0x10','0x11','generated'),
      ('matchingSlot310(Le/e/a/SavedTabs227;Ljava/lang/String;Ljava/lang/String;I)Le/e/a/SavedTabs227$Tab;','add-int/lit8 p1, p1, -0x1','add-int/lit8 p1, p1, -0x2','generated'),
    ]
    for k,old,new,side in cases:
        need(k in data['methods'],'negative selected scope')
        aa=a[k];bb=g[data['methods'][k]['generation']][k]
        if side=='actual':need(old in aa,'old mutation site');aa=aa.replace(old,new,1)
        else:need(old in bb,'generated mutation site '+k);bb=bb.replace(old,new,1)
        try:proof(p,k,aa,bb)
        except (ValueError,KeyError):continue
        raise ValueError('semantic drift escaped '+k+' '+old)
    print('PASS 10 current controller state/loop/API/exception/wide mutations rejected',flush=True)
if __name__=='__main__':
    rev,actual,release,debug,manifest=map(Path,sys.argv[1:])
    check(rev,actual,release,debug,json.loads(manifest.read_text()))
