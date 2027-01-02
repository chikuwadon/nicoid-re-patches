"""Current selected UI source proofs; generated programs never become DEX donors."""
from pathlib import Path
import json,sys,os,shutil
HERE=Path(__file__).resolve().parent;ROOT=HERE.parents[2];REV=HERE.parent
sys.path.insert(0,str(HERE/'tests'))
from verify_nicolive import verify as verify_nico,digest,need
from phase5_b4_ui_proof import verify_group
class CurrentUiOwner:
 def __init__(self):
  self.ui=json.loads((HERE/'phase5-b4-ui-ownership.json').read_text())
  self.nico=json.loads((HERE/'nicolive-current.json').read_text())
  for d in (self.ui,self.nico):
   need(d['accepted_candidate']=='f88f87bb5a22c0a19c1fc6147632741ca0624a3e7fc1cce1f78b3b844f416215' and d['no_runtime_donor'],'approved exact UI provenance')
   for r in d['sources']+d.get('stubs',[]):need(digest(ROOT/r['path'])==r['sha256'],'source SHA')
  need(digest(HERE/'tests/verify_nicolive.py')==self.nico['proof_sha256'],'reviewed proof interpreter')
  self.defs={'Le/e/a/'+n+';' for d in (self.ui,self.nico) for n in d['owners']}
 def final(self,helper,material):
  for d in (self.ui,self.nico):
   for n,r in {**d['owners'],**d.get('unproved',{})}.items():
    a=material if r.get('member')=='nicoid/material-slider.mpe' else helper
    need(digest(a/'e/e/a'/(n+'.smali'))==r['actual_sha256'],'exact current actual owner '+n)
 def verify_nested(self,sdk,work,run,cp):
  row=self.nico['nested_floating_abi'];need(digest(sdk)==row['sdk_sha256'],'pinned actual nested Cast DEX')
  run('java','-Xmx180m','-cp',cp,'com.android.tools.smali.baksmali.Main','d','-a','26','-j','1','--classes','Le/e/a/FloatingInertia;',sdk,'-o',work)
  p=work/'e/e/a/FloatingInertia.smali';need(digest(p)==row['class_sha256'] and all(m in p.read_text().splitlines() for m in row['methods']),'exact existing nested ABI targets')
 def nico_stubs(self,cache,work,abi,current,run,actual=None):
  row=self.nico['historical_floating_abi'];need(digest(ROOT/row['path'])==row['sha256'],'historical reference signature only')
  if actual:
   a=actual/'e/e/a';need(digest(a/'IconMotion265.smali')==self.nico['actual_icon_sha256'],'actual icon constant fields and live members')
   # This reference is supplied by pinned nested Cast SDK, not the top-level helper.
   # Never add its compile-only projection to the payload.
   need(not (a/'FloatingInertia.smali').exists(),'actual nested-owner separation')
   frame=(a/'NicolivePlayerFrame.smali').read_text()
   need('Le/e/a/FloatingInertia;->observe(Landroid/view/View;Landroid/view/MotionEvent;)V' in frame and 'Le/e/a/FloatingInertia;->livePopup(Le/e/a/NicolivePlayerFrame;Landroid/view/MotionEvent;)V' in frame,'exact retained nested-member call scope')
  work.mkdir();run('java','-jar',cache/'deps/ecj.jar','-8','-nowarn','-g:none','-proc:none','-cp',os.pathsep.join(map(str,[current,abi,cache/'deps/api28.jar'])),'-d',work,*[ROOT/r['path'] for r in self.nico['stubs']])
  need({p.relative_to(work).as_posix() for p in work.rglob('*.class')}=={'e/e/a/FloatingInertia.class','e/e/a/IconMotion265.class'},'two compile-only references, not donor')
  return work
 def compile_group(self,d,cache,work,cp,support,run,debug):
  work.mkdir();program=work/'program';program.mkdir()
  run('java','-jar',cache/'deps/ecj.jar','-8','-nowarn','-g:lines,source','-encoding','UTF-8','-proc:none','-cp',os.pathsep.join(map(str,[*support,cache/'deps/api28.jar'])),'-d',program,*[ROOT/r['path'] for r in d['sources']])
  need({p.relative_to(program).as_posix() for p in program.rglob('*.class')}==set(d['classes']),'exact JVM inventory')
  dex=work/'dex';dex.mkdir();cmd=['java','-Xmx420m','-cp',cache/'deps/r8.jar','com.android.tools.r8.D8',debug,'--min-api','26','--lib',cache/'deps/api28.jar','--lib',Path(shutil.which('java')).resolve().parents[1]]
  for p in support:cmd.extend(['--classpath',p])
  run(*cmd,'--output',dex,*[program/p for p in sorted(d['classes'])])
  dec=work/'decoded';run('java','-Xmx240m','-cp',cp,'com.android.tools.smali.baksmali.Main','d','-a','26','-j','1',dex/'classes.dex','-o',dec)
  dec=dec/'e/e/a';need({p.name:digest(p) for p in dec.glob('*.smali')}==d['generated'],'exact generated real D8 definitions')
  return dec
 def verify(self,cache,work,abi,current,helper,material,run,cp):
  self.final(helper,material);work.mkdir()
  d=self.compile_group(self.ui,cache,work/'ui',cp,[abi],run,'--debug')
  verify_group(ROOT,d,helper/'e/e/a',material/'e/e/a',HERE/'phase5-b4-ui-ownership.json')
  run(sys.executable,'-B',HERE/'test_phase5_b4_ui_negative.py',ROOT,d,helper/'e/e/a',material/'e/e/a',HERE/'phase5-b4-ui-ownership.json')
  stub=self.nico_stubs(cache,work/'stub',abi,current,run,helper)
  d=self.compile_group(self.nico,cache,work/'nico',cp,[stub,current,abi],run,'--release')
  need(verify_nico(REV,helper/'e/e/a',d)==self.nico['owners'],'exact reviewed complete current NicoLive source proof')
  run(sys.executable,'-B',HERE/'tests/test_nicolive_negative.py',REV,helper/'e/e/a',d)
 def trace(self,cache,work,abi,run,javac,support):
  work.mkdir();stub=self.nico_stubs(cache,work/'stub',abi,abi,run)
  for key,d,extra in [('ui',self.ui,[]),('nico',self.nico,[stub,*support])]:
   p=work/key;p.mkdir();run(javac,'-source','8','-target','8','-g:lines,source','-encoding','UTF-8','-proc:none','-cp',os.pathsep.join(map(str,[*extra,abi,cache/'deps/api28.jar'])),'-d',p,*[ROOT/r['path'] for r in d['sources']])
   need({x.relative_to(p).as_posix() for x in p.rglob('*.class')}==set(d.get('trace_classes',d['classes'])),'real javac exact class inventory '+key)
  print('PASS actual current selected UI and NicoLive Java compilation',flush=True)
