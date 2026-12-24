"""Construct a private validation bundle from the pinned public 2.6.3 artifact. No stock APK is distributed."""
from pathlib import Path as P
import argparse,copy,hashlib,shutil,subprocess,sys,tempfile,zipfile,json
HERE=P(__file__).resolve().parent
BASE="1483abb8db01e9bd3f6eb45b4a0722ecb2379659855be1d5312ed8dd5027ea69"
VERSION="2.6.4-dev.2"
REG='app/nicoid/patches/LegacyOkHttpPrune262'
GAME='e/e/a/internal/survival/'
TARGET=['e/e/a/BikeRunSelector','e/e/a/BikeRunSelector$Choice','e/e/a/PatchVersion237']
def sha(b):return hashlib.sha256(b).hexdigest()
def must(x,msg):
 if not x:raise ValueError(msg)
def once(t,a,b):
 must(t.count(a)==1,"source anchor count "+str(a));return t.replace(a,b,1)
def call(*x):subprocess.run([str(k) for k in x],check=True)
def bind(s):
 f=s/(TARGET[0]+'.smali');t=f.read_text()
 t=once(t,'const/4 v1, 0x3\n\n    new-array v1','const/4 v1, 0x4\n\n    new-array v1')
 a='    new-instance v4, Le/e/a/BikeRunSelector$Choice;'
 t=once(t,a,'    const/4 v2, 0x3\n\n    const-string v3, "サバイバル v2.0"\n\n    aput-object v3, v1, v2\n\n'+a)
 f.write_text(t)
 f=s/(TARGET[1]+'.smali');t=f.read_text()
 t=once(t,'const/4 v0, 0x2\n\n    if-gt p2','const/4 v0, 0x3\n\n    if-gt p2')
 t=once(t,'    :cond_19\n    invoke-static','    :cond_19\n    const/4 p0, 0x2\n\n    if-eq p2, p0, :oldest\n\n    invoke-static {v0}, Le/e/a/internal/survival/Survival;->open(Landroid/app/Activity;)V\n\n    return-void\n\n    :oldest\n    invoke-static')
 f.write_text(t)
 f=s/(TARGET[2]+'.smali');f.write_text(once(f.read_text(),'"2.6.3"','"'+VERSION+'"'))
