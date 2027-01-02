"""Selected semantic negative checks, independent of generated SHA pins."""
import sys
from pathlib import Path
from verify_playback_b9 import context,engine9,touch,apply,attach,PLAN,need
rev,actual,presentation,icons,debug,presdebug=map(Path,sys.argv[1:])
ctx,u6,b5,normalize=context(rev);mi,c,v,u,e=ctx;q=engine9(u6)
def pair(group,n,k,dir):
 a=(actual/'e/e/a'/(n+'.smali')).read_text()
 raw=(dir/'e/e/a'/(n+'.smali')).read_text()
 if group=='presentation':
  PA={'PlaybackPresentation$0':'PlaybackPresentation$$ExternalSyntheticLambda0','PlaybackPresentation$1':'PlaybackPresentation$$ExternalSyntheticLambda1','PlaybackPresentation$2':'PlaybackPresentation$$ExternalSyntheticLambda2'}
  LA={'lambda$0':'lambda$shortsHeader$0','lambda$1':'lambda$shortsRanking$1','lambda$2':'lambda$update$2'}
  b=u.alias(raw,PA,LA)
 else:b=normalize(raw,group,u)
 return v.methods(a)[k],v.methods(b)[k]
def fail(fn,a,b,old,new):
 need(b.count(old)>0,'negative anchor')
 try:fn(a,b.replace(old,new,1))
 except (ValueError,AssertionError):return
 raise AssertionError('negative accepted')
for gr,n,k,fn,dir,old,new in [
 ('presentation','PlaybackPresentation','touch(Landroid/app/Activity;Landroid/view/MotionEvent;)Z',lambda a,b:touch(q,b5,a,b),presentation,'const/4 p0, 0x5','const/4 p0, 0x4'),
 ('icons','PlayerIcons','attach(Landroid/view/View;)V',lambda a,b:attach(q,b5,a,b),icons,'->feedback(Landroid/view/View;)V','->missing(Landroid/view/View;)V'),
 ('icons','PlayerIcons','apply(Landroid/view/View;Ljava/lang/String;Z)V',lambda a,b:apply(q,b5,a,b),icons,'->ripple(Landroid/view/View;Landroid/graphics/drawable/Drawable;)','->wrong(Landroid/view/View;Landroid/graphics/drawable/Drawable;)'),
 ('presentation','PlaybackPresentation','update(Ljava/lang/Object;Landroid/app/Activity;Landroid/view/View;)V',lambda a,b:e.compare(a,b,max_branches=35,nested=True),presdebug,'"setMeasureBasedOnAspectRatioEnabled"','"wrongMethod"'),
 ('icons','PlayerIcons','lambda$2(Landroid/view/View;Landroid/view/View;)V',lambda a,b:e.compare(a,b,max_branches=35,nested=True),debug,'const-string v4, "f0"','const-string v4, "f1"'),
]:
 a,b=pair(gr,n,k,dir);fail(fn,a,b,old,new)
print('PASS 5 independently rejected selector/attach/boolean/portrait-reflection/toggle-reflection semantic mutations')
