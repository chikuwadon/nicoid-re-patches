"""Fail closed on mutations in newly proved logic/loop/callback invariants."""
import sys,types
from pathlib import Path
from verify_comment_full import load_engine,compare,loop_cuts,normalize_wait_width_only,strip_window_guard,callback,need
A,G,R,E,V=map(Path,sys.argv[1:])
p,v=load_engine(E,V)
def one(t,n,needle,value,*,occ=1):
    xp=A/(t+'.smali');yp=(R if t=='CommentRate221' else G)/(t+'.smali')
    ma=p.engine(V).methods(xp.read_text());mb=p.engine(V).methods(yp.read_text())
    key=next(k for k in ma if k==n or ('(' not in n and k.split('(')[0]==n))
    x,y=ma[key],mb[key]
    need(y.count(needle)>=occ,'test mutation anchor '+n)
    y=y.replace(needle,value,1)
    if t=='CommentRate221' and n=='window':x=strip_window_guard(x)
    if t=='CommentStyle' and n=='initialize':
        x=x.replace(' declared-synchronized ',' ');y=y.replace(' declared-synchronized ',' ')
    x=p.as_static(x,'Le/e/a/'+t+';');y=p.as_static(y,'Le/e/a/'+t+';')
    lc=loop_cuts(t,key.split('(')[0])
    try:
        if lc:compare(v,x,y,*lc,normalize=normalize_wait_width_only if key.startswith('showWaiting(') else None)
        else:compare(v,x,y)
    except (ValueError,AssertionError,KeyError):print('PASS reject',t,n,needle,flush=True);return
    raise AssertionError('accepted comment mutation '+t+' '+n)
one('CommentFrames','doFrame','0x7a120','0x7a121')
one('CommentFrames','refreshActiveFps','->periodNs:J','->nextDueNs:J')
one('CommentFrames','refreshActiveFps','monitor-exit v0','monitor-exit v1')
one('CommentRate221','window','0xc','0xb')
one('CommentRate221','viewHint','0x23','0x22')
one('CommentRate221','configure','monitor-exit v0','monitor-exit p0')
one('CommentRate221','run','0x7d0','0x7d1')
one('CommentRate221','release','->oldMode:I','->appliedMode:I')
one('CommentStyle','initialize','->selected:Landroid/graphics/Typeface;','->app:Landroid/content/Context;')
one('CommentStyle','set','0xc8','0xc9')
one('ScrollingTimeline267','frame','->set(ILjava/lang/Object;)Ljava/lang/Object;','->get(I)Ljava/lang/Object;')
one('ScrollingTimeline267','resizeViewport','->viewportWidth:I','->viewportHeight:I')
one('ScrollingTimeline267','showWaiting(Ljava/util/ArrayDeque;ZIIIFLe/e/a/ScrollingTimeline267$FrameBudget;)V','0x8','0x9')
one('ScrollingTimeline267','showWaiting(Ljava/util/ArrayDeque;ZIIIFLe/e/a/ScrollingTimeline267$FrameBudget;)V','->padding:F','->width:F')
one('ScrollingTimeline267','top','aput v7, v1, v11','aput v6, v1, v11')
a=(A/'CommentStyle$$ExternalSyntheticLambda0.smali').read_text();g=(G/'CommentStyle$0.smali').read_text()
for old,new in [('method = "lambda$0"','method = "lambda$1"'),('invoke-static {p1, p2}','invoke-static {p2, p1}')]:
    try:callback(v,a,g.replace(old,new,1))
    except ValueError:print('PASS reject natural callback',old,flush=True)
    else:raise AssertionError('accepted callback mutant')
print('PASS 17 strict current comment source/cutpoint/lock/API/FP/adapter negatives',flush=True)
