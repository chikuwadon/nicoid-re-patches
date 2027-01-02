"""Final actual owner scope; advance exactly the reviewed five definitions."""
from pathlib import Path
from zipfile import ZipFile
import collections,hashlib,json,re,sys
HERE=Path(__file__).resolve().parents[1];REV=HERE.parent
sys.path.insert(0,str(HERE));from compose import prior,need,sha,run,BR,edit
sys.path.insert(0,str(REV/'v2.7.3-dev.8/tests'));import verify_reserved_scope as scope

def main(parent,candidate,cache,helper,material,native):
    lock=json.loads((HERE/'candidate.json').read_text());scopepin=json.loads((REV/'v2.7.3-dev.113/scope.json').read_text())
    need(sha(candidate)==lock['mpp'],'candidate actual SHA')
    old,surface,catalog=prior.owners()
    # All migrated prior source owners retained, not merely the class inventory.
    surface.verify_final(helper);catalog.verify_final(helper);prior.prior107.ShortsComplete(old,prior.prior107.shorts_proofs()).verify_final(helper)
    prior.modern_proof().verify_final(helper);prior.verify_phase5_final(helper,material)
    from compose import final
    final(helper,material)
    integration=json.loads((REV/'v2.7.3-dev.102/integration-ownership.json').read_text())
    for kind,root in (('helper',helper),('native',native)):
        for t,row in integration['owners'][kind].items():
            p=root/(t[1:-1]+'.smali');new=lock['scopes'][kind].get(t)
            if new:
                if t!='Le/e/a/PatchVersion237;':need(new['before']==row['after'],'approved predecessor '+t)
                need(sha(p)==new['after'],'reviewed successor '+t)
            else:need(sha(p)==row['after'],'approved playback unchanged '+t)
        for t,row in lock['scopes'][kind].items():need(sha(root/(t[1:-1]+'.smali'))==row['after'],'exact actual successor '+t)
    need(sha(REV/'v2.7.3-dev.113/java/e/e/a/PlaybackTabReturn.java')==scopepin['source_sha256'],'actual Java owner pin')
    scope.NAMES+=('PlaybackTabReturn','NicoidPopupViewService');scope.RX=re.compile(r'(?<![A-Za-z0-9_$])(?:'+'|'.join(scope.NAMES)+r')(?=[$;.\s/"\x27])')
    inv=scope.inventory(helper,native);a=scope.analyze(inv,candidate,helper.parent.parent/'root-1',cache)
    need({k:len(v) for k,v in a.items()}==scopepin['scope_counts'] and {k:scope.sha(v) for k,v in a.items()}==scopepin['scope_sha256'],'actual successor scope')
    need(dict(collections.Counter(k.split('|')[1][1:-1].split('/')[-1].split('$')[0] for k in a['frozen']))==integration['family_counts'],'frozen families')
    need(all(x['jvm_registry']==x['manager_registry'] for x in a['frozen'].values()) and sum(x['jvm_registry'] for x in a['frozen'].values())==20,'dual registry')
    # Existing State30 writes and glass scope remain exact through cumulative
    # entire-definition hash check plus current owner checks above.
    state='Le/e/a/SelectionD4$State30;';hits=[]
    for (kind,typ),text in inv.items():
        if state+'->' not in text:continue
        for m in scope.M.findall(text):
            for l in m.splitlines():
                if re.match(r'\s*sput-object .*Le/e/a/SelectionD4\$State30;->(?:get|set):Ljava/lang/reflect/Method;',l):hits.append((kind,typ,m.splitlines()[0],l.split('->')[-1]))
    need(set(hits)=={('helper',state,'.method static constructor <clinit>()V',f+':Ljava/lang/reflect/Method;') for f in ('get','set')} and len(hits)==2,'State30 reflection write ownership')
    sys.path.insert(0,str(HERE));from verify_orphan import verify as verify_historical_adapter
    verify_historical_adapter(candidate,helper)
    print('PASS actual 103 frozen-family types, 413 unchanged incoming hooks, 1530 direct targets, 835 unresolved/inherited keys, both registrations and exact UI',flush=True)
if __name__=='__main__':main(*map(Path,sys.argv[1:]))
