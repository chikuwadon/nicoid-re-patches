"""Advance the single approved response pin and projection after exact bridge checks."""
import hashlib,json,re,sys
from pathlib import Path
def need(ok,msg):
 if not ok:raise ValueError(msg)
def sha(t):return hashlib.sha256(t.encode()).hexdigest()
def edit(p,old,new):
 s=p.read_text();need(s.count(old)==1,'exact previous feed test anchor');p.write_text(s.replace(old,new,1))
def adapt(area,helper,manifest):
 d=json.loads(manifest.read_text());owner='Le/e/a/ShortsMetadata281;';typ='Le/e/a/ShortsBrowser;'
 need(d['owner']==owner and sha((helper/'e/e/a/ShortsMetadata281.smali').read_text())==d['generated_sha256'],'actual metadata helper drift')
 s=(helper/'e/e/a/ShortsBrowser.smali').read_text()
 methods={x.splitlines()[0].split()[-1]:x for x in re.findall(r'(?ms)^\.method [^\n]+\n.*?^\.end method$',s)}
 names=set()
 for sig,row in d['methods'][typ].items():
  name=sig.split('(')[0];names.add(name)
  need(methods[sig]==row['bridge'] and sha(row['bridge'])==row['after'] and row['bridge'].count(owner+'->')==1,'actual metadata bridge drift '+sig)
  if name=='date':
   pre='invoke-static {p0, p1, p2}, Le/e/a/ShortsBrowser;->commentCount277(Le/e/a/ModernShorts$Item;Lorg/json/JSONObject;Lorg/json/JSONObject;)V'
   need(row['bridge'].count(pre)==1 and row['bridge'].index(pre)<row['bridge'].index(owner+'->'),'existing commentCount prehook drift')
  elif name=='response':
   head=row['bridge'].splitlines()[0]
   edit(area/'verify_shorts_followup.py',repr(head)+': '+repr(row['before']),repr(head)+': '+repr(row['after']))
 need(names=={'date','response'},'new exact metadata scope')
 edit(area/'verify_shorts_followup.py',"has('ShortsBrowser','date','->commentCount277(')","has('ShortsBrowser','date','->commentCount277(','ShortsMetadata281;->date(')\nhas('ShortsBrowser','response','ShortsMetadata281;->response(')")
 edit(area/'verify_feed_host.py'," 'ShortsBrowser$1':None,"," 'ShortsMetadata281':{'date','response'},\n 'ShortsBrowser$1':None,")
 print('PASS two exact metadata bridges, previous diagnostics pin and feed projection',flush=True)
if __name__=='__main__':adapt(*map(Path,sys.argv[1:]))
