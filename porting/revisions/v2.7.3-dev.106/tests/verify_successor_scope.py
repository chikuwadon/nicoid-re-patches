"""Keep actual re-integrated playback scopes and registrations exact."""
import collections,hashlib,json,re,sys
from pathlib import Path
from zipfile import ZipFile
HERE=Path(__file__).resolve().parents[1];REV=HERE.parent
sys.path.insert(0,str(REV/'v2.7.3-dev.8/tests'));sys.path.insert(0,str(HERE))
from compose import prior103,prior104,owners,need,sha,DATE,BROWSER
from glass_fix import load,verify_final,verify_negative_hooks,OWNER,SIG,HELPER,REL
old=prior103.old
import verify_reserved_scope as scope
def main(parent,candidate,cache,helper,material,native,*,candidate_lock=None):
    data,_,_,_,_,life,cards,header,seq,stages=owners()
    ui,groups,_,callback,factory,lists=data
    callbacks={**callback.defs,**factory.defs,**lists.defs}
    for group in [ui,*groups]:group.verify_final(helper)
    seq.verify_final(helper)
    cards.verify_final(helper,successor_date=stages[1].data['methods'][BROWSER][DATE])
    header.verify_final(helper)
    modern=json.loads((HERE/'modern-source-identity.json').read_text())
    need(sha(helper/'e/e/a/ModernShorts.smali')==modern['accepted_outer_sha256'],'actual retryHome enclosing body drift')
    for n,row in life.defs.items():need(sha(helper/(n[1:-1]+'.smali'))==row['sha256'],'lifecycle exact runtime drift')
    for n,row in callbacks.items():need(sha(helper/(n[1:-1]+'.smali'))==row['sha256'],'final callback body drift')
    lock=json.loads((REV/'v2.7.3-dev.102/integration-ownership.json').read_text())
    pin=json.loads((HERE/'candidate.json').read_text())
    if candidate_lock is not None:
        # Explicit successor is version-only. Every old source/binary scope
        # continues to be checked against the same prior contracts.
        allowed=[REV/f'v2.7.3-dev.{v}'/'candidate.json' for v in (107,108,109,110,111,112)]
        successor_path=Path(candidate_lock).resolve()
        need(successor_path in allowed,'unreviewed scope successor')
        t='Le/e/a/PatchVersion237;'
        for path in allowed[:allowed.index(successor_path)+1]:
            next_pin=json.loads(path.read_text())
            need(set(next_pin['owners'])=={t} and next_pin['owners'][t]['before']==pin['owners'][t]['after'],'nonversion successor scope')
            pin=next_pin
    need(sha(candidate)==pin['mpp'],'actual successor candidate identity')
    need(sha(REV/'v2.7.3-dev.102/java/e/e/a/PlaybackTabReturn.java')==lock['source_sha256'],'authoritative playback Java drift')
    for key,root in (('helper',helper),('native',native)):
        for typ,row in lock['owners'][key].items():
            if typ=='Le/e/a/PatchVersion237;':continue
            need(sha(root/(typ[1:-1]+'.smali'))==row['after'],'accepted playback owner drift '+typ)
    with ZipFile(candidate) as z:
        types=list(old.previous.prior.bundle_definitions(z))
        need(all(types.count(t)==1 for t in seq.additions|{HELPER}|{t for group in [ui,*groups] for t in group.defs}|set(callbacks)|old.ADDED|set(life.defs)|cards.defs|header.defs),'duplicate/missing source owner')
        need(not {'Le/e/a/ShortsCallbackFactories;','Le/e/a/ListCallbackFactories;'}&set(types),'compile-only factory leaked')
        with ZipFile(cache/'patches-2.7.2.mpp') as original:
            need(sha(cache/'patches-2.7.2.mpp')==lock['public_parent'],'public parent')
            annotation='Lcom/android/tools/r8/annotations/LambdaMethod;'
            need(types.count(annotation)==list(old.previous.prior.bundle_definitions(original)).count(annotation)==1,'extra debug annotation')
        need(hashlib.sha256(z.read('nicoid/method-delta.dex')).hexdigest()==lock['native_sha256'],'native overlay drift')
    scope.NAMES=scope.NAMES+('PlaybackTabReturn','NicoidPopupViewService')
    scope.RX=re.compile(r'(?<![A-Za-z0-9_$])(?:'+'|'.join(scope.NAMES)+r')(?=[$;.\s/"\x27])')
    inventory=scope.inventory(helper,native)
    a=scope.analyze(inventory,candidate,helper.parent.parent/'root-1',cache)
    # Only the explicitly reviewed UI branch is allowed to change. Invert
    # its exact new instructions/labels and prove the original call/CFG hash
    # before restoring its old digest for the accepted integration receipt.
    glass=load()
    verify_final(helper,glass)
    verify_negative_hooks((helper/REL).read_text(),glass)
    key='helper|'+OWNER+'->'+SIG
    need(a['incoming_hooks'].get(key)==glass['after_method'],'reviewed glass-only incoming hook absent/drift')
    a['incoming_hooks'][key]=glass['before_method']

    need({k:len(v) for k,v in a.items()}==lock['scope_counts'],'actual playback scope counts')
    need({k:scope.sha(v) for k,v in a.items()}==lock['scope_sha256'],'actual playback ABI/hook/target scope')
    need(dict(collections.Counter(k.split('|')[1][1:-1].split('/')[-1].split('$')[0] for k in a['frozen']))==lock['family_counts'],'nested family inventory')
    need(all(x['jvm_registry']==x['manager_registry'] for x in a['frozen'].values()) and sum(x['jvm_registry'] for x in a['frozen'].values())==20,'playback registry disagreement')
    state='Le/e/a/SelectionD4$State30;'
    hits=[]
    for (kind,typ),text in inventory.items():
        if state+'->' not in text:continue
        for method in scope.M.findall(text):
            for l in method.splitlines():
                if re.match(r'\s*sput-object .*Le/e/a/SelectionD4\$State30;->(?:get|set):Ljava/lang/reflect/Method;',l):
                    hits.append((kind,typ,method.splitlines()[0],l.split('->')[-1]))
    need(set(hits)=={('helper',state,'.method static constructor <clinit>()V',f+':Ljava/lang/reflect/Method;') for f in ('get','set')} and len(hits)==2,'State30 reflection field-write owner drift')
    print('PASS exact approved dev104 all 413 incoming hooks (including the reversible reviewed glass hook), 103 frozen definitions, 1527 direct targets, 835 keys, both registered 20 and State30 initialization scope',flush=True)
if __name__=='__main__':main(*map(Path,sys.argv[1:]))
