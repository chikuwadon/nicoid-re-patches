"""Reject drift in the actual current drawable's proof operations."""
from pathlib import Path
import sys
from verify_surface import methods,trace,verify,nd,need,METHOD

def check(generated,accepted):
    ga=Path(generated).read_text();aa=Path(accepted).read_text()
    gm=methods(ga);am=methods(aa)
    case=[
        ('change','->invalidate()V','->requestLayout()V'),
        ('source','->pendingInfo312(Landroid/app/Activity;)','->otherPending(Landroid/app/Activity;)'),
        ('source','0x7f0800dd','0x7f0800de'),
        ('source','->getTag(I)','->otherTag(I)'),
        ('swipe','"nicoid-media-overlay"','"nicoid-wrong-overlay"'),
        ('list','cmpl-float','cmpg-float'),
        ('list','0x49742400','0x49742401'),
        ('list','->drawSource(Landroid/view/View;Landroid/graphics/Canvas;)V','->unsafeDraw(Landroid/view/View;Landroid/graphics/Canvas;)V'),
        ('list','.catchall ','.catch Ljava/lang/RuntimeException; '),
        ('list','->restoreToCount(I)V','->save()V'),
        ('draw','Ljava/lang/LinkageError;','Ljava/lang/Exception;'),
        ('stop','->removeOnScrollChangedListener','->addOnScrollChangedListener'),
        ('refresh','->swipeSource:Landroid/view/View;','->src:Landroid/view/View;'),
    ]
    cache={};passed=0
    for name,a,b in case:
        sig=next(k for k in gm if k.rsplit(' ',1)[1].startswith(name+'('))
        old=gm[sig];need(a in old,'mutation anchor absent '+name)
        if sig not in cache:cache[sig]=trace(am[sig])
        try:
            altered=trace(old.replace(a,b,1))
            need(altered==cache[sig],'changed surface effect')
        except ValueError:passed+=1
        else:raise AssertionError('mutation accepted '+name+' '+a)
    # The existing binary field/class metadata and entire method set are
    # checked independently by the actual owner and verify() itself.
    need(passed==len(case),'negative scope')
    print('PASS current SelectionSurface',passed,'negative opcode/exception/geometry/source/listener mutations')
if __name__=='__main__':check(*sys.argv[1:])
