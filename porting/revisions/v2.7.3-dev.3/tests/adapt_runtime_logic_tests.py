"""Adapt verified temporary copies only after the historic SHA/patch gate.

Call this adapter from v2.7.1-dev.9/tests/verify_initial_100.py, after
that wrapper has verified every original and patched file SHA. The historic
inputs and test-manifest stay immutable. The actual bridge must match its
reviewed pre-existing SHA plus manifest's exact new body before adaptation.
"""
import hashlib
import json
import re
import sys
from pathlib import Path

OWNER = 'Le/e/a/ShortsBrowser;'
HELPER = 'Le/e/a/RuntimeLogic274;'
RANK = 'randomRank(Ljava/lang/String;J)J'
COUNT = 'commentCount277(Le/e/a/ModernShorts$Item;Lorg/json/JSONObject;Lorg/json/JSONObject;)V'
OLD = {
    RANK: '0494db5e31f51aecc708e5b7e9dbb4f10e8db0483e30fbe63bb15c0c89cf15d9',
    COUNT: '9e66884e449b1f9fd3b858279d0385a5c4edd6be2a278ca64e69b0828befab5a',
}
DELEGATE = {
    RANK: RANK,
    COUNT: 'commentCount(Lorg/json/JSONObject;Lorg/json/JSONObject;)I',
}
METHOD = re.compile(r'(?ms)^\.method [^\n]+\n.*?^\.end method')
def need(ok, msg):
    if not ok: raise AssertionError(msg)
def sha(s):return hashlib.sha256(s.encode()).hexdigest()
def replace_once(s, old, new):
    need(s.count(old)==1, 'temporary historic test anchor drift: '+old[:110])
    return s.replace(old,new,1)
def methods(text):
    result={}
    for block in METHOD.findall(text):
        sig=block.splitlines()[0].rsplit(' ',1)[-1]
        need(sig not in result,'duplicate method '+sig);result[sig]=block
    return result
def adapt(area, helper, manifest_path):
    # Never make the older verification less strict for a pre-migration MPP.
    if not (helper/'e/e/a/RuntimeLogic274.smali').is_file():
        return False
    declared=json.loads(manifest_path.read_text())['methods'][OWNER]
    actual=methods((helper/'e/e/a/ShortsBrowser.smali').read_text())
    new_sha={}
    for sig,oldsha in OLD.items():
        r=declared[sig];m=actual[sig]
        need(r['before']==oldsha and r['after']==sha(r['bridge'])==sha(m)
             and m==r['bridge'] and m.count(HELPER+'->'+DELEGATE[sig])==1,
             'unreviewed runtime logic bridge '+sig)
        new_sha[sig]=r['after']
    # Retain all existing feed scenarios and include the real new helper in DEX projection.
    p=area/'verify_feed_host.py';s=p.read_text()
    s=replace_once(s," 'ShortsBrowser$1':None,", " 'RuntimeLogic274':None,\n 'ShortsBrowser$1':None,")
    p.write_text(s)
    # Preserve comment-count route and store semantics. JSON reads are now in
    # the verified helper, not a duplicated check against the old bridge.
    calls=("has('ShortsBrowser','commentCount277','Le/e/a/RuntimeLogic274;->commentCount(Lorg/json/JSONObject;Lorg/json/JSONObject;)I','->comments:I')\n"
           "has('RuntimeLogic274','commentCount','\"count\"','\"comment\"','\"commentCount\"')")
    p=area/'verify_feed.py';s=p.read_text()
    old="has('ShortsBrowser','commentCount277','\"count\"','\"comment\"','\"commentCount\"','->comments:I')"
    s=replace_once(s,old,calls);p.write_text(s)
    p=area/'verify_shorts_followup.py';s=p.read_text()
    old="has('ShortsBrowser','commentCount277','\"comment\"','\"commentCount\"','->comments:I')"
    s=replace_once(s,old,calls+"\nhas('ShortsBrowser','randomRank','Le/e/a/RuntimeLogic274;->randomRank(Ljava/lang/String;J)J')")
    # Only the reviewed legacy randomRank method changes among all existing
    # pinned reference/request methods. Do not derive this from an arbitrary
    # candidate or weaken other method hashes.
    old="'"+".method static "+RANK+"': '"+OLD[RANK]+"'"
    new="'"+".method static "+RANK+"': '"+new_sha[RANK]+"'"
    s=replace_once(s,old,new);p.write_text(s)
    print('PASS strict reviewed runtime logic bridge adaptation of verified historical test copies',flush=True)
    return True
if __name__=='__main__':
    if len(sys.argv)!=4:raise SystemExit('usage: area helper manifest')
    adapt(*map(Path,sys.argv[1:]))
