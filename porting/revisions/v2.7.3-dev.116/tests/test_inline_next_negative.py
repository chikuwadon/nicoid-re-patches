"""Reject independent representative effect, exception and ABI drift mutations."""
import sys,json,tempfile
from pathlib import Path
from verify_inline_next import *
def check(rev,actual,release,debug,data):
    p=module('inline_next_negative_engine',rev/'v2.7.3-dev.114/tests/verify_nicolive.py').engine(rev)
    a=p.methods((Path(actual)/(D+'.smali')).read_text())
    g={k:p.methods(rename((Path(folder)/(D+'.smali')).read_text())) for k,folder in [('release',release),('debug',debug)]}
    cases=[
      ('explicitPlay248(Ljava/lang/Object;)Z','->explicitOther(','->isPassive('),
      ('explicitPlay248(Ljava/lang/Object;)Z','.catch Ljava/lang/LinkageError;','.catch Ljava/lang/Error;'),
      ('current(Le/e/a/VideoTabInlineController248$Request;)Z','0x40','0x41'),
      ('mountedVideo()Z','->getVisibility()I','->getMeasuredWidth()I'),
      ('allowStart248(Ljava/lang/Object;)Z','->containsKey(','->containsValue('),
      ('returnFinished248(Le/e/a/PopupReturn244$Pending;Ljava/lang/Object;)V','"nicoid_portrait_restore"','"nicoid_other_restore"'),
      ('dispatchNotification248(Landroid/app/Activity;Ljava/lang/Object;)Z','->remove()V','->otherRemove()V'),
      ('listBody(Landroid/widget/LinearLayout;)Landroid/view/View;','"nicoid-video-tabs"','"wrong-tabs"'),
      ('quietPlayer248(Ljava/lang/Object;Z)V','->remove(Ljava/lang/Object;)','->otherRemove(Ljava/lang/Object;)'),
      ('access$13(Le/e/a/VideoTabInlineController248;)Landroid/app/AlertDialog;','->choice:','->wrongChoice:'),
      ('notice(Ljava/lang/String;Ljava/lang/String;Ljava/lang/String;)V','->show()V','->cancel()V'),
      ('saveState248(Landroid/app/Activity;Landroid/os/Bundle;)V','"nicoid_restore_inline_video248"','"other_restore"'),
    ]
    for k,old,new in cases:
        need(k in data['methods'],'negative selected method')
        b=g[data['methods'][k]['generation']][k];need(old in b,'negative mutation site '+k)
        try:proof(p,k,a[k],b.replace(old,new,1))
        except (ValueError,KeyError):continue
        raise ValueError('semantic drift escaped '+k+' '+old)
    print('PASS 12 independent current controller semantic negative mutations rejected',flush=True)
def workers(rev,actual,debug,public):
    debug=Path(debug);cases=[
      (D+'$6','"No active session"','"allow inactive session"'),
      (D+'$6','->currentGeneration314()J','->wrongGeneration314()J'),
      (D+'$6$1','->same314(J)Z','->wrongEpoch(J)Z'),
      (D+'$6$1','"videoId"','"wrongVideoId"'),
    ]
    for n,old,new in cases:
        with tempfile.TemporaryDirectory() as tmp:
            t=Path(tmp)
            for name in (D+'$6',D+'$6$1'):
                f=debug/(name+'.smali');raw=f.read_text()
                if name==n:need(old in raw,'worker negative site');raw=raw.replace(old,new,1)
                (t/f.name).write_text(raw)
            try:inspect_workers(rev,actual,t,public)
            except (ValueError,KeyError):continue
            raise ValueError('worker semantic drift escaped '+n+' '+old)
    print('PASS 4 independent auth-generation and worker callback semantic negative mutations rejected',flush=True)
if __name__=='__main__':
    rev,actual,release,debug,manifest,*public=map(Path,sys.argv[1:])
    check(rev,actual,release,debug,json.loads(manifest.read_text()))
    if public:workers(rev,actual,debug,public[0])
