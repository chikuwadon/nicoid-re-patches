"""Extend only the verified temporary historical feed test projection."""
import hashlib,json,re,sys
from pathlib import Path
def need(ok,msg):
    if not ok:raise ValueError(msg)
def sha(s):return hashlib.sha256(s.encode()).hexdigest()
def adapt(area,helper,manifest):
    d=json.loads(manifest.read_text());owner='Le/e/a/ShortsViewLogic277;'
    need(d['owner']==owner and sha((helper/'e/e/a/ShortsViewLogic277.smali').read_text())==d['generated_sha256'],'view helper drift')
    typ='Le/e/a/ModernShorts;';text=(helper/'e/e/a/ModernShorts.smali').read_text()
    methods={m.splitlines()[0].split()[-1]:m for m in re.findall(r'(?ms)^\.method [^\n]+\n.*?^\.end method$',text)}
    need(len(d['methods'][typ])==5,'view bridge scope')
    for sig,row in d['methods'][typ].items():
        need(methods[sig]==row['bridge'] and sha(row['bridge'])==row['after'] and row['bridge'].count(owner+'->')==1,'view bridge drift '+sig)
    host=area/'verify_feed_host.py';s=host.read_text();anchor=" 'ShortsBrowser$1':None,"
    need(s.count(anchor)==1,'historical projection anchor drift')
    host.write_text(s.replace(anchor," 'ShortsViewLogic277':None,\n"+anchor,1))
    with (area/'verify_feed.py').open('a') as out:
        out.write("\nhas('ModernShorts','cooldown277','Le/e/a/ShortsViewLogic277;->cooldown(')\n")
        out.write("has('ShortsViewLogic277','cooldown','SystemClock;->elapsedRealtime','0x1388','->prefetchDeadline:J')\n")
    print('PASS exact five actual view bridges and inherited feed projection',flush=True)
if __name__=='__main__':adapt(*map(Path,sys.argv[1:]))
