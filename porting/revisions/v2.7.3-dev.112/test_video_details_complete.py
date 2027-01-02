"""Focused fail-closed tests on genuine current generated/actual DEX."""
import copy,json,sys
from pathlib import Path
from video_details_complete import *
ROOT,GEN,DBG,PUBLIC,FINAL,MANIFEST=map(Path,sys.argv[1:]);HERE=MANIFEST.parent;s=json.loads(MANIFEST.read_text());mods=context(ROOT,HERE);old,prev,engine,mon,net=mods;alias={r['generated']:n for n,r in s['adapters'].items()}
def reject(name,fn):
    try:fn()
    except (ValueError,AssertionError):print('PASS reject',name)
    else:raise AssertionError('accepted '+name)
def pair(n,k,dbg=False):
    a=old.methods((FINAL/(PKG+n+'.smali')).read_text())[k];g=old.methods(old.outer_alias(((DBG if dbg else GEN)/(PKG+n+'.smali')).read_text(),alias))[k];return a,g
for k,orig,repl in [
 ('clearSessionDetails314()V','monitor-exit v0','monitor-exit v1'),
 ('syncDetailsEpoch314()V','Le/e/a/VideoDetails;->DETAILS:Ljava/util/Map;','Le/e/a/VideoDetails;->other:Ljava/util/Map;'),
 ('queueMetadataCache265(Ljava/lang/String;J)Ljava/lang/String;','monitor-exit v0','nop')]:
    a,g=pair('VideoDetails',k);need(orig in g,'monitor fixture source anchor');reject(k,lambda:mon.compare(a,g.replace(orig,repl,1),engine))
for orig,repl in [('->status314(JI)V','->wrongStatus(JI)V'),('0x200000','0x400000'),('->cancelled()Z','->wrongCancelled()Z'),('->addSuppressed(Ljava/lang/Throwable;)V','->wrongSuppressed(Ljava/lang/Throwable;)V')]:
    a,g=pair('VideoDetails',net.SIG);need(orig in g,'network fixture source anchor');reject(orig,lambda:net.compare(a,g.replace(orig,repl,1),engine))
a,g=pair('VideoDetails',REFLECT);reject('compiler-reordered reflection arg allocation',lambda:compare_method(a,g,'VideoDetails',REFLECT,'reflection-debug',ROOT,HERE,modules=mods))
k='<init>(Landroid/widget/LinearLayout;Ljava/lang/String;)V';a,g=pair('VideoDetails$SeriesPage',k);need('->prepare(Landroid/widget/CheckBox;Landroid/widget/CheckBox;)V' in g,'constructor fixture anchor');reject('playback choice constructor order',lambda:compare_method(a,g.replace('->prepare(Landroid/widget/CheckBox;Landroid/widget/CheckBox;)V','->wrongPrepare(Landroid/widget/CheckBox;Landroid/widget/CheckBox;)V',1),'VideoDetails$SeriesPage',k,'current-effects',ROOT,HERE,modules=mods))
bad=copy.deepcopy(s);bad['methods']['VideoDetails'].pop(REFLECT);reject('missing real method',lambda:verify_pair(ROOT,HERE,GEN,DBG,PUBLIC,FINAL,bad))
print('PASS 10 focused complete successor negative fixtures',flush=True)
