"""Current Dialogs source proof, never used as a runtime donor."""
import json,os,shutil,sys
from pathlib import Path
H=Path(__file__).resolve().parent;ROOT=H.parents[2];REV=H.parent
sys.path.insert(0,str(H/'tests'))
from verify_dialogs_next import verify,digest,need
class DialogsNext:
 def __init__(self,parent,accepted):
  self.data=d=json.loads((H/'dialogs-next-ownership.json').read_text())
  need(d['public_parent_sha256']==parent['sha256'] and d['accepted_candidate']==accepted and d['no_runtime_donor'],'exact approved Dialog successor')
  need(digest(H/'tests/verify_dialogs_next.py')==d['proof_sha256'] and digest(H/'tests/test_dialogs_next_negative.py')==d['negative_sha256'],'exact proof and mutation tests')
  for r in [d['prior_source'],d['stub'],*[g['source'] for g in d['groups']]]:need(digest(ROOT/r['path'])==r['sha256'],'exact reviewed source '+r['path'])
  p=json.loads((REV/'v2.7.3-dev.115/insets-dialogs.json').read_text())['owners']['UiDialogs']
  need(d['prior_methods']==sorted(p['methods']) and all(d['owners']['UiDialogs']['methods'][k]['actual_sha256']==x['actual_sha256'] for k,x in p['methods'].items()),'all 22 predecessor methods retained')
 def final(self,actual):
  for n,r in self.data['owners'].items():need(digest(actual/'e/e/a'/(n+'.smali'))==r['actual_sha256'],'exact approved runtime '+n)
 def stub(self,cache,work,run):
  work.mkdir();s=self.data['stub']
  run('java','-jar',cache/'deps/ecj.jar','-8','-nowarn','-g:none','-proc:none','-cp',cache/'deps/api28.jar','-d',work,ROOT/s['path'])
  need({p.relative_to(work).as_posix():digest(p) for p in work.rglob('*.class')}==s['classes'],'exact compile-only DrawerLayout class inventory; no runtime donor')
  return work
 def verify(self,cache,work,abi,current,prior_support,actual,public,run,cp):
  self.final(actual);work.mkdir();s=[self.stub(cache,work/'stub',run),prior_support,current,abi];roots={}
  for g in self.data['groups']:
   w=work/g['id'];w.mkdir();program=w/'program';program.mkdir()
   run('java','-jar',cache/'deps/ecj.jar','-8','-nowarn','-g:lines,source','-encoding','UTF-8','-proc:none','-cp',os.pathsep.join(map(str,[*s,cache/'deps/api28.jar'])),'-d',program,ROOT/g['source']['path'])
   need({p.relative_to(program).as_posix():digest(p) for p in program.rglob('*.class')}==g['classes'],'exact proof-only Java inventory')
   dex=w/'dex';dex.mkdir();cmd=['java','-Xmx360m','-cp',cache/'deps/r8.jar','com.android.tools.r8.D8','--release','--min-api','26','--lib',cache/'deps/api28.jar','--lib',Path(shutil.which('java')).resolve().parents[1]]
   for p in s:cmd.extend(['--classpath',p])
   run(*cmd,'--output',dex,*[program/k for k in sorted(g['classes'])])
   need({p.name for p in dex.iterdir()}=={'classes.dex'} and digest(dex/'classes.dex')==g['dex_sha256'],'exact isolated generated proof DEX')
   out=w/'decoded';run('java','-Xmx200m','-cp',cp,'com.android.tools.smali.baksmali.Main','d','-a','26','-j','1',dex/'classes.dex','-o',out)
   need({p.relative_to(out).as_posix():digest(p) for p in out.rglob('*.smali')}==g['generated'],'all actual generated definition pins')
   roots[g['id']]=out/'e/e/a'
  need(verify(REV,actual/'e/e/a',roots['dialog'],roots['listener'],public/'e/e/a')==self.data['owners'],'exact current 127 methods including complete listener')
  run(sys.executable,'-B',H/'tests/test_dialogs_next_negative.py',REV,actual/'e/e/a',roots['dialog'],roots['listener'])
 def trace(self,cache,work,abi,prior_support,run,javac):
  work.mkdir();support=[self.stub(cache,work/'stub',run),prior_support,abi,cache/'deps/api28.jar']
  for g in self.data['groups']:
   out=work/g['id'];out.mkdir()
   run(javac,'-source','8','-target','8','-g:lines,source','-encoding','UTF-8','-proc:none','-cp',os.pathsep.join(map(str,support)),'-d',out,ROOT/g['source']['path'])
   need({p.relative_to(out).as_posix() for p in out.rglob('*.class')}==set(g['classes']),'actual current source trace class inventory')
