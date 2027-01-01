"""Exact scoped proof of the three compiler register-only State differences.

The historical runtime definition remains the output. The source owns the
actual constructor, view attach, close/open/detach/search semantics; no
historical behavior patch survives. Prove one equivalent literal and two
register allocations; all remaining instructions, metadata, labels' logical
destinations, and exception handlers must be unchanged.
"""
import re,sys
from pathlib import Path
M=re.compile(r'(?ms)^\.method [^\n]+\n.*?^\.end method$')
def need(ok,msg):
    if not ok:raise ValueError(msg)
def once(s,a,b):
    need(s.count(a)==1,'expected scoped register sequence not unique')
    return s.replace(a,b,1)
def labels(s):
    order=re.findall(r'^ +(:\w+) *$',s,re.M)
    need(len(order)==len(set(order)),'duplicate label')
    mapping={k:':label'+str(i) for i,k in enumerate(order)}
    return re.sub(r':(?:cond|goto|try_start|try_end|catchall|catch)_\w+',lambda m:mapping[m[0]],s)
def methods(s):return {m.splitlines()[0]:m for m in M.findall(s)}
def lines(s):return [x.strip() for x in s.splitlines() if x.strip()]
def first_use(s,reg):
    return next((x for x in lines(s) if re.search(r'\b'+reg+r'\b',x)),None)
def prove(g,a):
    gm,am=methods(g),methods(a)
    need(gm.keys()==am.keys() and M.sub('',g)==M.sub('',a),'State ABI/metadata drift')
    checked=set()
    for sig,source in gm.items():
        accepted=am[sig];x,y=labels(source),labels(accepted)
        if ' <init>(' in sig:
            old='    const/4 v6, 0x0\n\n    invoke-static {v3, v5, v6}, Le/e/a/IconMotion265;->baseline(Landroid/view/View;II)V'
            new='    invoke-static {v3, v5, v4}, Le/e/a/IconMotion265;->baseline(Landroid/view/View;II)V'
            need(x.count(new)==1 and y.count(old)==1,'State constructor baseline drift')
            # In the original and new identical CFG, v4 is initialized to
            # zero before the control-child loop, and has no other defining
            # instruction anywhere on a predecessor of the baseline call.
            # The loop tail after the return branches back to that loop.
            prefix=x.split(new,1)[0]
            tail=x[x.index('    return-void'):]
            refs=[l for l in lines(prefix+tail) if re.search(r'\bv4\b',l)]
            need(refs.count('const/4 v4, 0x0')==1,'v4 zero definition')
            for l in refs:
                need(l=='const/4 v4, 0x0' or l.startswith('invoke-') or l=='move v1, v4',
                     'unexpected v4 definition '+l)
            # v6 is overwritten before the next use; straight-line section
            # has no branch/exception edge between the baseline and write.
            suffix=y.split(old,1)[1]
            first=first_use(suffix,'v6')
            need(first=='move-result v6','old v6 live-out')
            upto=suffix.split('    move-result v6',1)[0]
            need(not re.search(r'^    (?::|if-|goto|\.catch)',upto,re.M),'nonlinear v6 lifetime')
            x=once(x,new,old);checked.add('constructor')
        elif ' onViewAttachedToWindow(' in sig:
            # The two bodies read icon, SEARCH, open in identical order.
            # The new p0/p1 overwrite dead arguments only; return is void.
            new=lines(x);old=lines(y)
            need(new[1:]==['.registers 3',
                'iget-object p1, p0, Le/e/a/CommentSearchUi268$State;->icon:Landroid/widget/ImageButton;',
                'sget v0, Le/e/a/IconMotion265;->SEARCH:I',
                'iget-boolean p0, p0, Le/e/a/CommentSearchUi268$State;->open:Z',
                'invoke-static {p1, v0, p0}, Le/e/a/IconMotion265;->baseline(Landroid/view/View;II)V',
                'return-void','.end method'],'new attach trace drift')
            need(old[1:]==['.registers 5',
                'iget-object v0, p0, Le/e/a/CommentSearchUi268$State;->icon:Landroid/widget/ImageButton;',
                'sget v1, Le/e/a/IconMotion265;->SEARCH:I',
                'iget-boolean v2, p0, Le/e/a/CommentSearchUi268$State;->open:Z',
                'invoke-static {v0, v1, v2}, Le/e/a/IconMotion265;->baseline(Landroid/view/View;II)V',
                'return-void','.end method'],'old attach trace drift')
            x=y;checked.add('attach')
        elif sig=='.method open()V':
            old='    sget v3, Le/e/a/IconMotion265;->SEARCH:I\n\n    invoke-static {v0, v3, v2}, Le/e/a/IconMotion265;->state(Landroid/view/View;II)V'
            new=old.replace('v3','v1')
            need(x.count(new)==1 and y.count(old)==1,'open state trace drift')
            suff=x.split(new,1)[1]
            need(first_use(suff,'v1')=='iget-object v1, p0, Le/e/a/CommentSearchUi268$State;->list:Landroid/widget/ListView;' and
                 first_use(suff,'v3')=='const-string v3, "Close search"','open register live-out')
            upto=suff.split('    const-string v3, "Close search"',1)[0]
            need(not re.search(r'^    (?::|if-|goto|\.catch)',upto,re.M),'nonlinear open lifetime')
            x=once(x,new,old);checked.add('open')
        need(x==y,'non-register State difference '+sig)
    need(checked=={'constructor','attach','open'},'incomplete State proof')
    print('PASS State: constructor zero/local, attach dead arguments and open local allocation; all nine methods / CFG / ABI preserved',flush=True)
if __name__=='__main__':prove(*(Path(p).read_text() for p in sys.argv[1:]))
