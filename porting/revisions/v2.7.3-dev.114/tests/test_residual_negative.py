"""Each reviewed new behavior rejects a targeted mutation independently of SHA pins."""
from pathlib import Path
import sys
from verify_residual import engines,method_proof,need
A=Path(sys.argv[1])/'e/e/a';rev=Path(sys.argv[2]);P=Path(sys.argv[3]);E=engines(rev);mini,c,v,u,state=E
rows=[
 ('MiniSession225$1','onActivityPaused(Landroid/app/Activity;)V','mini','->leaveHost(','->changedLeaveHost('),
 ('MiniSession225$1','onActivityResumed(Landroid/app/Activity;)V','mini','->resume(Landroid/app/Activity;)Z','->skipResume(Landroid/app/Activity;)Z'),
 ('DirectBackground235','recover(Ljava/lang/Object;Landroid/app/Activity;)Le/e/a/DirectBackground235$State;','mini','->terminal119(','->changedTerminal('),
 ('DirectBackground235$State','close(Z)V','mini','->schedule(Ljava/lang/Object;Z)V','->skipSchedule(Ljava/lang/Object;Z)V'),
 ('TabKeepD7','stage(Ljava/lang/Object;Ljava/lang/Object;)Z','state','->pendingFailed:Z','->failed:Z'),
 ('TabKeepD7','destroy(Landroid/app/Activity;)V','state','->release(Z)V','->skipRelease(Z)V'),
 ('PopupReturn244','keep(Ljava/lang/Object;)Ljava/lang/Object;','state','->model:Ljava/lang/Object;','->owner:Ljava/lang/Object;'),
 ('PlaybackPresentation','back(Landroid/app/Activity;)Z','ui','0x1020002','0x1020003'),
 ('PlayerIcons','fullscreenIcon(Landroid/view/View;)Z','ui','Le/e/a/PopupPinchLayout;','Landroid/view/View;'),
 ('PlayerIcons$Icon','iconOwner()Landroid/view/View;','ui','0x8','0x9'),
]
for n,k,group,old,new in rows:
 a=v.methods((A/(n+'.smali')).read_text())[k]
 g=v.methods((P/(group if group!='state' else 'state')/'decoded'/'e/e/a'/(n+'.smali')).read_text())[k]
 # canonical wrapper state debug directory is decoded; local scratch has decoded-debug.
 need(old in g,'negative mutation exists')
 try:method_proof(n,k,a,g.replace(old,new,1),group,E)
 except (ValueError,AssertionError):print('PASS reject',n,k,old,flush=True)
 else:raise ValueError('mutated behavior accepted '+k)
print('PASS 10 focused current playback negative behavior mutations',flush=True)
