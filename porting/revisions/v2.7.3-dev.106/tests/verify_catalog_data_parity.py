"""Run public-parent actual DEX versus candidate actual DEX on host data fixtures.
The unchanged ContentFilter.Rules callback is an explicit boundary double.
"""
import argparse,hashlib,json,os,re,subprocess,sys,tempfile
from pathlib import Path
from zipfile import ZipFile,ZIP_STORED
HERE=Path(__file__).resolve().parent
PUBLIC='b617940948c72e23ea14cc536ff1400ea914a8967e928397958d550eac236c90'
APPROVED='ffda053327d71158eae4c2235fdd86fe1c81638a1db888e508b972b469663171'
PROBE='1543947a8b0c5bb564384d8874865602ec622a9114bd91b746e428cae87ec91e'
HELPER='CatalogData281'
SUPPORT={
 'CatalogReorder98':{'validateOrder(Lorg/json/JSONArray;Ljava/util/List;Ljava/util/List;Ljava/lang/String;)V':('214271975f57de05d7c3c948a7b9deabc4235755c3e7cdcda605357caa39331b','ffa87104796471989fa16c432b3958a109c257acc1700f1d6f29a45024ae404f')},
 'PlaylistCatalogD2':{'normalize(Ljava/lang/String;)Ljava/lang/String;':('d0abff73449e8cc564fb09b11a103e48241d6c3051a4c0e7ba0f2723c346e966','739575427a957baaa6a63e36f8874b8ea61831bf4aacaa793df6ac4886928495')},
 'PlaylistTransfer100':{'dest(Lorg/json/JSONArray;Ljava/lang/String;)Z':('3e7d8ff1a96f7e82398ba9e1f961761d34f57f95d9ee077e4a7c80883ef815c9',)*2,
                         'find(Lorg/json/JSONArray;Ljava/lang/String;)Lorg/json/JSONObject;':('48d838cb783c995dbb06c5867239a563910f797e048362a55c62a244e81ffe7d',)*2},
 'CatalogOrder276':{'validateOrder(Lorg/json/JSONArray;Ljava/util/List;Ljava/util/List;Ljava/lang/String;)V':(None,'c14e0fd93d34dd3ca7f11f95a6a6803d571c299a2d480799faf4a8f7ceacd8a0')},
 'CatalogLogic275':{'normalize(Ljava/lang/String;)Ljava/lang/String;':(None,'97bfca4b206b3912ee494208132c9c9947c661b7722a3136b4b4b147f8cb5b71')}}
M=re.compile(r'(?ms)^\.method [^\n]+\n.*?^\.end method$')
def h(x):return hashlib.sha256(x.encode() if isinstance(x,str) else x).hexdigest()
def sha(p):return h(p.read_bytes())
def need(ok,msg):
 if not ok:raise ValueError(msg)
