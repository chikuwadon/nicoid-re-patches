"""Deliberate current callback/loop/owner mutations must be rejected."""
import json,re,sys
from pathlib import Path
from verify_mini_background import engines,mcomp,aliases,verify,need
A,G,rev,manifest=map(Path,sys.argv[1:]);d=json.loads(manifest.read_text());c,v,ui=engines(rev)
def fail(fn,label):
    try:fn()
    except (ValueError,AssertionError,KeyError):print('PASS reject',label,flush=True)
    else:raise AssertionError('accepted mutation '+label)
def check(t,k,old,new):
    a=v.methods((A/(t+'.smali')).read_text())[k];g=v.methods(aliases((G/(t+'.smali')).read_text(),d['active_aliases']))[k]
    need(old in g,'mutation exact anchor '+t+' '+k)
    fail(lambda:mcomp(a,g.replace(old,new,1),t,c,v,ui),t+' '+k+' '+old)
check('MiniSession225','texture(Landroid/view/View;)Landroid/view/TextureView;','add-int/lit8 v0, v0, 0x1','add-int/lit8 v0, v0, 0x2')
check('MiniSession225','textureBacking(Landroid/content/Context;Z)Z','0x8','0x7')
check('MiniSession225$Session$4','run()V','->initialExpansion:F','->startFraction:F')
check('MiniSession225$Session$6','run()V','->backgrounded(','->returned(')
check('MiniSession225$Session$7','run()V','0x3','0x2')
check('DirectBackground235$State$1','run()V','->wantsExpand:Z','->closing:Z')
check('DirectBackground235$State','returnVideo()V','->compatible(','->different(')
check('DirectBackground235','terminated(Ljava/lang/Object;)V','->serviceClosed118(','->different(')
check('MiniSession225$Session','lambda$1$e-e-a-MiniSession225$Session(Landroid/view/View;)V','->startFromControls(','->different(')
t='MiniSession225$Session$$ExternalSyntheticLambda4'
a=v.methods((A/(t+'.smali')).read_text())
k='onTouch(Landroid/view/View;Landroid/view/MotionEvent;)Z'
fail(lambda:mcomp(a[k],a[k].replace('{v0, p1, p2}','{v0, p2, p1}'),t,c,v,ui),'natural adapter receiver/argument order')
print('PASS 10 strict Mini/Direct current callback/loop/repair/alias negatives',flush=True)
