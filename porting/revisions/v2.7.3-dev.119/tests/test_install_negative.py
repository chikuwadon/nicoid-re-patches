"""Strict handler, liveness and state semantic perturbations."""
def verify(p,prev,install,a,b):
 tests=[
 ('const/4 v2, 0x0','const/4 v2, 0x1'), # zero/false live state
 ('const/4 v5, 0x1','const/4 v5, 0x0'), # replacing flag
 ('.catch Ljava/lang/Exception; {:try_start_f .. :try_end_f6} :catch_32d','.catch Ljava/lang/RuntimeException; {:try_start_f .. :try_end_f6} :catch_32d'), # type
 ('.catch Ljava/lang/Exception; {:try_start_f .. :try_end_f6} :catch_32d','.catch Ljava/lang/Exception; {:try_start_f .. :try_end_f6} :catch_31f'), # destination
 ('->hideInfoLoading266()V','->clearInfoFade313()V'), # outer cleanup
 ('sput-object v1, Le/e/a/VideoTabInlineController248;->mountingQuiet248:Ljava/lang/Object;\n\n    :cond_31c','sput-object v4, Le/e/a/VideoTabInlineController248;->mountingQuiet248:Ljava/lang/Object;\n\n    :cond_31c'), # handled below via actual unique catch
 ]
 # Use exact handler body segment from generated debug code to mutate
 # cleanup even if debug line records are inserted between instruction and label.
 import re
 tests.pop()
 m=re.search(r'(?s)(:catchall_317\n\s*move-exception p2\s*if-eqz v0, :cond_31c\s*sput-object )v1(, Le/e/a/VideoTabInlineController248;->mountingQuiet248:Ljava/lang/Object;)',b)
 assert m
 tests.append((m[0],m[1]+'v4'+m[2]))
 for x,y in tests:
  assert x in b,x
  try:install.prove(p,prev,a,b.replace(x,y,1))
  except (ValueError,AssertionError,KeyError):continue
  raise AssertionError('accepted install semantic mutation '+x)
 print('PASS',len(tests),'install semantic negatives')
if __name__=='__main__':
 from pathlib import Path
 import sys
 X=Path(__file__).parent;W=X.parent;OLD=W.parent/'nre273-p5b7-inline';sys.path.insert(0,str(OLD));import verify_inline_more as prev;import verify_install as install
 R=Path('/tmp/nre273-p5b3-repo/porting/revisions');p=prev.module('engine',R/'v2.7.3-dev.114/tests/verify_nicolive.py').engine(R)
 D=prev.D;k='install(Le/e/a/VideoTabInlineController248$Request;Landroid/os/Bundle;)V'
 a=p.methods((W.parent/'nre273-p5b8-output/checkpoint/phase5-batch8/overlay/after/e/e/a'/(D+'.smali')).read_text())[k];b=p.methods((X/'debug-decoded/e/e/a'/(D+'.smali')).read_text())[k];verify(p,prev,install,a,b)
