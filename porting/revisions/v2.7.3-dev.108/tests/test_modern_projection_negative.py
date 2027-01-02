"""Focused negative mutations of the real D8 proof fixture."""
import shutil,tempfile,sys
from pathlib import Path
from verify_modern_projection import verify
groot,aroot=map(Path,sys.argv[1:])
verify(groot,aroot)
mutations=[
 ('ModernShorts.smali','->cancel()V','->cancelBroken()V'),
 ('ModernShorts.smali','Account changed','Account ignored'),
 ('ModernShorts.smali','0x2710','0x2711'),
 ('ModernShorts.smali','Ljava/lang/Exception; {:try_start_2 .. :try_end_32}', 'Ljava/lang/RuntimeException; {:try_start_2 .. :try_end_32}'),
 ('ModernShorts.smali','->remove()V','->next()Ljava/lang/Object;'),
 ('ModernShorts$16.smali','f$0','broken')]
with tempfile.TemporaryDirectory() as temp:
 p=Path(temp)/'proof';shutil.copytree(groot,p)
 for rel,old,new in mutations:
  file=p/rel;raw=file.read_text()
  if old not in raw:raise AssertionError('fixture missing '+old)
  file.write_text(raw.replace(old,new,1))
  try:verify(p,aroot)
  except (ValueError,KeyError,AssertionError):print('PASS reject',rel,old)
  else:raise AssertionError('accepted '+old)
  file.write_text(raw)
