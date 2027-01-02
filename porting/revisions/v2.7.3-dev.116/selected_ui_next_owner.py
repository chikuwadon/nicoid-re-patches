"""Current proof-only UI successors, with one isolated SDK ABI projection."""
import json,os,sys,shutil
from pathlib import Path
H=Path(__file__).resolve().parent;ROOT=H.parents[2]
from phase5_b6_ui_proof import verify,digest,need
from compact_feed_sdk_abi import create
from verify_phase5_b6_nested import verify as nested
from test_phase5_b6_ui_negative import test as negative
class SelectedUiNext:
 def __init__(self):
  self.data=d=json.loads((H/'phase5-b6-ui-ownership.json').read_text())
  need(d['accepted_candidate']=='704e81389685b6351b957094625f21b4de102f144200a99d44f3b383bc0ef252' and d['no_runtime_donor'],'approved current UI proof')
  need(digest(H/'phase5_b6_ui_proof.py')==d['proof_sha256'] and digest(H/'compact_feed_sdk_abi.py')==d['sdk_proof_sha256'],'exact reviewed engine and compile-only SDK projection')
  need(digest(H/'verify_phase5_b6_nested.py')==d['nested_proof_sha256'] and digest(H/'test_phase5_b6_ui_negative.py')==d['negative_sha256'],'exact nested proof and semantic negatives')
  for g in d['groups']:need(digest(ROOT/g['source']['path'])==g['source']['sha256'],'actual source pin')
 def final(self,helper,material):
  for g in self.data['groups']:
   actual=material if g['id']=='layout' else helper
   for n,r in g['owners'].items():need(digest(actual/'e/e/a'/(n+'.smali'))==r['actual_sha256'],'approved exact runtime '+n)
 def verify(self,cache,work,abi,helper,material,run,cp):
  self.final(helper,material);work.mkdir();sdk=create(cache/'deps/api28.jar',work/'sdk')
  for g in self.data['groups']:
   area=work/g['id'];area.mkdir();p=area/'program';p.mkdir();support=[sdk,abi] if g['id']=='hybrid' else [abi]
   run('java','-jar',cache/'deps/ecj.jar','-1.8','-g:lines,source','-proc:none','-encoding','UTF-8','-cp',os.pathsep.join(map(str,[*support,cache/'deps/api28.jar'])),'-d',p,ROOT/g['source']['path'])
   need({f.relative_to(p).as_posix() for f in p.rglob('*.class')}==set(g['classes']),'exact isolated program inventory, compile-only SDK not in program')
   dex=area/'dex';dex.mkdir();libs=['--lib',cache/'deps/api28.jar']
   if g['id']=='layout':libs+=['--lib',Path(shutil.which('java')).resolve().parents[1]]
   run('java','-Xmx380m','-cp',cache/'deps/r8.jar','com.android.tools.r8.D8',g['compiler_mode'],'--min-api',str(g['min_api']),*libs,'--classpath',abi,'--output',dex,*[p/f for f in sorted(g['classes'])])
   out=area/'decoded';run('java','-Xmx200m','-cp',cp,'com.android.tools.smali.baksmali.Main','d','-a','26','-j','1',dex/'classes.dex','-o',out)
  self.verify_generated(work,helper,material)
 def verify_generated(self,work,helper,material):
  for g in self.data['groups']:
   area=work/g['id'];out=area/'decoded';dex=area/'dex'
   need({p.name for p in dex.iterdir()}=={'classes.dex'} and digest(dex/'classes.dex')==g['dex_sha256'],'exact regenerated isolated DEX')
   need({f.relative_to(out).as_posix():digest(f) for f in out.rglob('*.smali') if not f.relative_to(out).as_posix().startswith('e/e/a/')}==g['additional_generated'],'exact generated support only; no SDK donor')
   actual=(material if g['id']=='layout' else helper)/'e/e/a'
   verify(ROOT,out/'e/e/a',actual,H/'phase5-b6-ui-ownership.json',g['id'])
   nested(ROOT,out/'e/e/a',actual,H/'phase5-b6-ui-ownership.json',g['id'])
  negative(ROOT,work,helper/'e/e/a',material/'e/e/a')
 def trace(self,cache,work,abi,run,javac):
  work.mkdir();sdk=create(cache/'deps/api28.jar',work/'sdk')
  for g in self.data['groups']:
   out=work/g['id'];out.mkdir();support=[sdk,abi] if g['id']=='hybrid' else [abi]
   run(javac,'-source','8','-target','8','-g:lines,source','-encoding','UTF-8','-proc:none','-cp',os.pathsep.join(map(str,[*support,cache/'deps/api28.jar'])),'-d',out,ROOT/g['source']['path'])
   need({f.relative_to(out).as_posix() for f in out.rglob('*.class')}==set(g['classes']),'exact actual Java trace inventory')
