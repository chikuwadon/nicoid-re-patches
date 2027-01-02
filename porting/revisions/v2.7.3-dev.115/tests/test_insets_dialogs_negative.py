"""Fail closed on concrete wrong decisions, effects, and geometry."""
import sys
from pathlib import Path
from verify_insets_dialogs import engine,verify_method,need
r,a,g,h,u=map(Path,sys.argv[1:]);p=engine(r)
cases=[
 ('NormalVideoInsets',g,'addGlassPanel253','0x18','0x17'),
 ('NormalVideoInsets',g,'applyPanels276','"topmenulay"','"controller"'),
 ('NormalVideoInsets',h,'bindGlass255','->FALSE:','->TRUE:'),
 ('NormalVideoInsets',g,'glassAfterLayout255','0x1a','0x1b'),
 ('NormalVideoInsets',g,'nativeColor253','->removeGlassPanel253','->addGlassPanel253'),
 ('NormalVideoInsets',g,'restoreGlass253','->removeGlassPanel253','->addGlassPanel253'),
 ('NormalVideoInsets',g,'updateGlass253','"nicoid_glass_normal_controls"','"nicoid_glass_choice_dialogs"'),
 ('UiDialogs',u,'choiceMix','0x18','0x19'),
 ('UiDialogs',u,'glassModalAlpha259','0xa0','0xa1'),
 ('UiDialogs',u,'glassStrength22','0x37','0x38'),
 ('UiDialogs',u,'glassEdgeEnabled22','Ljava/lang/ClassCastException;','Ljava/lang/RuntimeException;')]
for n,root,name,old,new in cases:
 am=p.methods((a/(n+'.smali')).read_text());gm=p.methods((root/(n+'.smali')).read_text())
 keys=[k for k in gm if k.startswith(name+'(')];need(len(keys)==1,'exact mutation scope')
 k=keys[0];b=gm[k];need(old in b,'mutation site');b=b.replace(old,new,1)
 try:verify_method(p,n,k,am[k],b)
 except (ValueError,KeyError):continue
 raise AssertionError('semantic mutation accepted '+name)
print('PASS eleven current inset/dialog proof mutations rejected',flush=True)
