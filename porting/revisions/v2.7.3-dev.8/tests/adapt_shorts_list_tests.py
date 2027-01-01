"""Preserve all historical checks, advancing only exact verified new bridge pins."""
import hashlib,json,re,sys
from pathlib import Path
def need(ok,msg):
    if not ok:raise ValueError(msg)
def sha(s):return hashlib.sha256(s.encode()).hexdigest()
def edit(p,old,new):
    s=p.read_text();need(s.count(old)==1,'historical exact test anchor drift');p.write_text(s.replace(old,new,1))
def adapt(area,helper,manifest):
    d=json.loads(manifest.read_text());owner='Le/e/a/ShortsList278;'
    need(d['owner']==owner and sha((helper/'e/e/a/ShortsList278.smali').read_text())==d['generated_sha256'],'list helper drift')
    pinned={'appended','bindThumbnail','filters','round','sortNames','storedOrder','text'}
    found=set()
    for typ,rows in d['methods'].items():
        text=(helper/(typ[1:-1]+'.smali')).read_text()
        methods={m.splitlines()[0].split()[-1]:m for m in re.findall(r'(?ms)^\.method [^\n]+\n.*?^\.end method$',text)}
        for sig,row in rows.items():
            need(methods[sig]==row['bridge'] and sha(row['bridge'])==row['after'] and row['bridge'].count(owner+'->')==1,'list bridge drift '+sig)
            if typ=='Le/e/a/ShortsBrowser;' and sig.split('(')[0] in pinned:
                head=row['bridge'].splitlines()[0]
                edit(area/'verify_shorts_followup.py',repr(head)+': '+repr(row['before']),repr(head)+': '+repr(row['after']))
                found.add(sig.split('(')[0])
    need(found==pinned,'missing historical method pin')
    edit(area/'verify_shorts_followup.py',"has('ShortsBrowser','showCounts','->views:I','->comments:I','->likes:I','ShortsCard274;->counts')",
        "has('ShortsBrowser','showCounts','Le/e/a/ShortsList278;->showCounts(')\nhas('ShortsList278','showCounts','->views:I','->comments:I','->likes:I','ShortsCard274;->counts')")
    edit(area/'verify_feed_host.py', " 'ShortsBrowser$1':None,", " 'ShortsList278':{'appended','filters'},\n 'ShortsBrowser$1':None,")
    print('PASS nine exact list ABI bridges, verified seven method pins and existing feed projection',flush=True)
if __name__=='__main__':adapt(*map(Path,sys.argv[1:]))
