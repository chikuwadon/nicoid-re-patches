"""Reproducible current Dialogs source-only proof and actual trace."""
import json,os,sys,shutil
from pathlib import Path
H=Path(__file__).resolve().parent;ROOT=H.parents[2];REV=H.parent
sys.path.insert(0,str(H/'tests'))
from verify_dialogs_final import verify,need,digest
from test_dialogs_own_final_negative import run as negative_own
import input_cursor_abi
class DialogsFinal:
 def __init__(self,parent,accepted):
  self.data=d=json.loads((H/'dialogs-final-ownership.json').read_text());need(d['public_parent_sha256']==parent['sha256'] and d['accepted_candidate']==accepted and d['no_runtime_donor'] and len(d['methods'])==169 and not d['complete'],'exact current approval and scope')
  for r in [d['source'],d['prior_source'],*d['stub_sources']]:need(digest(ROOT/r['path'])==r['sha256'],'exact current source pin')
  for p,v in d['proofs'].items():need(digest(H/p)==v,'exact current proof engine')
  self.source=ROOT/d['source']['path']
 def final(self,actual):need(digest(Path(actual)/'e/e/a/UiDialogs.smali')==self.data['actual_sha256'],'exact approved raw UiDialogs')
 def stub(self,cache,work,abi,run):
  work.mkdir();d=self.data
  input_cursor_abi.create(cache/'deps/api28.jar',work,REV/'v2.7.3-dev.116/compact_feed_sdk_abi.py')
  run('java','-jar',cache/'deps/ecj.jar','-8','-nowarn','-g:none','-proc:none','-cp',os.pathsep.join(map(str,[cache/'deps/api28.jar',abi])),'-d',work,*[ROOT/r['path'] for r in d['stub_sources']])
  need({p.relative_to(work).as_posix():digest(p) for p in work.rglob('*.class')}==d['stub_classes'],'exact stock and platform compile-only ABI inventory')
  return work
 def verify(self,cache,work,abi,current,prior_support,actual,run,cp):
  self.final(actual);work.mkdir();d=self.data;s=[self.stub(cache,work/'stub',abi,run),prior_support,current,abi]
  p=work/'program';p.mkdir();run('java','-jar',cache/'deps/ecj.jar','-8','-nowarn','-g:lines,source','-proc:none','-encoding','UTF-8','-cp',os.pathsep.join(map(str,[*s,cache/'deps/api28.jar'])),'-d',p,self.source)
  need({f.relative_to(p).as_posix():digest(f) for f in p.rglob('*.class')}==d['classes'],'exact isolated current JVM proof inventory')
  roots={}
  for mode,g in d['generation'].items():
   a=work/mode;a.mkdir();dex=a/'dex';dex.mkdir();cmd=['java','-Xmx360m','-cp',cache/'deps/r8.jar','com.android.tools.r8.D8','--'+mode[:-2],'--min-api',mode[-2:],'--lib',cache/'deps/api28.jar','--lib',Path(shutil.which('java')).resolve().parents[1]]
   for f in s:cmd+=['--classpath',f]
   run(*cmd,'--output',dex,*[p/f for f in sorted(d['classes'])]);need(digest(dex/'classes.dex')==g['dex_sha256'],'exact current generated DEX')
   dec=a/'decoded';run('java','-Xmx220m','-cp',cp,'com.android.tools.smali.baksmali.Main','d','-a','26','-j','1',dex/'classes.dex','-o',dec)
   need({f.relative_to(dec).as_posix():digest(f) for f in dec.rglob('*.smali')}==g['generated'],'all generated class pins')
   roots[mode]=dec/'e/e/a'
  verify(REV,actual/'e/e/a',roots,d);negative_own(REV,actual/'e/e/a',roots);run(sys.executable,"-B",H/"tests/test_routes_extra_negative.py",REV,actual/'e/e/a',roots['debug26'],roots['release15'])
  return roots
 def trace(self,cache,work,abi,prior_support,run,javac):
  work.mkdir();s=[self.stub(cache,work/'stub',abi,run),prior_support,abi];out=work/'program';out.mkdir()
  run(javac,'-source','8','-target','8','-g:lines,source','-encoding','UTF-8','-proc:none','-cp',os.pathsep.join(map(str,[*s,cache/'deps/api28.jar'])),'-d',out,self.source)
  need({p.relative_to(out).as_posix() for p in out.rglob('*.class')}==set(self.data['classes']),'actual current single-source extraction inventory')
