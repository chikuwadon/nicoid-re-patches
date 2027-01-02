"""Semantic fail-closed mutations before final proof receipts are compared."""
import sys,json
from pathlib import Path
from verify_inline import *
def test(rev,actual,generated,dialog,public,data):
    p=module('inline_negative_engine',rev/'v2.7.3-dev.114/tests/verify_nicolive.py').engine(rev)
    prior=module('inline_negative_data',rev/'v2.7.3-dev.110/tests/verify_playback_data.py')
    # Change only selected real emitted bodies. These are independent semantic
    # failures, not just altered hashes rejected by manifest checks.
    cases=[
      (D+'$1','onClick(Landroid/content/DialogInterface;I)V','"ask"','"legacy"'),
      (D+'$2','onDismiss(Landroid/content/DialogInterface;)V','if-ne','if-eq'),
      (D+'$3','run()V','->access$23(','->access$21('),
      (D+'$3','run()V','.catch Ljava/lang/RuntimeException;','.catch Ljava/lang/Exception;'),
      (D+'$5','onClick(Landroid/view/View;)V','->position:I','->duration:I'),
      (D+'$6','run()V','->activate(','->wrongActivate('),
      (D+'$Return248','valid()Z','"legacy"','"ask"'),
      (D+'$Return248','run()V','->launchNative248(','->otherNative248('),
      ('UiDialogs$1','onScroll(Landroid/widget/AbsListView;III)V','->access$000(','->access$001('),
    ]
    for n,k,x,y in cases:
        a=(actual/(n+'.smali')).read_text();r=data['owners'][n];g=r['generated_type']
        raw=((dialog if n=='UiDialogs$1' else generated)/(g+'.smali')).read_text();b=alias(raw,g,n)
        aa=p.methods(a)[k];bb=p.methods(b)[k];need(x in bb,'negative instruction exists')
        bad=bb.replace(x,y,1);badwhole=b.replace(bb,bad,1)
        try:prove(p,prior,n,k,aa,bad,a,badwhole)
        except (ValueError,KeyError):continue
        raise ValueError('semantic regression escaped '+n+' '+x)
    # Immutable-capture CSE proof must reject a mutation of the actual
    # constructor field ABI even if method instructions otherwise unchanged.
    n=D+'$3';k='run()V';a=(actual/(n+'.smali')).read_text();b=(generated/(n+'.smali')).read_text()
    try:prove(p,prior,n,k,p.methods(a)[k],p.methods(b)[k],a,b.replace('.field private final synthetic val$p:','.field private synthetic val$p:',1))
    except ValueError:pass
    else:raise ValueError('mutable capture accepted')
    print('PASS 10 independent Inline/return/dialog semantic mutations rejected',flush=True)
if __name__=='__main__':
    rev,actual,generated,dialog,public,manifest=map(Path,sys.argv[1:])
    test(rev,actual,generated,dialog,public,json.loads(manifest.read_text()))
