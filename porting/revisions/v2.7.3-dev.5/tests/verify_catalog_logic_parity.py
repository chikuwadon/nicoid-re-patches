"""Project actual catalog DEX methods; compare their exact semantics on host JVM.

The approved dev.4 and public 2.7.2 contain the same seven pre-migration
method bodies. The host-only minimal constructor injects four exact final
fields; it does not stand in for the Android UI constructor or rendering.
No fixture classes are included in delivered MPP.
"""
from pathlib import Path
from zipfile import ZipFile,ZIP_STORED
import argparse,hashlib,json,os,re,subprocess,sys,tempfile

HERE=Path(__file__).resolve().parent
OLD_PINS={
 'b617940948c72e23ea14cc536ff1400ea914a8967e928397958d550eac236c90':'public 2.7.2',
 '79eb3d24b9cf9e67244b1463d9dc7bddf30b2a05421ab7efee6307c70097f2a6':'approved 2.7.3-dev.4'
}
# Fixed before-body checks independent of the mutable candidate manifest.
TARGETS={
 'PlaylistCatalogD2':{
  'fold(Ljava/lang/String;)Ljava/lang/String;':'330691a41d55323282d07be71eed5da0baeffe76666f00463fbaf6605a88ab40',
  'match(Ljava/lang/String;Ljava/lang/String;)Z':'237f0880cf0f1e2e8396072b61acc31581891807028faba5baa402f1fe4f639d',
  'normalize(Ljava/lang/String;)Ljava/lang/String;':'d0abff73449e8cc564fb09b11a103e48241d6c3051a4c0e7ba0f2723c346e966',
  'outside(II)I':'9476d0a7934f8919a896726a0bb6b214b0e751608227c03ff2bfa3e8a3c17dda',
  'tailPadding(IIIIZ)I':'ea8c0bc2e4409dce22748a0fd0a5c63b437fffeac3300f776ef2050f82b3169a'},
 'CatalogReorder98':{
  'changed()Z':'d775bbfabfde37415fe338a65a84e12a703ca23f2f17b9a4fa91c60870e9d951',
  'currentGroup()Ljava/lang/String;':'fa7e389ef3c5baefd5a6cd99e3b481e1580543f887ea8b38cda334b6481053fb'}
}
HELPER='CatalogLogic275'
HELPER_SHA='5700fbb9602d785845b2ffc293e3c97f4cf226f74df86121c10ebfbfcad86b34'
PROBE_SHA='98fab84ce57bc7fc8f1e63732cc6af20b4a3233a7252eb472df6a22f61106e58'
FIELDS=['.field final owner:Ljava/lang/String;','.field final moves:Ljava/util/LinkedHashMap;',
        '.field final shown:Ljava/util/ArrayList;','.field final original:Ljava/util/ArrayList;']
CTOR='''# Test-only: inject the four existing actual fields, omit unrelated UI initialization.
.method constructor <init>(Ljava/lang/String;Ljava/util/LinkedHashMap;Ljava/util/ArrayList;Ljava/util/ArrayList;)V
    .registers 5
    invoke-direct {p0}, Ljava/lang/Object;-><init>()V
    iput-object p1, p0, Le/e/a/CatalogReorder98;->owner:Ljava/lang/String;
    iput-object p2, p0, Le/e/a/CatalogReorder98;->moves:Ljava/util/LinkedHashMap;
    iput-object p3, p0, Le/e/a/CatalogReorder98;->shown:Ljava/util/ArrayList;
    iput-object p4, p0, Le/e/a/CatalogReorder98;->original:Ljava/util/ArrayList;
    return-void
.end method'''
METHOD=re.compile(r'(?ms)^\.method [^\n]+\n.*?^\.end method')
def need(ok,msg):
    if not ok:raise AssertionError(msg)
def sha(p):return hashlib.file_digest(p.open('rb'),'sha256').hexdigest()
def h(s):return hashlib.sha256(s.encode()).hexdigest()
def run(*args):subprocess.run(list(map(str,args)),check=True)

