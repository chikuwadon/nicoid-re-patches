from pathlib import Path
import sys
import sys
sys.path.insert(0,str(Path(__file__).resolve().parents[2]/"v2.7.3-dev.117/tests"))
from verify_playback_remaining import *
from verify_state_next import load_context
rev=Path(sys.argv[1]);A=Path(sys.argv[2])/'e/e/a';G=Path(sys.argv[3]);p,ctx=load_context(rev);mi,c,v,u,e=ctx
rows=[
 ('presentation','PlaybackPresentation','normalPortraitMode(Landroid/view/View;)Le/e/a/PlaybackPresentation$PortraitMode;','portrait-loop','0x3f800000','0x40000000'),
 ('presentation','PlaybackPresentation','toggleFullscreen(Landroid/app/Activity;Le/e/a/PlaybackPresentation$PortraitMode;Landroid/view/View;)V','toggle','0x400','0x800'),
 ('state','PlaybackTransfer221','allowStart(Ljava/lang/Object;)Z','effects','firstResume:Z','directEntry:Z'),
 ('state','PopupReturn244','finishNativeCancel252(Le/e/a/PopupReturn244$Pending;)V','effects','Cannot finish interrupted native popup return','Cannot finish hidden popup return'),
 ('icons','PlayerIcons$Icon','<clinit>()V','table','0x40800000','0x41800000'),
 ('icons','PlayerIcons$Icon','line(Landroid/graphics/Canvas;[F)V','line-loop','0x2','0x3')]
for gr,n,k,mode,x,y in rows:
 a=v.methods((A/(n+'.smali')).read_text())[k];raw=(G/gr/'decoded/e/e/a'/(n+'.smali')).read_text();g=v.methods(normalize(raw,gr,u))[k];need(x in g,'mutation anchor '+n);g=g.replace(x,y,1)
 try:method_proof(rev,n,k,mode,a,g,ctx)
 except (ValueError,AssertionError):continue
 raise ValueError('mutation accepted '+n+' '+k)
print('PASS six new playback source semantic negative mutations rejected',flush=True)