def build(base,tools,out,repo):
 must(sha(base.read_bytes())==BASE,'invalid stable input')
 rev=repo/'porting/revisions';prior=rev/'v2.6.3-dev.9'
 pins=json.loads((rev/'v2.6.3-dev.4/inputs.json').read_text())
 used={k:v for k,v in pins.items() if k.startswith('new/') or k in ('deps/ecj.jar','deps/api28.jar','deps/r8.jar')}
 for name,pin in used.items():must(sha((tools/name).read_bytes())==pin['sha256'],'tool digest '+name)
 cp=':'.join(str(tools/n) for n in pins if n.startswith('new/'))
 ecj=tools/'deps/ecj.jar';sdk=tools/'deps/api28.jar';r8=tools/'deps/r8.jar'
 jdk=P(shutil.which('java')).resolve().parent.parent
 java=['java','-XX:ActiveProcessorCount=1','-XX:+UseSerialGC']
 out.parent.mkdir(parents=True,exist_ok=True)
 with tempfile.TemporaryDirectory(dir=out.parent) as td,zipfile.ZipFile(base) as z:
  w=P(td)
  def comp(v,to,classpath,*src):call(*java,'-Xmx200m','-jar',ecj,v,'-encoding','UTF-8','-nowarn','-proc:none','-cp',classpath,'-d',to,*src)
  def sm(what,*argv):call(*java,'-Xmx200m','-cp',cp,'com.android.tools.smali.'+what+'.Main',*argv)
  def unpack(name,old,tree,targets,api):
   old.write_bytes(z.read(name));descs=','.join('L'+x+';' for x in targets)
   sm('baksmali','d','-a',api,'-j','1','--classes',descs,old,'-o',tree)
   must({p.relative_to(tree).as_posix()[:-6] for p in tree.rglob('*.smali')}==set(targets),'incomplete target extraction')
  def merge(src,tree,api,repl,add,name):
   donor=w/(name+'-donor.dex');sm('smali','a','-a',api,'-j','1',tree,'-o',donor)
   cfg=w/(name+'.tsv');cfg.write_text(''.join('L'+d+';\t'+k+'\n' for k,items in [('replace',repl),('add',add)] for d in sorted(items)))
   f=w/(name+'-new.dex');call(*java,'-Xmx450m','-cp',str(w/'overlay')+':'+cp,'OverlayDex9',api,src,donor,cfg,f)
   b=f.read_bytes();must(b[:8]==src.read_bytes()[:8],'DEX API drift');return b
  comp('-17',w/'overlay',cp,prior/'OverlayDex9.java')
  stubs=sorted((HERE/'compile-only').glob('*.java'));comp('-8',w/'stub',sdk,*stubs)
  comp('-8',w/'classes',str(sdk)+':'+str(w/'stub'),*sorted((HERE/'src').glob('*.java')))
  files=sorted((w/'classes').rglob('*.class'))
  must(files and all(p.relative_to(w/'classes').as_posix().startswith(GAME) for p in files),'compile-only leakage')
  (w/'d8').mkdir()
  call(*java,'-Xmx260m','-cp',r8,'com.android.tools.r8.D8','--release','--min-api','26','--thread-count','1','--lib',jdk,'--lib',sdk,'--classpath',w/'stub','--output',w/'d8',*files)
  sm('baksmali','d','-a','26','-j','1',w/'d8/classes.dex','-o',w/'game')
  adds=sorted(p.relative_to(w/'game').as_posix()[:-6] for p in (w/'game').rglob('*.smali'))
  must(all(n.startswith(GAME) for n in adds) and GAME+'Survival' in adds,'unexpected game inventory')
  h=w/'old.dex';ht=w/'helper';unpack('nicoid/helpers.mpe',h,ht,TARGET,'28');bind(ht)
  shutil.copytree(w/'game',ht,dirs_exist_ok=True)
  root=w/'root.dex';rt=w/'patcher';unpack('classes.dex',root,rt,[REG],'26')
  # Read the whole effective stable allowlist locally for both transports, adding only the new types.
  sys.path.insert(0,str(prior));import registry
  rf=rt/(REG+'.smali');s=rf.read_text();initial,current,gate=registry.inspect(s)
  ds=['L'+n+';' for n in adds];must(len(current)==1347 and not set(ds)&current,'stable registry inventory')
  delta=''.join('    const-string v3, "'+n+'"\n\n    invoke-virtual {v0, v3}, Ljava/util/TreeSet;->add(Ljava/lang/Object;)Z\n\n' for n in ds)
  rf.write_text(s[:gate]+delta+s[gate:]);must(registry.inspect(rf.read_text())[1]==current|set(ds),'Android registry mismatch')
  old=w/'old.class';old.write_bytes(z.read(REG+'.class'))
  for key,lst in [('initial',initial),('effective',sorted(current)),('adds',ds)]:(w/key).write_text('\n'.join(lst)+'\n')
  exp=['--add-exports','java.base/jdk.internal.org.objectweb.asm=ALL-UNNAMED','--add-exports','java.base/jdk.internal.org.objectweb.asm.tree=ALL-UNNAMED']
  call(*java,'-Xmx180m','-jar',ecj,'-17','-nowarn','-proc:none',*exp,'-d',w/'registry',prior/'Registry9.java')
  desktop=w/'new.class';call(*java,'-Xmx180m',*exp,'-cp',w/'registry','Registry9',old,desktop,w/'initial',w/'effective',w/'adds')
  hb=merge(h,ht,'28',TARGET,adds,'h');rb=merge(root,rt,'26',[REG],[],'r')
  must(rb[:8]==b'dex\n038\0' and hb[:8]==b'dex\n039\0','DEX format')
  must(int.from_bytes(hb[88:92],'little')<=65536-8192,'method reserve')
  mf=once(z.read('META-INF/MANIFEST.MF'),b'Version: 2.6.3\r\n',b'Version: '+VERSION.encode()+b'\r\n')
  mods={'META-INF/MANIFEST.MF':mf,'classes.dex':rb,'nicoid/helpers.mpe':hb,REG+'.class':desktop.read_bytes()}
  inter=w/'candidate.mpp'
  with zipfile.ZipFile(inter,'w') as dst:
   for e in z.infolist():dst.writestr(copy.copy(e),mods.get(e.filename,z.read(e)),compresslevel=9)
  with zipfile.ZipFile(inter) as dst:
   must(dst.testzip() is None and dst.namelist()==z.namelist() and len(dst.namelist())==140,'archive entries')
   must({n for n in dst.namelist() if z.read(n)!=dst.read(n)}==set(mods),'archive modifications')
  lock=HERE/'candidate.sha256'
  if lock.is_file():must(sha(inter.read_bytes())==lock.read_text().split()[0], 'candidate digest differs from frozen source')
  inter.replace(out)
  print('Private validation bundle:',VERSION,sha(out.read_bytes()),out.stat().st_size,len(adds),'added types')
if __name__=='__main__':
 p=argparse.ArgumentParser(description=__doc__)
 for n in ['base','tools','output']:p.add_argument(n,type=P)
 p.add_argument('--repo',type=P,default=HERE.parents[2])
 a=p.parse_args();build(a.base.resolve(),a.tools.resolve(),a.output.resolve(),a.repo.resolve())
