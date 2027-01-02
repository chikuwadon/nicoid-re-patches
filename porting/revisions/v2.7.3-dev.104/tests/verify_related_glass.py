"""Executed actual old/current glass-tab DEX projection, controlled View boundaries.

Public parent and candidate are supplied by canonical verifier. A local actual
D8 probe may contain only the reviewed pair (explicit --probe); production
verifies every selected owner from the actual candidate MPP. No private
historical MPP input, no test class or stub is packaged into the app.
"""
import argparse,hashlib,json,re,subprocess,sys,tempfile
from pathlib import Path
from zipfile import ZipFile,ZIP_STORED
M=re.compile(r'(?ms)^\.method [^\n]+\n.*?^\.end method$')
NS={
 'UiDialogs':['glassTabInset33','owner','glassPref27','glassListPadding33','glassTopOwner7','glassInfoRaise37','glassInlineChild35','glassVisibleList25','glassStatic24'],
 'PageGlass257':['host','playback'],'MultiTabPlacement':['tabAtBottom'],
 'SelectionSurface263':['selected','reserve','restore','margin']}
MATERIAL=('PlaybackTabGlass316','PlaybackTabGlass316$Search')
HELPER='RelatedTabGlass280'
KEY='UiDialogs->glassTabInset33(Landroid/app/Activity;Landroid/view/View;II)I'
STUBS=Path(__file__).resolve().with_name('related-glass')
def need(x,msg):
 if not x:raise ValueError(msg)
def h(b):return hashlib.sha256(b).hexdigest()
def sha(p):return hashlib.file_digest(p.open('rb'),'sha256').hexdigest()
def run(*a):subprocess.run(list(map(str,a)),check=True)
def dex_slice(data,out,types,cache):
 out.mkdir();raw=out/'raw.dex';raw.write_bytes(data)
 run('java','-Xmx220m','-cp',str(cache/'new/*'),'com.android.tools.smali.baksmali.Main','d','-a','28','-j','1','--classes',','.join('Le/e/a/'+n+';' for n in types),raw,'-o',out/'decoded')
 result=out/'decoded/e/e/a'
 need({x.stem for x in result.glob('*.smali')}==set(types),'actual owner extraction incomplete')
 return result
def payload(mpp,n):
 with ZipFile(mpp) as z:
  need(z.testzip() is None and len(z.namelist())==len(set(z.namelist())),'MPP CRC or duplicate')
  return z.read(n)
def extract(mpp,d,types,cache,material=False):
 return dex_slice(payload(mpp,'nicoid/material-slider.mpe' if material else 'nicoid/helpers.mpe'),d,types,cache)
def methods(p,cls,names):
 s=(p/(cls+'.smali')).read_text();m=[b for b in M.findall(s) if b.splitlines()[0].split()[-1].split('(')[0] in names]
 need(set(names)=={b.splitlines()[0].split()[-1].split('(')[0] for b in m},'projection method inventory '+cls)
 return m
def project(work,src,material,cache,DexFile,writeclass,options,new=False):
 out=work/'slice/e/e/a';out.mkdir(parents=True);pins={}
 for cls,names in NS.items():
  rows=methods(src,cls,names)
  pins.update({cls+'->'+b.splitlines()[0].split()[-1]:h(b.encode()) for b in rows})
  superc='Landroid/graphics/drawable/InsetDrawable;' if cls=='SelectionSurface263' else 'Ljava/lang/Object;'
  # Constructor shell only in this local test projection so the actual
  # selection-reserve method sees instanceof the existing drawable type.
  extra='.method public constructor <init>()V\n    .registers 1\n    invoke-direct {p0}, Landroid/graphics/drawable/InsetDrawable;-><init>()V\n    return-void\n.end method' if cls=='SelectionSurface263' else ''
  (out/(cls+'.smali')).write_text('.class public Le/e/a/'+cls+';\n.super '+superc+'\n\n'+extra+'\n\n'+'\n\n'.join(rows)+'\n')
 for cls in MATERIAL:(out/(cls+'.smali')).write_bytes((material/(cls+'.smali')).read_bytes())
 if new:(out/(HELPER+'.smali')).write_bytes((src/(HELPER+'.smali')).read_bytes())
 dex=work/'slice.dex';run('java','-Xmx220m','-cp',str(cache/'new/*'),'com.android.tools.smali.smali.Main','a','-a','26','-j','1',out.parents[1],'-o',dex)
 jar=work/'project.jar';seen=set()
 with ZipFile(jar,'w',ZIP_STORED) as z:
  for c in DexFile(dex.read_bytes()).classes:
   n=c.name.decode();c.parseData();z.writestr(n+'.class',writeclass.toClassFile(c,options.NONE));seen.add(n)
 need(seen=={'e/e/a/'+p.stem for p in out.glob('*.smali')},'projection program inventory')
 return jar,pins
