from pathlib import Path
import json,sys
from inline_ui_proof import engine,mod,prove,need
def test(rev,actual,release,debug,manifest):
 old=mod('inline_ui_prior',rev/'v2.7.3-dev.117/tests/verify_inline_more.py');p=engine(rev)
 a=p.methods(actual.read_text());gm={'release':p.methods(old.rename(release.read_text())),'debug':p.methods(old.rename(debug.read_text()))}
 spec=json.loads(manifest.read_text())
 probes={
 'ambientTab37':('0x16','0x17'),
 'decodeInfo248':('nicovideo_version','bad_version'),
 'fitInlineChrome':('0x400','0x800'),
 'fromFeed257':('0x20070000','0x20060000'),
 'inlinePlayerView':('0x8','0x9'),
 'onTitle248':('videoTitle','title'),
 'pendingAnchor313':('->isAttachedToWindow()Z','->isShown()Z'),
 'relatedListHost279':('->isDestroyed()Z','->isFinishing()Z'),
 'relatedSnapshot279':('->revision()J','->badRevision()J'),
 'showInfoLoading266':('0x1020002','0x1020003'),
 'snapshot':('getCurrentPosition','getDuration'),
 'startup248':('nicoid_restore_inline_video248','bad_restore'),
 'updateInlineViewport':('R1','R2'),
 'valid248':('readyForTab248','readyForTab249'),
 'uniqueReturnHost248':('NicoidVideoListActivity','NicoidVideoActivity'),
 'predictiveLabel312':('tab_swipe_animation','tab_swipe_none'),
 'tablet':('display_mode','display_type'),
 'ensureArea':('0x7f0f01f7','0x7f0f01f8'),
 'dispatchInfo311':('Ljava/lang/Boolean;->FALSE','Ljava/lang/Boolean;->TRUE'),
 'loadInfo':('->prune248()V','->cancel()V'),
 }
 for n,(oldstr,newstr) in probes.items():
  k=next(x for x in spec if x.startswith(n+'('));mode=spec[k]['generation'];b=gm[mode][k]
  need(oldstr in b,'exact negative anchor '+n)
  try:prove(rev,k,a[k],b.replace(oldstr,newstr,1),mode)
  except (ValueError,KeyError):print('PASS reject',n,flush=True)
  else:raise ValueError('semantic mutant accepted '+n)
if __name__=='__main__':test(*map(Path,sys.argv[1:]))
