"""Targeted semantic negatives for the route-only proof additions."""
from pathlib import Path
import importlib.util,sys
from verify_routes import proof,need
def run(revs,actual,generated):
 revs,actual,generated=map(Path,(revs,actual,generated))
 file=revs/'v2.7.3-dev.116/tests/verify_dialogs_next.py'
 spec=importlib.util.spec_from_file_location('routes_prior_negative',file);old=importlib.util.module_from_spec(spec);spec.loader.exec_module(old)
 m,p=old.engine(revs)
 a=p.methods((actual/'UiDialogs.smali').read_text());b=p.methods((generated/'UiDialogs.smali').read_text())
 cases=[
  ('glassTopOwner7','const/16 v2, 0x100','const/16 v2, 0xff'),
  ('glassVisibleList25','const/16 v0, 0x18','const/16 v0, 0x17'),
  ('glassDrawerX31','Gravity;->getAbsoluteGravity(II)I','Gravity;->getAbsoluteGravityWrong(II)I'),
  ('anchoredSource263','getRotation()I','getWidth()I'),
  ('glassBar27','0x7e02484e','0x7e02484f'),
  ('glassDrawerInset35','getClipToPadding()Z','getClipToPaddingWrong()Z')
 ]
 for n,x,y in cases:
  keys=[k for k in a if k.startswith(n+'(') and k in b and x in b[k]]
  need(len(keys)==1,'exact mutation method')
  k=keys[0]
  try:proof(m,p,'UiDialogs',k,a[k],b[k].replace(x,y,1))
  except ValueError:continue
  raise ValueError('accepted semantic mutation '+n)
 print('PASS 6 route/inset semantic negatives')
if __name__=='__main__':run(*sys.argv[1:])
