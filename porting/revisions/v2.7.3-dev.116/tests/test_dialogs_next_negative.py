import sys
from pathlib import Path
from verify_dialogs_next import engine,proof,need
r,a,g,h=map(Path,sys.argv[1:]);m,p=engine(r)
cases=[
 ('UiDialogs$0','installDrawer29','0x7e024850','0x7e024851'),
 ('UiDialogs$0','run','->glassCrop22','->glassSortPopup37'),
 ('UiDialogs$0','onStopTrackingTouch','0x2','0x1'),
 ('UiDialogs','drawerLayout289','0x800003','0x800005'),
 ('UiDialogs','drawerTarget289','"deflist"','"mylist"'),
 ('UiDialogs','glassStatic24','0x18','0x19'),
 ('UiDialogs','glassSafe17','Landroid/webkit/WebView;','Landroid/view/SurfaceView;'),
 ('UiDialogs','glassSortSameGeometry253','0x4','0x5'),
 ('UiDialogs','glassBackdrop257','0x2000','0x4000'),
 ('UiDialogs','glassModalRadius258','0x3dcccccd','0x3ecccccd'),
 ('UiDialogs','glassSeekView260','"nicoid_glass_blur_strength"','"foo"'),
 ('UiDialogs','glassOverlap258','getPaddingBottom','getPaddingTop')]
for n,name,old,new in cases:
 am=p.methods((a/(n+'.smali')).read_text());gm=p.methods(((h if n=='UiDialogs$0' else g)/(n+'.smali')).read_text());keys=[k for k in gm if k.startswith(name+'(')];need(len(keys)==1,'exact mutation method')
 k=keys[0];x,y=am[k],gm[k];need(old in y,'actual mutation anchor')
 try:proof(m,p,n,k,x,y.replace(old,new,1))
 except (AssertionError,ValueError,KeyError):continue
 raise AssertionError('semantic mutation accepted '+name)
print('PASS 12 current multifaceted dialog negative tests')
