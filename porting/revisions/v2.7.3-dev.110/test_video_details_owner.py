"""Targeted negative tests against genuine generated/actual DEX source proof data."""
import copy,json,sys,tempfile
from pathlib import Path
from video_details_owner import *
root,generated,public,final,manifest=map(Path,sys.argv[1:]);spec=json.loads(manifest.read_text());engine=engine_from(root)
def check(name,fn):
    try:fn()
    except (ValueError,AssertionError):print('PASS reject',name)
    else:raise AssertionError('accepted '+name)
for n,old,new in [('VideoDetails$LikeIcon','0x42200000','0x42100000'),('VideoDetails$3','->setContentDescription(Ljava/lang/CharSequence;)V','->setText(Ljava/lang/CharSequence;)V'),('VideoDetails$FollowIcon','->follow(Landroid/view/View;Landroid/graphics/Canvas;Landroid/graphics/Paint;ZZ)V','->wrong(Landroid/view/View;Landroid/graphics/Canvas;Landroid/graphics/Paint;ZZ)V'),('VideoDetails$TagFlow','move p5, p2','move p5, p3'),('VideoDetails$TagFlow','const/4 p2, 0x0','const/4 p2, 0x1')]:
    a=(final/(PKG+n+'.smali')).read_text();g=(generated/(PKG+n+'.smali')).read_text();need(old in g,'fixture anchor');check(n+' '+old,lambda:complete_type(a,g.replace(old,new,1),n,engine))
name='VideoDetails$$ExternalSyntheticLambda0';row=spec['adapters'][name];g=(generated/(PKG+row['generated']+'.smali')).read_text();a=(final/(PKG+name+'.smali')).read_text()
check('SAM metadata wrong target',lambda:strip_sam(g.replace('method = "lambda$0"','method = "lambda$99"'),row['generated'],name))
def badcapture():
    b,_,_=strip_sam(g.replace('iget-object v1, p0,','iget-object v0, p0,',1),row['generated'],name);need(a==b,'SAM capture drift')
check('SAM registers/captures',badcapture)
for key in ['actual','generated','complete','partial']:
    bad=copy.deepcopy(spec)
    if key in ('actual','generated'):k=next(iter(bad[key]));bad[key][k]='0'*64
    elif key=='complete':bad[key]['VideoDetails$1']='effects'
    else:bad[key]['VideoDetails']['methods'].pop(next(iter(bad[key]['VideoDetails']['methods'])))
    check('manifest '+key,lambda:verify_pair(root,generated,public,final,bad))
print('PASS 11 focused negative DEX/manifest fixtures',flush=True)
