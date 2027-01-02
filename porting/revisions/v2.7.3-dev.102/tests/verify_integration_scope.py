"""Actual MPP checks for the inherited owners and the accepted playback boundary."""
import collections,hashlib,json,re,sys
from pathlib import Path
from zipfile import ZipFile
HERE=Path(__file__).resolve().parents[1];BASE=HERE.parent/'v2.7.3-dev.8'
sys.path.insert(0,str(BASE));sys.path.insert(0,str(BASE/'tests'))
from reproduce import owners,previous,need,sha
import verify_reserved_scope as scope

def main(parent,candidate,cache,helper,material,native):
    _,groups,leaves,callback,factory,lists=owners()
    callbacks={**callback.defs,**factory.defs,**lists.defs}
    for group in groups:group.verify_final(helper)
    leaves.verify_final(helper)
    for n,row in callbacks.items():
        need(sha(helper/(n[1:-1]+'.smali'))==row['sha256'],'final callback body drift')
    lock=json.loads((HERE/'integration-ownership.json').read_text())
    need(sha(candidate)==lock['approved_mpp'],'approved integrated MPP identity')
    need(sha(HERE/'java/e/e/a/PlaybackTabReturn.java')==lock['source_sha256'],'authoritative playback Java drift')
    for key,root in (('helper',helper),('native',native)):
        for typ,row in lock['owners'][key].items():
            need(sha(root/(typ[1:-1]+'.smali'))==row['after'],'actual playback owner pin '+typ)
    with ZipFile(candidate) as z:
        types=list(previous.prior.bundle_definitions(z))
        need(all(types.count(t)==1 for t in leaves.additions|{t for group in groups for t in group.defs}|set(callbacks)|{'Le/e/a/PlaybackTabReturn;','Le/e/a/PlaybackTabReturn$Card;'}),'absent/duplicate source owner')
        need(not {'Le/e/a/ShortsCallbackFactories;','Le/e/a/ListCallbackFactories;'}&set(types),'compile-only factory leaked')
        with ZipFile(cache/'patches-2.7.2.mpp') as old:
            need(sha(cache/'patches-2.7.2.mpp')==lock['public_parent'],'public parent identity')
            annotation='Lcom/android/tools/r8/annotations/LambdaMethod;'
            need(types.count(annotation)==list(previous.prior.bundle_definitions(old)).count(annotation)==1,'callback debug annotation leak')
        need(hashlib.sha256(z.read('nicoid/method-delta.dex')).hexdigest()==lock['native_sha256'],'native overlay drift')
    scope.NAMES=scope.NAMES+('PlaybackTabReturn','NicoidPopupViewService')
    scope.RX=re.compile(r'(?<![A-Za-z0-9_$])(?:'+'|'.join(scope.NAMES)+r')(?=[$;.\s/"\x27])')
    a=scope.analyze(scope.inventory(helper,native),candidate,helper.parent.parent/'root-1',cache)
    need({k:len(v) for k,v in a.items()}==lock['scope_counts'],'actual playback scope counts')
    need({k:scope.sha(v) for k,v in a.items()}==lock['scope_sha256'],'actual playback ABI/hook/target scope')
    need(dict(collections.Counter(k.split('|')[1][1:-1].split('/')[-1].split('$')[0] for k in a['frozen']))==lock['family_counts'],'nested family inventory')
    need(all(x['jvm_registry']==x['manager_registry'] for x in a['frozen'].values()),'playback registry disagreement')
    print('PASS batch6 73 callbacks and 103 playback/Fragment/service definitions, ABI, incoming hooks and direct targets',flush=True)
if __name__=='__main__':main(*map(Path,sys.argv[1:]))
