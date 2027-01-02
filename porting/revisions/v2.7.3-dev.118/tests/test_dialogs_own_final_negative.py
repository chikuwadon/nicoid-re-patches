from pathlib import Path
import sys
from dialogs_own_final import proof
def run(rev,actual,roots):
 sys.path.insert(0,str(rev/'v2.7.3-dev.117/tests'))
 from own_dialogs_proof import engine
 _,_,p=engine(rev);a=p.methods((actual/'UiDialogs.smali').read_text())
 mutations={
 'actionButton':('debug26','0x50','0x51'),
 'glassAmbient37':('debug26','0xf8f8f8','0xf0f0f0'),
 'glassSortReset253':('debug26','0x7e024867','0x7e024866'),
 'cropGlass264':('debug26','0x7e024830','0x7e024831'),
 'glassSortPopup37':('debug26','0x43d00000','0x43d10000'),
 'glassUndoHud263':('debug15','0x1a','0x1b'),
 'paintGlass264':('debug26','.catch Ljava/lang/LinkageError;','.catch Ljava/lang/Error;'),
 'inputs':('debug26','nicoid_duration','nicoid_duration_wrong')}
 for n,(mode,x,y) in mutations.items():
  k=next(k for k in a if k.startswith(n+'('));g=p.methods((roots[mode]/'UiDialogs.smali').read_text())[k]
  if x not in g:raise ValueError('mutation anchor '+n)
  try:proof(rev,k,a[k],g.replace(x,y,1),mode)
  except (ValueError,AssertionError,KeyError):print('PASS reject',n,flush=True)
  else:raise ValueError('accepted semantic mutant '+n)
