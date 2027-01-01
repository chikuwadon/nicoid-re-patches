"""Compare actual DEX order validation and state guard; no Android UI simulation."""
from pathlib import Path
from zipfile import ZipFile, ZIP_STORED
import argparse,hashlib,json,os,re,subprocess,sys,tempfile

HERE=Path(__file__).resolve().parent
OLD_PINS={'b617940948c72e23ea14cc536ff1400ea914a8967e928397958d550eac236c90',
          'eb45129339b9415ae3bc75f149b01e056750645f4dae23b137fbb1d46a4efd37'}
PROBE_PIN='2b44875490eea12896e0dd7ef25d53431f9bfa2cc8563489d296c07f1ea317db'
TARGETS={'CatalogReorder98':{'validateOrder(Lorg/json/JSONArray;Ljava/util/List;Ljava/util/List;Ljava/lang/String;)V':'214271975f57de05d7c3c948a7b9deabc4235755c3e7cdcda605357caa39331b'},
         'PlaylistCatalogD2':{'normal(Le/e/a/CatalogReorder98;)Z':'99ca801e3571ce8c4d40673e392fadfcbb73ae2fde4552114e62e959e695b479'}}
HELPER='CatalogOrder276'; HELPER_PIN='78d026db518891d7d4a4646ca7a1d323c85485cc84ca0def680bee10862c9318'
FIELDS=['.field editing:Z','.field saving:Z','.field selecting:Z']
CTOR=""".method constructor <init>()V
    .registers 1
    invoke-direct {p0}, Ljava/lang/Object;-><init>()V
    return-void
.end method"""
METHOD=re.compile(r'(?ms)^\.method [^\n]+\n.*?^\.end method')
def sha(p):return hashlib.file_digest(Path(p).open('rb'),'sha256').hexdigest()
def h(s):return hashlib.sha256(s.encode()).hexdigest()
def need(ok,msg):
    if not ok:raise AssertionError(msg)
def run(*args):subprocess.run(list(map(str,args)),check=True)

def project(path,side,cache,projector,is_new,manifest,probe=False):
    side.mkdir();dex=side/'full.dex';actual=side/'actual';target=side/'slice/e/e/a';target.mkdir(parents=True)
    if probe:
        need(sha(path)==PROBE_PIN,'unreviewed small actual DEX probe');dex.write_bytes(path.read_bytes())
    else:
        with ZipFile(path) as z:
            need(z.testzip() is None and len(set(z.namelist()))==len(z.namelist()),'MPP integrity')
            dex.write_bytes(z.read('nicoid/helpers.mpe'))
    names=set(TARGETS)|({HELPER} if is_new else set())
    run('java','-Xmx220m','-cp',cache/'new/*','com.android.tools.smali.baksmali.Main','d','-a','28','-j','1','--classes',','.join('Le/e/a/'+n+';' for n in sorted(names)),dex,'-o',actual)
    actual=actual/'e/e/a'
    need({f.stem for f in actual.glob('*.smali')}==names,'actual class inventory drift')
    evidence={}
    for owner,wants in TARGETS.items():
        f=actual/(owner+'.smali');s=f.read_text();lines=s.splitlines()
        chosen={}
        for m in METHOD.findall(s):
            sig=m.splitlines()[0].rsplit(' ',1)[-1]
            if sig not in wants:continue
            need(sig not in chosen,'duplicate actual method');chosen[sig]=m
        need(chosen.keys()==wants.keys(),'missing actual method')
        for sig,m in chosen.items():
            row=manifest['methods']['Le/e/a/'+owner+';'][sig]
            need(row['before']==wants[sig],'manifest before pin drift')
            if is_new:
                need(m==row['bridge'] and h(m)==row['after'] and m.count('Le/e/a/'+HELPER+';->')==1,'exact bridge drift')
            else:need(h(m)==row['before'],'exact old actual method drift')
            evidence[owner+'->'+sig]=h(m)
        cl=next(l for l in lines if l.startswith('.class '));su=next(l for l in lines if l.startswith('.super '))
        need(cl.endswith(' Le/e/a/'+owner+';') and su=='.super Ljava/lang/Object;','class boundary')
        parts=[cl,su]
        if owner=='CatalogReorder98':
            need(all(lines.count(v)==1 for v in FIELDS),'actual host data field drift')
            parts+=FIELDS+[CTOR]
        parts+=list(chosen.values())
        (target/f.name).write_text('\n\n'.join(parts)+'\n')
    if is_new:
        p=actual/(HELPER+'.smali')
        need(sha(p)==HELPER_PIN==manifest['generated_sha256'],'actual helper integrity drift')
        (target/p.name).write_bytes(p.read_bytes())
    dex=side/'projection.dex'
    run('java','-Xmx160m','-cp',cache/'new/*','com.android.tools.smali.smali.Main','a','-a','26','-j','1',side/'slice','-o',dex)
    sys.path.insert(0,str(projector))
    from enjarify.parsedex import DexFile
    from enjarify.jvm import writeclass
    from enjarify.jvm.optimization import options
    jar=side/'projected.jar';classes=set()
    with ZipFile(jar,'x',ZIP_STORED) as z:
        for cl in DexFile(dex.read_bytes()).classes:
            n=cl.name.decode('ascii');cl.parseData();z.writestr(n+'.class',writeclass.toClassFile(cl,options.NONE));classes.add(n)
    need(classes=={'e/e/a/'+n for n in names},'host program scope drift')
    return jar,evidence

def main():
    a=argparse.ArgumentParser()
    for name in ('baseline','candidate','cache','repo'):a.add_argument(name,type=Path)
    a.add_argument('--probe',action='store_true');a.add_argument('--self-check',action='store_true');a.add_argument('--manifest',type=Path)
    args=a.parse_args()
    base,candidate,cache,repo=(getattr(args,n).resolve() for n in ('baseline','candidate','cache','repo'))
    need(sha(base) in OLD_PINS,'unreviewed baseline')
    need(not (args.probe and args.self_check),'conflicting mode')
    mf=args.manifest or (HERE/'catalog-order.json' if (HERE/'catalog-order.json').is_file() else HERE.parent/'catalog-order.json')
    d=json.loads(mf.read_text())
    need(d['owner']=='Le/e/a/'+HELPER+';' and d['generated_sha256']==HELPER_PIN,'owner manifest drift')
    sys.path.insert(0,str(repo/'porting/tests'))
    from current_runtime_regression import test_inputs,CACHE_MANIFEST
    projector=test_inputs(cache,json.loads(CACHE_MANIFEST.read_text()))
    with tempfile.TemporaryDirectory(prefix='nre-catalog-order-') as td:
        p=Path(td)
        old,op=project(base,p/'old',cache,projector,False,d)
        new,np=project(candidate,p/'new',cache,projector,not args.self_check,d,args.probe)
        dst=p/'tests';dst.mkdir()
        api=cache/'deps/api28.jar'
        run('java','-Xmx180m','-jar',cache/'deps/ecj.jar','-8','-nowarn','-proc:none','-cp',api,'-d',dst,HERE/'CatalogOrderParity.java')
        run('java','-Xmx240m','-cp',os.pathsep.join(map(str,(dst,api))),'CatalogOrderParity',old,new,str(not args.self_check).lower())
        print('Catalog-order exact actual DEX old/new pins',sha(base),sha(candidate),json.dumps(op,sort_keys=True),json.dumps(np,sort_keys=True))
if __name__=='__main__':main()
