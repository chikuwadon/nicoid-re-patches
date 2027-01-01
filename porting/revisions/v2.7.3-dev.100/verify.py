"""Compare actual accepted and candidate DEX definitions; optionally check applied APK."""
import argparse, re, tempfile
from pathlib import Path
from zipfile import ZipFile
from reproduce import previous, need, run, KEYS, HELPER, NATIVE, READY, RETURN, SERVICE, VER, ADDED

EXPECTED={
    HELPER:{'snapshot(Z)V','parkD7(Z)Z','install(Le/e/a/VideoTabInlineController248$Request;Landroid/os/Bundle;)V','quietMountReturn(Ljava/lang/Object;)Z','reloadPassiveReturn(Ljava/lang/Object;)V'},
    VER:{'value()Ljava/lang/String;'}, SERVICE:{'a(Z)V','onStartCommand(Landroid/content/Intent;II)I'}, NATIVE:{'a0()V'}, READY:{'run()V'}, RETURN:{'reuseLoader(Ljava/lang/Object;)Z'},
}
def methods(s):
    return {m.group(1):m.group() for m in re.finditer(r'^\.method [^\n]* ([^\s]+)\n(?s:.*?)^\.end method$',s,re.M)}
def disassemble(path,entry,root,types,cp):
    with ZipFile(path) as z: dex=z.read(entry)
    tmp=root.parent/(root.name+'.dex');tmp.write_bytes(dex)
    api={'035':'23','037':'24','038':'26','039':'28'}[dex[4:7].decode()]
    run('java','-Xmx600m','-cp',cp,previous.prior.BAK,'d','-a',api,'-j','2','--classes',','.join(types),tmp,'-o',root)
def verify(accepted,candidate,cache,apk=None):
    cp=previous.prior.ensure(cache)
    names_by_key={'helper':{HELPER,RETURN,VER},'native':{NATIVE,READY,SERVICE}}
    with tempfile.TemporaryDirectory() as t:
        area=Path(t)
        with ZipFile(accepted) as a,ZipFile(candidate) as b:
            need(set(a.namelist())==set(b.namelist()),'MPP member set')
            changed={n for n in a.namelist() if a.read(n)!=b.read(n)}
            print('Changed MPP members:',sorted(changed))
            need(changed=={*KEYS.values(),'classes.dex','app/nicoid/patches/LegacyOkHttpPrune262.class','META-INF/MANIFEST.MF'},'Unexpected MPP member change')
        for key,names in names_by_key.items():
            types={'L'+n+';' for n in names}
            disassemble(accepted,KEYS[key],area/('old-'+key),types,cp)
            disassemble(candidate,KEYS[key],area/('new-'+key),types|(ADDED if key=='helper' else set()),cp)
            for n in sorted(names):
                old=methods((area/('old-'+key)/(n+'.smali')).read_text())
                new=methods((area/('new-'+key)/(n+'.smali')).read_text())
                diff={m for m in old.keys()|new.keys() if old.get(m)!=new.get(m)}
                if n in EXPECTED: need(diff==EXPECTED[n],f'{n}: unexpected diff {diff}')
                else: need(bool(diff),f'{n}: no diff')
                print(n,sorted(diff))
            if key=='native':
                original=methods((area/'old-native'/(NATIVE+'.smali')).read_text())
                fixed=methods((area/'new-native'/(NATIVE+'.smali')).read_text())
                match='a(Landroid/view/LayoutInflater;Landroid/view/ViewGroup;Landroid/os/Bundle;)Landroid/view/View;'
                need(original[match]==fixed[match],'native onCreateView fingerprint changed')
        bridge=(area/'new-helper/e/e/a/PlaybackTabReturn.smali').read_text()
        card=(area/'new-helper/e/e/a/PlaybackTabReturn$Card.smali').read_text()
        for token in ('quietMountReturn','matches','E0','G0','videoLayout','pending','WeakReference'):
            need(token in bridge,'missing bridge hook '+token)
        for token in ('glassPref27','PlaybackReturn;->open','reloadPassiveReturn','removeCallbacks','postDelayed'):
            need(token in card,'missing card hook '+token)
        if apk:
            required={'L'+n+';' for n in {HELPER,RETURN,NATIVE,READY,SERVICE}}|ADDED
            seen=set()
            with ZipFile(apk) as z:
                entries=[n for n in z.namelist() if re.fullmatch(r'classes(?:\d+)?\.dex',n)]
            for idx,entry in enumerate(entries):
                root=area/('apk-'+str(idx));disassemble(apk,entry,root,required-seen,cp)
                for f in root.rglob('*.smali'):
                    name='L'+f.relative_to(root).as_posix()[:-6]+';'
                    need(name not in seen,'duplicate output class '+name);seen.add(name)
                    body=f.read_text()
                    if name not in ADDED: need('PlaybackTabReturn;->' in body,'missing applied APK hook '+name)
                if seen==required:break
            need(seen==required,'missing applied APK definitions '+str(required-seen))
    print('PASS actual DEX method scopes, preserved native fingerprint, bridge and applied APK hooks')
if __name__=='__main__':
    parser=argparse.ArgumentParser();parser.add_argument('accepted',type=Path);parser.add_argument('candidate',type=Path);parser.add_argument('cache',type=Path);parser.add_argument('--apk',type=Path)
    a=parser.parse_args();verify(a.accepted.resolve(),a.candidate.resolve(),a.cache.resolve(),a.apk.resolve() if a.apk else None)
