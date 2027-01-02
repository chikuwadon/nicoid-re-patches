from pathlib import Path
import sys
import verify_routes_extra as e
R,A,G,H=map(Path,sys.argv[1:5]);p=e.media_engine(R);a=p.methods((A/'UiDialogs.smali').read_text())
cases=[
 ('glassFindOverflow24',G,'getGlobalWindowViews','getGlobalWindowViewsWrong'),
 ('glassSettings20',G,'const/16 v4, 0x12','const/16 v4, 0x13'),
 ('glassRadius17',G,'0x1010058','0x1010059'),
 ('glassBind22',H,'0x7e024871','0x7e024872'),
 ('feedAppOverflowOwner259',H,'nicoid_custom_rankings','nicoid_custom_rankings_wrong'),
 ('glassLiveNav41',G,'nicoid_glass_main_bars','nicoid_glass_main_bars_wrong')]
for n,g,x,y in cases:
 k=next(k for k in a if k.split('(')[0]==n)
 b=p.methods((g/'UiDialogs.smali').read_text())[k]
 assert x in b
 try:e.proof(R,k,a[k],b.replace(x,y,1))
 except ValueError:print('PASS rejects',n)
 else:raise AssertionError(n)