def project(path,side,cache,projector,is_new,manifest,probe=False):
    side.mkdir()
    dex=side/'full.dex';actual=side/'actual';slice_dir=side/'slice/e/e/a';slice_dir.mkdir(parents=True)
    if probe:
        need(sha(path)==PROBE_SHA,'unreviewed local method probe')
        dex.write_bytes(path.read_bytes())
    else:
        with ZipFile(path) as z:
            need(z.testzip() is None and len(set(z.namelist()))==len(z.namelist()),'MPP integrity')
            dex.write_bytes(z.read('nicoid/helpers.mpe'))
    names=set(TARGETS)|({HELPER} if is_new else set())
    run('java','-Xmx220m','-cp',cache/'new/*','com.android.tools.smali.baksmali.Main',
        'd','-a','28','-j','1','--classes',','.join('Le/e/a/'+n+';' for n in sorted(names)),dex,'-o',actual)
    actual=actual/'e/e/a'
    need({f.stem for f in actual.glob('*.smali')}==names,'actual type inventory drift')
    proof={}
    for owner,wants in TARGETS.items():
        f=actual/(owner+'.smali');text=f.read_text();lines=text.splitlines()
        chosen={}
        for method in METHOD.findall(text):
            sig=method.splitlines()[0].rsplit(' ',1)[-1]
            if sig not in wants:continue
            need(sig not in chosen,'duplicate method '+sig)
            chosen[sig]=method
        need(chosen.keys()==wants.keys(),'missing actual method')
        for sig,m in chosen.items():
            decl=manifest['methods']['Le/e/a/'+owner+';'][sig]
            need(decl['before']==wants[sig],'old method manifest pin drift')
            if is_new:
                need(m==decl['bridge'] and h(m)==decl['after'] and m.count('Le/e/a/'+HELPER+';->')==1,
                     'unreviewed bridge body '+owner+'->'+sig)
            else:
                need(h(m)==wants[sig],'old actual method pin drift '+owner+'->'+sig)
            proof[owner+'->'+sig]=h(m)
        cl=next(l for l in lines if l.startswith('.class '));su=next(l for l in lines if l.startswith('.super '))
        need(cl.endswith(' Le/e/a/'+owner+';') and su=='.super Ljava/lang/Object;','class boundary')
        parts=[cl,su]
        if owner=='CatalogReorder98':
            need(all(lines.count(x)==1 for x in FIELDS),'actual catalog field declaration drift')
            parts+=FIELDS+[CTOR]
        parts+=list(chosen.values())
        (slice_dir/f.name).write_text('\n\n'.join(parts)+'\n')
    if is_new:
        f=actual/(HELPER+'.smali')
        need(sha(f)==HELPER_SHA==manifest['generated_sha256'],'actual helper definition drift')
        (slice_dir/f.name).write_bytes(f.read_bytes())
    reduced=side/'projection.dex'
    run('java','-Xmx160m','-cp',cache/'new/*','com.android.tools.smali.smali.Main',
        'a','-a','26','-j','1',side/'slice','-o',reduced)
    sys.path.insert(0,str(projector))
    from enjarify.parsedex import DexFile
    from enjarify.jvm import writeclass
    from enjarify.jvm.optimization import options
    jar=side/'projected.jar';classes=set()
    with ZipFile(jar,'x',ZIP_STORED) as z:
        for cl in DexFile(reduced.read_bytes()).classes:
            n=cl.name.decode('ascii');cl.parseData();z.writestr(n+'.class',writeclass.toClassFile(cl,options.NONE))
            classes.add(n)
    need(classes=={'e/e/a/'+n for n in names},'projected host class inventory drift')
    return jar,proof

def main():
    ap=argparse.ArgumentParser()
    ap.add_argument('baseline',type=Path);ap.add_argument('candidate',type=Path)
    ap.add_argument('cache',type=Path);ap.add_argument('repo',type=Path)
    ap.add_argument('--probe',action='store_true');ap.add_argument('--self-check',action='store_true')
    ap.add_argument('--manifest',type=Path)
    a=ap.parse_args()
    base,cand,cache,repo=(getattr(a,n).resolve() for n in ('baseline','candidate','cache','repo'))
    need(sha(base) in OLD_PINS,'unreviewed baseline MPP')
    need(not (a.probe and a.self_check),'contradictory fixture mode')
    mp=a.manifest or (HERE/'catalog-logic.json' if (HERE/'catalog-logic.json').is_file() else HERE.parent/'catalog-logic.json')
    manifest=json.loads(mp.read_text())
    need(manifest['owner']=='Le/e/a/'+HELPER+';' and manifest['generated_sha256']==HELPER_SHA,'helper ownership drift')
    sys.path.insert(0,str(repo/'porting/tests'))
    from current_runtime_regression import test_inputs,CACHE_MANIFEST
    projector=test_inputs(cache,json.loads(CACHE_MANIFEST.read_text()))
    with tempfile.TemporaryDirectory(prefix='nre-catalog-logic-') as td:
        d=Path(td);old,oldproof=project(base,d/'old',cache,projector,False,manifest)
        new,newproof=project(cand,d/'new',cache,projector,not a.self_check,manifest,a.probe)
        classes=d/'test';classes.mkdir()
        run('java','-Xmx160m','-jar',cache/'deps/ecj.jar','-8','-nowarn','-proc:none','-d',classes,HERE/'CatalogLogicParity.java')
        run('java','-Xmx200m','-cp',classes,'CatalogLogicParity',old,new,str(not a.self_check).lower())
        print('Catalog logic Oracle',OLD_PINS[sha(base)],sha(base),'candidate',sha(cand),'old exact pins',json.dumps(oldproof,sort_keys=True))
        print('Catalog logic new exact pins',json.dumps(newproof,sort_keys=True))
if __name__=='__main__':main()
