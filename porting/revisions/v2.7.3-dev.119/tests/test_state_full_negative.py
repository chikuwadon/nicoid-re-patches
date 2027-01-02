from pathlib import Path
import json,sys
sys.path.insert(0,str(Path(sys.argv[1])/"v2.7.3-dev.117/tests"))
from verify_state_full import method_proof,alias,PLAN,need,verify,sha
from state_full_effects import owner_engine
from verify_state_next import load_context
# Run with revision root and current/standard/vars generated roots.
rev,actual,standard,vars=map(Path,sys.argv[1:5])
_,ctx=load_context(rev);mi,c,v,u,_=ctx;e=owner_engine(rev)
n=0
for owner,name,old,new in [
('PlaybackTransfer221','popup','"D1"','"P"'),
('PlaybackTransfer221','prepared','->resumeOnCancel:Z','->playing:Z'),
('PlaybackTransfer221','restore','2147483647','2147483646'), # represented hex in real DEX, fixed below
('PopupReturn244','adoptNativeSurface','->adopted:Z','->finishing:Z'),
('PopupReturn244','adopt','"a0"','"e"'),
('PopupReturn244','cancel','"OnCompletionListener"','"OnPreparedListener"'),
('PopupReturn244','lambda$0','->cancel(','->finishNativeCancel252('),
('PopupReturn244','lambda$1','"pause"','"start"'),
('PopupReturn244','ready','->finishing:Z','->cancelled252:Z'),
('PopupReturn244','start','0x7530','0x7531')]:
 k=next(k for k in PLAN[owner] if k.split('(')[0]==name);mode=PLAN[owner][k]
 a=v.methods((actual/'e/e/a'/(owner+'.smali')).read_text())[k]
 g=v.methods(alias(((vars if mode=='vars' else standard)/'e/e/a'/(owner+'.smali')).read_text()))[k]
 if name=='restore':old,new='0x7fffffff','0x7ffffffe'
 need(old in g,'exact negative mutation anchor '+name)
 mutated=g.replace(old,new,1);need(mutated!=g,'nontrivial negative')
 try:method_proof(rev,owner,k,mode,a,mutated,ctx,e)
 except (ValueError,KeyError):n+=1
 else:raise AssertionError('accepted current playback mutation '+name)
need(n==10,'all 10 independent method mutation tests rejected')
print('PASS 10 current state semantic mutation negatives',flush=True)
