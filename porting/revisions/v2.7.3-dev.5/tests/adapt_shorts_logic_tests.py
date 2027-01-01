"""Retain all verified historical feed scenarios and check actual successor ABI bridges."""
import hashlib,json,re,sys
from pathlib import Path

def need(ok,msg):
    if not ok:raise ValueError(msg)
def sha(s):return hashlib.sha256(s.encode()).hexdigest()
def edit(p,old,new):
    text=p.read_text();need(text.count(old)==1,'historical test anchor drift')
    p.write_text(text.replace(old,new,1))

def adapt(area,helper,manifest):
    d=json.loads(manifest.read_text());h='Le/e/a/ShortsLogic275;'
    need(d['owner']==h and sha((helper/'e/e/a/ShortsLogic275.smali').read_text())==
         d['generated_sha256'],'new Shorts logic owner drift')
    expected={
        'ModernShorts':('thumbnail(Lorg/json/JSONObject;Lorg/json/JSONObject;)Ljava/lang/String;',
                        '56a72d94ee7209752b9ea05dbfca172c67176204a839b6202df4c6604c45abee'),
        'ShortsBrowser':('nextAnchor(Le/e/a/ModernShorts$State;Le/e/a/ModernShorts$Home;)Ljava/lang/String;',
                        '8429d27aac2d537fbe9cd43153b73163b827fbcc9ffe2a06fd221bb2ef7efdc7')}
    for owner,(sig,old) in expected.items():
        row=d['methods']['Le/e/a/'+owner+';'][sig]
        text=(helper/'e/e/a'/(owner+'.smali')).read_text()
        blocks=re.findall(r'(?ms)^\.method [^\n]+\n.*?^\.end method$',text)
        actual=[m for m in blocks if m.splitlines()[0].split()[-1]==sig]
        need(row['before']==old and actual==[row['bridge']] and sha(row['bridge'])==row['after']
             and row['bridge'].count(h+'->'+sig)==1,'unreviewed successor ABI bridge')
    edit(area/'verify_feed_host.py'," 'ShortsBrowser$1':None,"," 'ShortsLogic275':None,\n 'ShortsBrowser$1':None,")
    old="has('ShortsBrowser','nextAnchor','0xc8','LinkedHashSet;->add(')"
    new=("has('ShortsBrowser','nextAnchor','Le/e/a/ShortsLogic275;->nextAnchor(')\n"
         "has('ShortsLogic275','nextAnchor','0xc8','LinkedHashSet;->add(')\n"
         "has('ModernShorts','thumbnail','Le/e/a/ShortsLogic275;->thumbnail(')\n"
         "has('ShortsLogic275','thumbnailObject','\"shortUrl\"','\"largeUrl\"','\"middleUrl\"','\"url\"','\"listingUrl\"','\"https://\"','\"thumbnailUrl\"')")
    edit(area/'verify_feed.py',old,new)
    print('PASS actual Shorts logic owner and strict historical test adaptation',flush=True)
if __name__=='__main__':adapt(*map(Path,sys.argv[1:]))