def main():
 ap=argparse.ArgumentParser()
 for k in ('baseline','candidate','cache','repo'):ap.add_argument(k,type=Path)
 ap.add_argument('--probe',action='store_true')
 ap.add_argument('--manifest',type=Path,default=Path(__file__).resolve().parent.parent/'glass-owner.json')
 a=ap.parse_args();cache=a.cache.resolve();repo=a.repo.resolve();manifest=json.loads(a.manifest.read_text())
 need(sha(a.baseline)==manifest['public_parent']['sha256'] and a.baseline.stat().st_size==manifest['public_parent']['bytes'],'unreviewed public input')
 sys.path.insert(0,str(repo/'porting/tests'))
 from current_runtime_regression import test_inputs,CACHE_MANIFEST
 projector=test_inputs(cache,json.loads(CACHE_MANIFEST.read_text()))
 sys.path.insert(0,str(projector))
 from enjarify.parsedex import DexFile
 from enjarify.jvm import writeclass
 from enjarify.jvm.optimization import options
 with tempfile.TemporaryDirectory(prefix='nre-related-glass-') as t:
  root=Path(t);ob=extract(a.baseline,root/'old-dex',NS,cache);om=extract(a.baseline,root/'old-material',MATERIAL,cache,True)
  if a.probe:
   # Probe contains exact generated UiDialogs + helper only. Base siblings
   # are reused here; final non-probe invocation extracts them independently.
   nb=dex_slice(a.candidate.read_bytes(),root/'probe-dex',('UiDialogs',HELPER),cache)
   for cls in NS:
    if cls!='UiDialogs':(nb/(cls+'.smali')).write_bytes((ob/(cls+'.smali')).read_bytes())
   nm=om
  else:
   nb=extract(a.candidate,root/'new-dex',[*NS,HELPER],cache)
   nm=extract(a.candidate,root/'new-material',MATERIAL,cache,True)
  need(sha(ob/'UiDialogs.smali')==manifest['before_owner'],'old actual UiDialogs raw pin')
  need(sha(nb/'UiDialogs.smali')==manifest['after_owner'],'new actual UiDialogs raw pin')
  need(sha(nb/(HELPER+'.smali'))==manifest['generated_sha256'],'actual RelatedTabGlass280 raw pin')
  for cls in NS:
   if cls!='UiDialogs':need((ob/(cls+'.smali')).read_bytes()==(nb/(cls+'.smali')).read_bytes(),'unrelated owner drift '+cls)
  for cls in MATERIAL:need((om/(cls+'.smali')).read_bytes()==(nm/(cls+'.smali')).read_bytes(),'old player owner drift '+cls)
  old,p=project(root/'old',ob,om,cache,DexFile,writeclass,options)
  new,q=project(root/'new',nb,nm,cache,DexFile,writeclass,options,True)
  fixed=json.loads((STUBS/'old-method-pins.json').read_text())
  need(p==fixed,'unreviewed old actual method body inventory')
  need(p[KEY]==manifest['before_method'] and q[KEY]==manifest['after_method'],'actual old/new inset method pin')
  need(p.keys()==q.keys() and {k for k in p if p[k]!=q[k]}=={KEY},'unexpected method changes')
  stubs=root/'classes';stubs.mkdir();api=cache/'deps/api28.jar'
  run('java','-Xmx240m','-jar',cache/'deps/ecj.jar','-8','-g:none','-nowarn','-proc:none','-cp',old,'-d',stubs,*sorted(STUBS.rglob('*.java')))
  logs=[]
  for kind,j in [('old',old),('new',new)]:
   log=subprocess.check_output(['java','-Xmx240m','-Xverify:all','-cp',str(stubs)+':'+str(j),'e.e.a.InsetOracle',kind],text=True).strip()
   print(log,flush=True);logs.append(log)
  pattern=r'checks=(\d+) related_scenarios=(\d+) stable_rows=(\d+) stable_sha256=([0-9a-f]{64})'
  r=[re.search(pattern,x) for x in logs]
  need(all(r) and r[0].groups()==r[1].groups() and r[0].groups()[:3]==('2460','132','112'),'actual old/new scenario mismatch')
  print('PASS actual root selection/inset/restore/selection reserve '+('probe' if a.probe else 'candidate')+' '+sha(a.candidate)+'; no change to 112 stable route rows; JVM boundary doubles, not a physical Android device',flush=True)
if __name__=='__main__':main()
