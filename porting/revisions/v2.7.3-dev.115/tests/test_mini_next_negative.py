"""Mutations on actual generated D8 bodies must be rejected by the semantic proof."""
from pathlib import Path
import json,sys
from verify_mini_next import context,proof,need,THROWS
CASES=[('MiniSession225','minimize(Ljava/lang/Object;)Z','->floating(Landroid/content/Context;)Z','->notFloating(Landroid/content/Context;)Z'),('MiniSession225$Session','close(Z)V','->schedule(Ljava/lang/Object;Z)V','->cancel(Ljava/lang/Object;Z)V'),('MiniSession225$Session','touch(Landroid/view/MotionEvent;)Z','->getRawX()F','->getRawY()F'),('DirectBackground235','adoptWithoutHost236(Landroid/app/Service;Landroid/view/View;)V',THROWS,THROWS.replace('Ljava/lang/Exception;','Ljava/lang/Throwable;')),('DirectBackground235','adoptWithoutHost236(Landroid/app/Service;Landroid/view/View;)V','->setReleaseOnDetachFromWindow(Z)V','->setReleaseOnDetachFromWindowWrong(Z)V'),('DirectBackground235','adoptPopup(Ljava/lang/Object;Landroid/view/View;)V','->removeViewImmediate(Landroid/view/View;)V','->removeView(Landroid/view/View;)V'),('DirectBackground235$State','touch(Landroid/view/MotionEvent;)Z','->getRawX()F','->getRawY()F'),('PlaybackPresentation','pictureBounds(Landroid/view/View;Landroid/graphics/Rect;)Z','->fitBounds(Landroid/graphics/Rect;IIIIF)V','->fitBoundsWrong(Landroid/graphics/Rect;IIIIF)V')]
def run(rev,actual,mini_root,presentation_root):
    ctx=context(rev);mini,c,v,u,e=ctx
    prior=json.loads((rev/'v2.7.3-dev.112/mini-background-ownership.json').read_text())
    for n,k,old,new in CASES:
        a=v.methods((actual/'e/e/a'/(n+'.smali')).read_text())[k]
        file=(presentation_root if n=='PlaybackPresentation' else mini_root)/'e/e/a'/(n+'.smali');g=file.read_text()
        if n!='PlaybackPresentation':g=mini.aliases(g,prior['active_aliases'])
        g=v.methods(g)[k];need(old in g,'mutation anchor '+n+' '+k)
        baseline=proof(n,k,a,g,ctx)
        try:
            got=proof(n,k,a,g.replace(old,new,1),ctx)
        except (AssertionError,ValueError):continue
        need(got!=baseline,'semantic mutation accepted '+n+' '+k)
    print('PASS rejected',len(CASES),'actual generated D8 method mutations (rollback/metadata/call/gesture/bounds)',flush=True)
if __name__=='__main__':run(*map(Path,sys.argv[1:]))
