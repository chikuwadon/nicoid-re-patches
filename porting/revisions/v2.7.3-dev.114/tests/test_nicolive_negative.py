"""Fail closed on current UI and deferred-tap effect drift."""
import sys
from pathlib import Path
from verify_nicolive import engine,proof,need
rev,actual,generated=map(Path,sys.argv[1:]);p=engine(rev)
rows=[
 ('NicoliveUi','actionGlyph272(Landroid/widget/ImageButton;Le/e/a/NicoliveUi$Glyph;)V','->OVERFLOW:I','->SEARCH:I'),
 ('NicoliveUi','icon(Landroid/content/Context;Ljava/lang/String;Ljava/lang/String;)Landroid/widget/ImageButton;','0x42400000','0x42200000'),
 ('NicoliveUi$Glyph','<init>(Ljava/lang/String;I)V','0x4039999a','0x40333333'),
 ('NicoliveUi$Glyph','path275()Landroid/graphics/Path;','->rewind()V','->reset()V'),
 ('NicolivePlayerFrame','compact(Z)V','->setClickable(Z)V','->setEnabled(Z)V'),
 ('NicolivePlayerFrame','transform()V','->setScale(FFFF)V','->badScale(FFFF)V'),
 ('NicolivePlayerFrame$3','run()V','->isAttachedToWindow()Z','->isShown()Z')]
for n,k,old,new in rows:
 x=(actual/(n+'.smali')).read_text();y=(generated/(n+'.smali')).read_text()
 a,b=p.methods(x)[k],p.methods(y)[k];need(old in b,'actual mutation anchor '+n)
 try:proof(p,n,k,a,b.replace(old,new,1),x,y)
 except (ValueError,AssertionError):print('PASS reject',n,k,flush=True)
 else:raise ValueError('mutated body accepted '+n+k)
print('PASS 7 strict NicoLive source-proof negatives',flush=True)
