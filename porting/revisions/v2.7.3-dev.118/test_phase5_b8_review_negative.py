"""Direct reflection/order/loop/compiler-glue semantic mutation rejection."""
import sys,json
from pathlib import Path
from phase5_b8_review_proof import *
def test(root,actual,standard,debug,manifest):
    p7,p6,u,b5=setup(root);d=json.loads(Path(manifest).read_text());A=Path(actual);S=Path(standard);D=Path(debug);n='Review181'
    a=u.v.methods((A/(n+'.smali')).read_text())
    for name,profile,old,new in [
      ('restorePosition','vars','new-array v9, v10, [Ljava/lang/Object;','new-array v9, v5, [Ljava/lang/Object;'),
      ('lambda$6','vars','"id"','"wrongId"'),
      ('bindLike','vars','"likeCount"','"wrongCount"'),
      ('portraitFullscreen','vars','add-int/lit8 v15, v15, 0x1','add-int/lit8 v15, v15, 0x2'),
      ('access$1','standard','Le/e/a/Review181;->bindLike','Le/e/a/Review181;->changedLike')]:
        g=u.v.methods(u.alias(((D if profile=='vars' else S)/(n+'.smali')).read_text(),d['aliases'],{}))
        k=next(k for k in a if k.startswith(name+'('));x,y=a[k],g[k]
        need(y.count(old)==1,'exact negative mutation anchor')
        try:prove(root,p7,p6,u,b5,n,k,x,y.replace(old,new,1))
        except ValueError:pass
        else:raise ValueError('accepted semantic mutation '+name)
        print('PASS reject',name,flush=True)
    # Mutate only the exceptional finally cleanup. Normal execution must
    # not be sufficient to accept the candidate.
    g=u.v.methods(u.alias((D/(n+'.smali')).read_text(),d['aliases'],{}));k=next(k for k in a if k.startswith('seekTouchLegacy('))
    x,y=a[k],g[k]
    old='Landroid/view/MotionEvent;->recycle()V';need(y.count(old)==2,'normal and exceptional cleanup')
    before,after=y.rsplit(old,1);mut=before+'Landroid/view/MotionEvent;->changedRecycle()V'+after
    try:prove(root,p7,p6,u,b5,n,k,x,mut)
    except ValueError:pass
    else:raise ValueError('accepted exceptional finally cleanup mutation')
    print('PASS reject legacy exceptional cleanup',flush=True)
if __name__=='__main__':test(*sys.argv[1:])
