"""Current source-only inset and dialog ownership, no proof program donor."""
import sys,json,os,shutil
from pathlib import Path
H=Path(__file__).resolve().parent;ROOT=H.parents[2];REV=H.parent
sys.path.insert(0,str(H/'tests'))
from verify_insets_dialogs import verify,digest,need
class InsetsDialogs:
 def __init__(self):
  self.data=json.loads((H/'insets-dialogs.json').read_text())
  d=self.data;need(d['accepted_candidate']=='ef96d00e60f4644082ebe304317533584e06bcfc2bea6cd1077fb0b3d749780c' and d['no_runtime_donor'],'actual approved current baseline')
  need(digest(H/'tests/verify_insets_dialogs.py')==d['proof_sha256'] and digest(H/'compile-only/PlaybackPreferences.java')==d['stub_sha256'],'exact proof and compile-only signature')
  for r in d['sources']:need(digest(ROOT/r['path'])==r['sha256'],'current Java source')
  old=ROOT/'porting/revisions/v2.0.0-dev.1/java/e/e/a/NormalVideoInsets.java';need(digest(old)==d['prior_alignment_sha256'],'selected prior alignment source')
  new=(ROOT/d['sources'][0]['path']).read_text();body=old.read_text().split('    private static final class Alignment',1)[1];need(new.count(body)==1,'preserved exact prior full Alignment source body')
  self.sources=[ROOT/r['path'] for r in d['sources']]
 def final(self,helper):
  for n,r in self.data['owners'].items():need(digest(helper/'e/e/a'/(n+'.smali'))==r['actual_sha256'],'exact current raw '+n)
 def stubs(self,cache,work,run):
  work.mkdir()
  run('java','-jar',cache/'deps/ecj.jar','-8','-nowarn','-g:none','-proc:none','-cp',cache/'deps/api28.jar','-d',work,H/'compile-only/PlaybackPreferences.java',REV/'v2.6.7-dev.1/menu/compile-only/androidx/appcompat/app/AppCompatActivity.java',REV/'v2.7.3-dev.112/compile-only/playback/androidx/fragment/app/Fragment.java')
  need({p.relative_to(work).as_posix() for p in work.rglob('*.class')}=={'e/e/a/PlaybackPreferences.class','androidx/appcompat/app/AppCompatActivity.class','androidx/fragment/app/Fragment.class'},'three compile-only reference definitions; never emit')
  return work
 def verify(self,cache,work,abi,current,sdk,sdkdex,actual,run,cp):
  self.final(actual);work.mkdir();target=self.data['nested_target']
  need(digest(sdkdex)==target['sdk_sha256'],'actual nested Cast SDK pin')
  dec=work/'nested';run('java','-Xmx180m','-cp',cp,'com.android.tools.smali.baksmali.Main','d','-a','26','-j','1','--classes','Le/e/a/PlaybackPreferences;',sdkdex,'-o',dec)
  f=dec/'e/e/a/PlaybackPreferences.smali';need(digest(f)==target['class_sha256'] and target['method'] in f.read_text().splitlines(),'actual stable nested PlaybackPreferences declaration')
  stub=self.stubs(cache,work/'stub',run)
  outputs={}
  for id,source,api,support in [('insets15',self.sources[0],15,[stub,sdk,current,abi]),('insets26',self.sources[0],26,[stub,sdk,current,abi]),('dialogs',self.sources[1],26,[stub,current,abi])]:
   group=self.data['groups'][id];w=work/id;w.mkdir();program=w/'program';program.mkdir()
   if id=='insets26':program=work/'insets15/program'
   else:run('java','-jar',cache/'deps/ecj.jar','-8','-nowarn','-g:lines,source','-encoding','UTF-8','-proc:none','-cp',os.pathsep.join(map(str,[*support,cache/'deps/api28.jar'])),'-d',program,source)
   need({p.relative_to(program).as_posix() for p in program.rglob('*.class')}==set(group['classes']),'exact proof-only JVM inventory '+id)
   dex=w/'dex';dex.mkdir();cmd=['java','-Xmx360m','-cp',cache/'deps/r8.jar','com.android.tools.r8.D8','--release','--min-api',str(api),'--lib',cache/'deps/api28.jar','--lib',Path(shutil.which('java')).resolve().parents[1]]
   for x in support:cmd.extend(['--classpath',x])
   run(*cmd,'--output',dex,*[program/x for x in sorted(group['classes'])])
   out=w/'decoded';run('java','-Xmx200m','-cp',cp,'com.android.tools.smali.baksmali.Main','d','-a','26','-j','1',dex/'classes.dex','-o',out)
   need({p.relative_to(out).as_posix():digest(p) for p in out.rglob('*.smali')}==group['generated'],'actual D8 proof output '+id)
   outputs[id]=out/'e/e/a'
  need(verify(REV,actual/'e/e/a',outputs['insets15'],outputs['insets26'],outputs['dialogs'])==self.data['owners'],'exact complete inset and partial dialog proofs')
  run(sys.executable,'-B',H/'tests/test_insets_dialogs_negative.py',REV,actual/'e/e/a',outputs['insets15'],outputs['insets26'],outputs['dialogs'])
 def trace(self,cache,work,sdk,abi,run,javac):
  work.mkdir();stub=self.stubs(cache,work/'stub',run)
  for id,source,support in [('insets15',self.sources[0],[stub,sdk,abi]),('dialogs',self.sources[1],[stub,abi])]:
   out=work/id;out.mkdir();run(javac,'-source','8','-target','8','-g:lines,source','-encoding','UTF-8','-proc:none','-cp',os.pathsep.join(map(str,[*support,cache/'deps/api28.jar'])),'-d',out,source)
   need({p.relative_to(out).as_posix() for p in out.rglob('*.class')}==set(self.data['groups'][id]['classes']),'actual real Java proof trace '+id)
