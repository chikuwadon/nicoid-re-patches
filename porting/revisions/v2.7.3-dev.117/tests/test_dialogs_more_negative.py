"""Independent scoped mutations from the newly selected actual method bodies."""
import sys,json
from pathlib import Path
from verify_dialogs_more import dispatch,engine,need
def run(revs,actual,roots,manifest):
 old,m,p=engine(revs);om,op=old.engine(revs);a=p.methods((Path(actual)/'UiDialogs.smali').read_text())
 g={mode:p.methods((Path(root)/'UiDialogs.smali').read_text()) for mode,root in roots.items()}
 rows=json.loads(Path(manifest).read_text())['methods']
 cases=[
 ('glassClear17','0x18','0x19'),('glassControlClick20','nicoid_glass_normal_controls','nicoid_glass_fullscreen_controls'),
 ('plainCoords263','0x10','0x11'),('glassTrack257','0x7e024871','0x7e024872'),
 ('pickGlassSlider260','Optional Expressive blur slider is unavailable','Optional Expressive blur slider is available'),
 ('splitColors265','0xffffff','0xfffffe'),('tokenDialog260','getWindowToken()','getApplicationWindowToken()'),
 ('style','DialogShellPilot287;->round','DialogShellPilot287;->roundWrong'),('glassUnderlines34','tab-underline','tab-overline')]
 for n,b,c in cases:
  k=next(k for k in rows if k.startswith(n+'('));r=rows[k];y=g[r['mode']][k];need(b in y,'negative actual anchor '+n)
  try:dispatch(revs,old,m,p,om,op,k,a[k],y.replace(b,c,1),r['category'])
  except (ValueError,AssertionError):continue
  raise ValueError('semantic mutation accepted '+n)
 print('PASS 9 current dialog state/optional reflection semantic mutations',flush=True)
