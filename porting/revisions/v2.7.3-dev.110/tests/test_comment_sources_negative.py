"""Scoped strict regression of the exact source proof (no app payload edits)."""
import json,re,shutil,sys,tempfile
from pathlib import Path
from verify_comment_sources import verify,need
M=re.compile(r'(?ms)^\.method [^\n]+\n.*?^\.end method$')
def run(A,G,R,engine):
    cases=[
        ('CommentMotionRules','frameNanos','0x5f5e100','0x5f5e101',True),
        ('CommentMotion','configuredFps(Landroid/content/SharedPreferences;Ljava/lang/String;)I','"60"','"61"',False),
        ('CommentMotion','state','monitor-exit','monitor-enter',False),
        ('CommentMotion','frame','->pulse(', '->wrongPulse(',False),
        ('CommentFrames','nextDeadline','->max(JJ)J','->min(JJ)J',False),
        ('CommentFrames','nextDeadline279','getRefreshRate()F','wrongRefreshRate()F',False),
        ('CommentFrames','sampleCallback117','->maxLate117:J','->maxCallbackGap117:J',False),
        ('CommentRate221','beat','->compareAndSet(ZZ)Z','->wrongCompare(ZZ)Z',False),
        ('CommentRate221','setDesired','->requestGeneration:I','->desired:I',False),
        ('CommentStyle','weight','"comment_font_weight"','"bad_weight"',False),
        ('ScrollingTimeline267','admissionStart','cmpg-float','cmpl-float',False),
        ('ScrollingTimeline267$Entry','shiftClock','sub-float','add-float',False),
        ('ScrollingTimeline267$FrameBudget','reset','0x30','0x31',False),
        ('CommentStyle$Entry','<init>','->original:Landroid/graphics/Typeface;','->result:Landroid/graphics/Typeface;',False)
    ]
    for typ,name,old,new,is_rule in cases:
        with tempfile.TemporaryDirectory() as t:
            tmp=Path(t);gd=tmp/'debug';rd=tmp/'rule'
            shutil.copytree(G,gd);shutil.copytree(R,rd)
            p=(rd if is_rule else gd)/(typ+'.smali');raw=p.read_text()
            blocks=[s for s in M.findall(raw) if s.splitlines()[0].split()[-1].startswith(name+('(' if '(' not in name else '')) and old in s]
            need(len(blocks)==1,'mutation exact method '+typ+' '+name+' '+str(len(blocks)))
            b=blocks[0];p.write_text(raw.replace(b,b.replace(old,new,1),1))
            try:verify(A,gd,rd,engine)
            except (ValueError,KeyError,AssertionError,StopIteration):pass
            else:raise AssertionError('accepted drift '+typ+' '+name)
    print('PASS 14 strict actual comment source/fps/monitor/geometry/budget/NaN mutations',flush=True)
if __name__=='__main__':run(*map(Path,sys.argv[1:5]))
