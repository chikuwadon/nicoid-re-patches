"""Keep verified historical feed fixtures; advance only the two now-exact method pins."""
import hashlib,json,re,sys
from pathlib import Path
H='Le/e/a/ShortsFlow276;'
def need(ok,msg):
    if not ok:raise ValueError(msg)
def sha(s):return hashlib.sha256(s.encode()).hexdigest()
def edit(p,old,new):
    text=p.read_text();need(text.count(old)==1,'historic temporary test anchor drift');p.write_text(text.replace(old,new,1))
def adapt(area,helper,manifest):
    d=json.loads(manifest.read_text())
    need(d['owner']==H and sha((helper/'e/e/a/ShortsFlow276.smali').read_text())==d['generated_sha256'],'actual flow helper drift')
    pinned={
        'append(Landroid/content/Context;Le/e/a/ModernShorts$Feed;Ljava/util/ArrayList;)I':'43f29cd73c372b3b88a70c94e2a6a1d92b3f4b70893504f7e751c35d537f3fac',
        'lambda$applyOrder$11(Ljava/util/HashMap;Le/e/a/ModernShorts$Item;)I':'63a9ca5f31cff4ce6cba6e1c40924ef28adbe95d4b17fd7b0a3ba4f37503e2c9'}
    found=set()
    for typ,rows in d['methods'].items():
        text=(helper/(typ[1:-1]+'.smali')).read_text()
        methods={m.splitlines()[0].split()[-1]:m for m in re.findall(r'(?ms)^\.method [^\n]+\n.*?^\.end method$',text)}
        for sig,row in rows.items():
            need(methods[sig]==row['bridge'] and sha(row['bridge'])==row['after'] and row['bridge'].count(H+'->')==1,'actual flow bridge drift')
            if sig in pinned:
                need(row['before']==pinned[sig],'historic changed method pin drift')
                head=row['bridge'].splitlines()[0]
                edit(area/'verify_shorts_followup.py',repr(head)+': '+repr(row['before']),repr(head)+': '+repr(row['after']))
                found.add(sig)
    need(found==set(pinned),'missing old pinned flow methods')
    edit(area/'verify_feed_host.py'," 'ShortsBrowser$1':None,"," 'ShortsFlow276':None,\n 'ShortsBrowser$1':None,")
    p=area/'verify_feed.py'
    with p.open('a') as out:
        out.write("\nhas('ModernShorts','append','Le/e/a/ShortsFlow276;->append(')\n")
        out.write("has('ShortsFlow276','append','ContentFilter;->rules','ContentFilter$Rules;->blocked','HashSet;->add','0xc8','ShortsBrowser;->filters')\n")
    print('PASS exact actual five flow bridges and verified historical feed tests',flush=True)
if __name__=='__main__':adapt(*map(Path,sys.argv[1:]))
