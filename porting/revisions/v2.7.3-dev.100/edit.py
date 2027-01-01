"""Anchored changes against the verified dev.8 live owner definitions."""
from pathlib import Path
import re

HELPER='e/e/a/VideoTabInlineController248'
NATIVE='com/sauzask/nicoid/NicoidVideoFragment'
SERVICE='com/sauzask/nicoid/NicoidPopupViewService'
READY=NATIVE+'$a0'
RETURN='e/e/a/PopupReturn244'
VER='e/e/a/PatchVersion237'
BRIDGE='Le/e/a/PlaybackTabReturn;'

def once(s,old,new):
    if s.count(old)!=1: raise ValueError('missing or ambiguous anchor: '+old[:100])
    return s.replace(old,new,1)

def method(s,sig,edit):
    p=re.compile(r'(?ms)^\.method [^\n]* '+re.escape(sig)+r'\n.*?^\.end method$')
    found=list(p.finditer(s))
    if len(found)!=1: raise ValueError('method anchor '+sig)
    m=found[0]
    return s[:m.start()]+edit(m.group())+s[m.end():]

def first(s,code):
    return re.sub(r'(\.registers \d+\n)',lambda m:m[0]+'\n'+code+'\n',s,count=1)

def controller(s):
    guard='''    iget-object v0, p0, Le/e/a/VideoTabInlineController248;->fragment:Ljava/lang/Object;
    invoke-static {v0}, Le/e/a/PlaybackTabReturn;->isPassive(Ljava/lang/Object;)Z
    move-result v0
    if-eqz v0, :passive_continue
'''
    s=method(s,'snapshot(Z)V',lambda x:first(x,guard+'    return-void\n    :passive_continue'))
    s=method(s,'parkD7(Z)Z',lambda x:first(x,guard+'    const/4 v0, 0x0\n    return v0\n    :passive_continue'))
    s=method(s,'install(Le/e/a/VideoTabInlineController248$Request;Landroid/os/Bundle;)V',lambda x:once(x,
        '    if-eqz v0, :cond_1b4\n\n    .line 1760',
        '''    if-eqz v0, :cond_1b4

    invoke-static {v4}, Le/e/a/PlaybackTabReturn;->isPassive(Ljava/lang/Object;)Z
    move-result v5
    if-nez v5, :cond_1b4

    .line 1760'''))
    return s+'''
.method public static quietMountReturn(Ljava/lang/Object;)Z
    .registers 2
    sget-object v0, Le/e/a/VideoTabInlineController248;->mountingQuiet248:Ljava/lang/Object;
    if-eqz p0, :not_quiet
    if-ne p0, v0, :not_quiet
    const/4 v0, 0x1
    return v0
    :not_quiet
    const/4 v0, 0x0
    return v0
.end method

.method public static reloadPassiveReturn(Ljava/lang/Object;)V
    .registers 5
    invoke-static {p0}, Le/e/a/PlaybackTabReturn;->isPassive(Ljava/lang/Object;)Z
    move-result v0
    if-eqz v0, :done
    const-string v0, "A1"
    invoke-static {p0, v0}, Le/e/a/MultiTabs227;->get(Ljava/lang/Object;Ljava/lang/String;)Ljava/lang/Object;
    move-result-object v0
    check-cast v0, Landroid/app/Activity;
    const/4 v1, 0x0
    invoke-static {v0, v1}, Le/e/a/VideoTabInlineController248;->of(Landroid/app/Activity;Z)Le/e/a/VideoTabInlineController248;
    move-result-object v0
    if-eqz v0, :done
    iget-object v1, v0, Le/e/a/VideoTabInlineController248;->fragment:Ljava/lang/Object;
    if-ne v1, p0, :done
    iget-object v1, v0, Le/e/a/VideoTabInlineController248;->active:Le/e/a/SavedTabs227$Tab;
    if-eqz v1, :done
    iget-object v2, v1, Le/e/a/SavedTabs227$Tab;->videoHistory248:Le/e/a/VideoTabHistory248;
    invoke-virtual {v2}, Le/e/a/VideoTabHistory248;->current()Le/e/a/VideoTabHistory248$Entry;
    move-result-object v2
    if-eqz v2, :done
    invoke-direct {v0, v1, v2}, Le/e/a/VideoTabInlineController248;->requestSelection248(Le/e/a/SavedTabs227$Tab;Le/e/a/VideoTabHistory248$Entry;)Z
    :done
    return-void
.end method
'''

def return_guard(s):
    return method(s,'reuseLoader(Ljava/lang/Object;)Z',lambda x:first(x,'''    invoke-static {p0}, Le/e/a/PlaybackTabReturn;->install(Ljava/lang/Object;)Z
    move-result v0
    if-eqz v0, :normal_reuse
    const/4 v0, 0x1
    return v0
    :normal_reuse'''))

def ready(s):
    return method(s,'run()V',lambda x:first(x,'''    iget-object v0, p0, Lcom/sauzask/nicoid/NicoidVideoFragment$a0;->b:Lcom/sauzask/nicoid/NicoidVideoFragment;
    invoke-static {v0}, Le/e/a/PlaybackTabReturn;->isPassive(Ljava/lang/Object;)Z
    move-result v0
    if-eqz v0, :normal_ready
    return-void
    :normal_ready'''))

def fragment(s):
    # Passive view never owned the global media receiver.
    return method(s,'a0()V',lambda x:first(x,'''    invoke-static {p0}, Le/e/a/PlaybackTabReturn;->isPassive(Ljava/lang/Object;)Z
    move-result v0
    if-eqz v0, :normal_stop
    return-void
    :normal_stop'''))

def service(s):
    s=once(s,'    sput-object p2, Lcom/sauzask/nicoid/NicoidPopupViewService;->q0:Ljava/lang/String;',
        '    sput-object p2, Lcom/sauzask/nicoid/NicoidPopupViewService;->q0:Ljava/lang/String;\n\n    invoke-static/range {p0 .. p0}, Le/e/a/PlaybackTabReturn;->started(Landroid/app/Service;)V')
    return once(s,'    invoke-static {p0}, Le/e/a/DirectBackground235;->destroyed(Ljava/lang/Object;)V',
        '    invoke-static {p0}, Le/e/a/PlaybackTabReturn;->destroyed(Landroid/app/Service;)V\n\n    invoke-static {p0}, Le/e/a/DirectBackground235;->destroyed(Ljava/lang/Object;)V')

EDITS={HELPER:controller,RETURN:return_guard,NATIVE:fragment,READY:ready,SERVICE:service,VER:lambda s:once(s,'"2.7.3-dev.8"','"2.7.3-dev.100"')}
def apply(roots, donor):
    for name,edit in EDITS.items():
        source=roots['helper' if name.startswith('e/') else 'native']/(name+'.smali')
        out=donor/(name+'.smali')
        out.parent.mkdir(parents=True,exist_ok=True)
        out.write_text(edit(source.read_text()))
