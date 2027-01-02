"""Targeted executable mutations must fail the actual semantic proofs."""
import json,sys
from pathlib import Path
from verify_phase5_ui import alias,proof,need,v
w,a,m,p=map(Path,sys.argv[1:]);groups={g['id']:g for g in json.loads(p.read_text())['groups']}
rows=[('queue','QueueSession265','bind','->bound(','->boundWRONG('),('queue','QueueSession265','state','->playerState(','->wrongState('),('queue','QueueSession265','released','->released(','->badReleased('),('glass','PlaybackTabGlass316','isPlaybackScroll','0x18','0x19'),('glass','PlaybackTabGlass316$Search','visit','0x10','0x11'),('glass','PlaybackTabGlass316','visible','->isAttachedToWindow()Z','->isShown()Z'),('legacy-ui','Review181$2','run','0x1f4','0x1f5'),('legacy-ui','NicolivePlayerFrame$1','run','0x8','0x0'),('presentation','PlaybackPresentation$RankingButton','onDraw','0x3fc00000','0x3f800000'),('presentation','PlaybackPresentation','shortsRanking','0x800013','0x800014'),('icons','PlayerIcons$PlaybackWatcher','run','0x190','0x191'),('icons','PlayerIcons$Icon$1','newDrawable','->ink:I','->alpha:I')]
for g,n,method,x,y in rows:
    d=groups[g];z=d['owners'][n];actual=(m if g=='glass' else a)/'e/e/a'/(n+'.smali');old=actual.read_text();gen=alias((w/g/'decoded/e/e/a'/(z['generated']+'.smali')).read_text(),d['aliases'],d.get('lambda_aliases',{}));aa,bb=v.methods(old),v.methods(gen);k=next(k for k in z['methods'] if k.split('(')[0]==method);need(x in bb[k],'negative fixture actual token '+n+' '+method)
    bad=bb[k].replace(x,y,1)
    try:proof(n,k,aa[k],bad,z['methods'][k]['mode'],old,gen)
    except (ValueError,KeyError,AssertionError):continue
    raise ValueError('mutation accepted '+n+' '+method)
print('PASS 12 exact current queue/glass/UI executable mutations rejected',flush=True)
