"""Fail-closed mutations of actual lifecycle DEX proof products."""
import re,tempfile
from pathlib import Path
from verify_lifecycle_trace import verify,T

def check(generated,accepted):
    original=generated.read_text();count=0
    def op(pattern):
        m=re.search(pattern,original,re.M)
        if not m:raise AssertionError('missing real fixture '+pattern)
        return m[0]
    branch=op(r'^    if-eqz [^\n]+$')
    cancelled=op(r'^    invoke-static [^\n]+->cancelPrefetch277\([^\n]+$')
    put=op(r'^    iput-boolean [^\n]+->homeVisible:Z$')
    catch=op(r'^    \.catch Ljava/lang/Exception;[^\n]+$')
    pairs=[
        (branch,branch.replace('if-eqz','if-nez')),
        (cancelled,'    nop'),
        (put,put.replace('homeVisible','launching')),
        ('->refreshMenu(Landroid/app/Activity;)V','->refreshOther(Landroid/app/Activity;)V'),
        ('"nicoid_resume_position"','"wrong_resume_position"'),
        ('->returnPosition:J','->wrongPosition:J'),
        ('->overridePendingTransition(II)V','->otherTransition(II)V'),
        (catch,catch.replace('Ljava/lang/Exception;','Ljava/lang/Error;')),
        (catch,''),
        ('->removeOnPreDrawListener','->removeOnGlobalLayoutListener'),
        ('.implements Landroid/app/Application$ActivityLifecycleCallbacks;','.implements Ljava/lang/Runnable;'),
    ]
    with tempfile.TemporaryDirectory() as t:
        f=Path(t)/generated.name
        for before,after in pairs:
            if before not in original:raise AssertionError('missing real mutation '+before)
            f.write_text(original.replace(before,after,1))
            try:verify(f,accepted,T)
            except (ValueError,KeyError):count+=1
            else:raise AssertionError('lifecycle mutation accepted '+before)
        a=Path(t)/'accepted.smali';a.write_text(accepted.read_text().replace('name = null','name = "bad"',1))
        try:verify(generated,a,T)
        except ValueError:count+=1
        else:raise AssertionError('original enclosing metadata drift accepted')
    print('PASS lifecycle strict',count,'negative cases',flush=True)
    return count
if __name__=='__main__':
    import sys
    check(*map(Path,sys.argv[1:]))
