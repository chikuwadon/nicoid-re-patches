"""Exact current material Java proof without any runtime donors."""
import json,sys,os,shutil
from pathlib import Path
H=Path(__file__).resolve().parent;ROOT=H.parents[2]
from phase5_b5_ui_proof import verify
from insets_dialogs_owner import digest,need
class MyPageOwner:
 def __init__(self):
  self.data=json.loads((H/'phase5-b5-ui-ownership.json').read_text())
  need(self.data['accepted_candidate']=='ef96d00e60f4644082ebe304317533584e06bcfc2bea6cd1077fb0b3d749780c' and self.data['no_runtime_donor'],'exact current material source candidate')
  for g in self.data['groups']:need(digest(ROOT/g['source']['path'])==g['source']['sha256'],'exact current source')
 def final(self,material):
  for g in self.data['groups']:
   for n,r in g['owners'].items():need(digest(material/'e/e/a'/(n+'.smali'))==r['actual_sha256'],'actual unchanged material owner')
 def verify(self,cache,work,abi,material,run,cp):
  self.final(material);work.mkdir();outputs={}
  for g in self.data['groups']:
   area=work/g['id'];area.mkdir();p=area/'program';p.mkdir()
   run('java','-jar',cache/'deps/ecj.jar','-8','-nowarn','-g:lines,source','-encoding','UTF-8','-proc:none','-cp',os.pathsep.join(map(str,[abi,cache/'deps/api28.jar'])),'-d',p,ROOT/g['source']['path'])
   need({f.relative_to(p).as_posix() for f in p.rglob('*.class')}==set(g['classes']),'exact selected program inventory')
   dex=area/'dex';dex.mkdir();run('java','-Xmx380m','-cp',cache/'deps/r8.jar','com.android.tools.r8.D8',g['compiler_mode'],'--min-api',str(g['min_api']),'--lib',cache/'deps/api28.jar','--lib',Path(shutil.which('java')).resolve().parents[1],'--classpath',abi,'--output',dex,*[p/f for f in sorted(g['classes'])])
   out=area/'decoded';run('java','-Xmx200m','-cp',cp,'com.android.tools.smali.baksmali.Main','d','-a','26','-j','1',dex/'classes.dex','-o',out)
   outputs[g['id']]=out/'e/e/a';need({f.name:digest(f) for f in outputs[g['id']].glob('*.smali')}==g['generated'],'exact D8 proof output')
   verify(ROOT,outputs[g['id']],material/'e/e/a',H/'phase5-b5-ui-ownership.json',g['id'])
  run(sys.executable,'-B',H/'test_phase5_b5_ui_negative.py',ROOT,material/'e/e/a',outputs['layout'],outputs['web'])
 def trace(self,cache,work,abi,run,javac):
  work.mkdir()
  for g in self.data['groups']:
   p=work/g['id'];p.mkdir();run(javac,'-source','8','-target','8','-g:lines,source','-encoding','UTF-8','-proc:none','-cp',os.pathsep.join(map(str,[abi,cache/'deps/api28.jar'])),'-d',p,ROOT/g['source']['path'])
   need({f.relative_to(p).as_posix() for f in p.rglob('*.class')}==set(g['classes']),'actual current MyPage Java trace inventory')