def run(*a):subprocess.run(list(map(str,a)),check=True)
def project(inp,work,cache,projector,manifest,*,new=False,probe=False):
 work.mkdir();full=work/'actual.dex';actual=work/'actual';target=work/'slice/e/e/a';target.mkdir(parents=True)
 actual_old_support=not new and sha(inp)==PUBLIC
 if probe:
  need(sha(inp)==PROBE,'actual small probe SHA');full.write_bytes(inp.read_bytes())
 else:
  with ZipFile(inp) as z:
   need(z.testzip() is None and len(z.namelist())==len(set(z.namelist())),'MPP integrity')
   full.write_bytes(z.read('nicoid/helpers.mpe'))
 methods={k[7:-1]:v for k,v in manifest['methods'].items()}
 use={k:v for k,v in SUPPORT.items() if not actual_old_support or k not in ('CatalogOrder276','CatalogLogic275')}
 names=set(use)|{'PlaylistCatalogD2$Entry'}|({HELPER} if new else set())
 run('java','-Xmx220m','-cp',cache/'new/*','com.android.tools.smali.baksmali.Main','d','-a','28','-j','1','--classes',','.join('Le/e/a/'+n+';' for n in sorted(names)),full,'-o',actual)
 actual=actual/'e/e/a';need({x.stem for x in actual.glob('*.smali')}==names,'exact projection type inventory')
 for n,pins in use.items():
  p=actual/(n+'.smali');s=p.read_text()
  allm={x.splitlines()[0].split()[-1]:x for x in M.findall(s)}
  chosen={}
  for sig,hs in pins.items():
   v=allm[sig];need(h(v)==hs[0 if actual_old_support else 1],'support actual pin '+n+sig);chosen[sig]=v
  for sig,row in methods.get(n,{}).items():
   v=allm[sig];need(h(v)==row['after' if new else 'before'] and (not new or v==row['bridge']),'target method pin '+n+sig);chosen[sig]=v
  head='\n'.join(next(l for l in s.splitlines() if l.startswith(x)) for x in ('.class ','.super '))
  (target/p.name).write_text(head+'\n\n'+'\n\n'.join(chosen.values())+'\n')
 p=actual/'PlaylistCatalogD2$Entry.smali';need(sha(p)==ENTRY_PIN,'actual Entry pin');(target/p.name).write_bytes(p.read_bytes())
 if new:
  p=actual/(HELPER+'.smali');need(sha(p)==manifest['generated_sha256'],'actual helper pin');(target/p.name).write_bytes(p.read_bytes())
 dex=work/'slice.dex';run('java','-Xmx180m','-cp',cache/'new/*','com.android.tools.smali.smali.Main','a','-a','26','-j','1',work/'slice','-o',dex)
 sys.path.insert(0,str(projector));from enjarify.parsedex import DexFile
 from enjarify.jvm import writeclass
 from enjarify.jvm.optimization import options
 jar=work/'projected.jar';classes=set()
 with ZipFile(jar,'x',ZIP_STORED) as z:
  for c in DexFile(dex.read_bytes()).classes:
   n=c.name.decode('ascii');c.parseData();z.writestr(n+'.class',writeclass.toClassFile(c,options.NONE));classes.add(n)
 need(classes=={'e/e/a/'+n for n in names},'projection program scope')
 return jar

def main():
 p=argparse.ArgumentParser()
 for n in ('baseline','candidate','cache','repo'):p.add_argument(n,type=Path)
 p.add_argument('--probe',action='store_true');p.add_argument('--manifest',type=Path);a=p.parse_args()
 old,new,cache,repo=(getattr(a,n).resolve() for n in ('baseline','candidate','cache','repo'))
 need(sha(old) in (PUBLIC,APPROVED),'baseline pin')
 d=json.loads((a.manifest or HERE.parent/'catalog-data.json').read_text())
 need(d['owner']=='Le/e/a/'+HELPER+';' and d['generated_sha256']==HELPER_PIN,'helper manifest pin')
 sys.path.insert(0,str(repo/'porting/tests'));from current_runtime_regression import test_inputs,CACHE_MANIFEST
 projector=test_inputs(cache,json.loads(CACHE_MANIFEST.read_text()))
 with tempfile.TemporaryDirectory(prefix='catalog-data-real-') as t:
  root=Path(t);o=project(old,root/'old',cache,projector,d);n=project(new,root/'new',cache,projector,d,new=True,probe=a.probe)
  classes=root/'classes';classes.mkdir();api=cache/'deps/api28.jar'
  run('java','-Xmx180m','-jar',cache/'deps/ecj.jar','-8','-nowarn','-proc:none','-cp',api,'-d',classes,HERE/'e/e/a/ContentFilter.java',HERE/'CatalogDataParity.java')
  run('java','-Xmx320m','-Xverify:all','-XX:-ShowCodeDetailsInExceptionMessages','-cp',os.pathsep.join(map(str,[classes,api])),'CatalogDataParity',o,n)
 print('Exact real catalog-data DEX oracle',sha(old),sha(new),flush=True)
ENTRY_PIN='e49f379b6cbe4570f49c6383e33db7efc49d850455c2d9d7fbc39245d73413c6'
HELPER_PIN='083140fdfb740d6246511587909759e7d045860f2c69dae99060c70777f6395a'
if __name__=='__main__':main()
