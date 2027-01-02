"""Check the actual DEX exact changed method set and preserved classes."""
from pathlib import Path
from zipfile import ZipFile
import hashlib,re,json,sys
HERE=Path(__file__).resolve().parents[1]
sys.path.insert(0,str(HERE));from compose import ENGINE,need,sha,edit,BR,CARD,VER,typ
EXPECTED={BR:{'<clinit>()V','install(Ljava/lang/Object;)Z','explicitOther(Ljava/lang/Object;)V','protectsOther(Ljava/lang/Object;)Z'},edit.CONTROLLER:{'explicitPlay248(Ljava/lang/Object;)Z'},edit.BACKUP:{'known(Landroid/content/SharedPreferences;)V'},edit.FRAGMENT:{'a0()V'},VER:{'value()Ljava/lang/String;'}}
def methods(s):return {m.group(1):m.group() for m in re.finditer(r'^\.method [^\n]* ([^\s]+)\n(?s:.*?)^\.end method$',s,re.M)}
def compare(before,after,key):
    a,b=ENGINE.census(before),ENGINE.census(after);names={edit.FRAGMENT} if key=='native' else set(EXPECTED)-{edit.FRAGMENT}
    need(a.keys()==b.keys() and {t for t in a if a[t]!=b[t]}=={typ(n) for n in names},'actual changed definition scope')
    for n in names:
        x,y=((p/(n+'.smali')).read_text() for p in (before,after));m1,m2=map(methods,(x,y));diff={m for m in m1.keys()|m2.keys() if m1.get(m)!=m2.get(m)}
        need(diff==EXPECTED[n],f'exact method scope {n}: {diff}')
        abi=lambda s:set(re.findall(r'^\.(?:class|super|field|implements) .*$',s,re.M)+[m.splitlines()[0] for m in methods(s).values()])
        extra=abi(y)-abi(x);removed=abi(x)-abi(y)
        need(not removed,'ABI removed '+n)
        if n==BR:need(extra=={'.field private static final other:Ljava/util/WeakHashMap;','.method public static explicitOther(Ljava/lang/Object;)V','.method public static protectsOther(Ljava/lang/Object;)Z'},'unexpected Java ABI additions')
        else:need(not extra,'ABI mutation '+n)
    print('PASS exact owner/ABI/method scope '+key,flush=True)

def main(base,candidate,work):
    with ZipFile(base) as a,ZipFile(candidate) as b:
        need(a.namelist()==b.namelist() and b.testzip() is None,'archive inventory/integrity')
        need({n for n in a.namelist() if a.read(n)!=b.read(n)}=={'nicoid/helpers.mpe','nicoid/method-delta.dex','META-INF/MANIFEST.MF'},'archive delta')
    for key in ('helper','native'):compare(work/('before-'+key),work/('overlay-'+key)/'after',key)
    h=work/'overlay-helper/after/e/e/a';n=work/'overlay-native/after/com/sauzask/nicoid'
    bridge=methods((h/'PlaybackTabReturn.smali').read_text());install=bridge['install(Ljava/lang/Object;)Z'];explicit=bridge['explicitOther(Ljava/lang/Object;)V']
    need('->matches(' in install and '"E0"' in install and '"G0"' in install and '->put(' in install,'cross-video gate')
    need('->stopSelf()V' in explicit and '->pending:' in explicit,'explicit selection handoff only')
    need('->stopSelf()V' not in install,'quiet mount may not stop service')
    need('->protectsOther(' in (n/'NicoidVideoFragment.smali').read_text(),'receiver protection')
    need((h/'PlaybackTabReturn$Card.smali').read_bytes()==(work/'before-helper/e/e/a/PlaybackTabReturn$Card.smali').read_bytes(),'approved same-video Card')
    print('PASS exact unchanged resources, registries, Card, loader and all unmodified DEX types',flush=True)
if __name__=='__main__':main(*map(Path,sys.argv[1:]))
