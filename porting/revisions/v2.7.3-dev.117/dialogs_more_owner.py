"""Exact current full class header and partial method proofs, runtime stays approved."""
import json,os,sys,shutil
from pathlib import Path
H=Path(__file__).resolve().parent;ROOT=H.parents[2];REV=H.parent
sys.path.insert(0,str(H/'tests'))
from verify_dialogs_more import verify,digest,need
from test_dialogs_more_negative import run as negative
from test_routes_negative import run as route_negative
from test_sort_negative import test as sort_negative
class DialogsMore:
 def __init__(self,parent,accepted):
  self.data=d=json.loads((H/'dialogs-more-ownership.json').read_text())
  need(d['public_parent_sha256']==parent['sha256'] and d['accepted_candidate']==accepted and d['no_runtime_donor'] and len(d['methods'])==151 and not d['complete'],'approved exact current dialog proof')
  for r in (d['source'],d['prior_source'],d['stub']):need(digest(ROOT/r['path'])==r['sha256'],'actual source pin')
  for p,h in d['proofs'].items():need(digest(H/'tests'/p)==h,'exact proof engine and receipt')
  self.source=ROOT/d['source']['path']
 def final(self,actual):
  need(digest(actual/'e/e/a/UiDialogs.smali')==self.data['actual_sha256'],'exact approved raw UiDialogs')
 def stub(self,cache,work,run):
  work.mkdir();d=self.data['stub']
  run('java','-jar',cache/'deps/ecj.jar','-8','-nowarn','-g:none','-proc:none','-cp',cache/'deps/api28.jar','-d',work,ROOT/d['path'])
  need({p.relative_to(work).as_posix():digest(p) for p in work.rglob('*.class')}==d['classes'],'exact compile-only Drawer layout-param projection')
  return work
 def verify(self,cache,work,abi,current,prior_support,actual,run,cp):
  self.final(actual);work.mkdir();d=self.data;s=[self.stub(cache,work/'stub',run),prior_support,current,abi]
  p=work/'program';p.mkdir();run('java','-jar',cache/'deps/ecj.jar','-8','-nowarn','-g:lines,source','-proc:none','-encoding','UTF-8','-cp',os.pathsep.join(map(str,[*s,cache/'deps/api28.jar'])),'-d',p,self.source)
  need({f.relative_to(p).as_posix():digest(f) for f in p.rglob('*.class')}==d['classes'],'exact isolated current class proof inventory')
  roots={}
  for mode,g in d['generation'].items():
   a=work/mode;a.mkdir();dex=a/'dex';dex.mkdir();api=mode[-2:];flag='--'+mode[:-2]
   cmd=['java','-Xmx360m','-cp',cache/'deps/r8.jar','com.android.tools.r8.D8',flag,'--min-api',api,'--lib',cache/'deps/api28.jar','--lib',Path(shutil.which('java')).resolve().parents[1]]
   for f in s:cmd+=['--classpath',f]
   run(*cmd,'--output',dex,*[p/f for f in sorted(d['classes'])])
   need(digest(dex/'classes.dex')==g['dex_sha256'],'exact compiled proof DEX '+mode)
   dec=a/'decoded';run('java','-Xmx220m','-cp',cp,'com.android.tools.smali.baksmali.Main','d','-a','26','-j','1',dex/'classes.dex','-o',dec)
   need({f.relative_to(dec).as_posix():digest(f) for f in dec.rglob('*.smali')}==g['generated'],'exact actual generated definition pins')
   roots[mode]=dec/'e/e/a'
  rows,shells=verify(REV,actual/'e/e/a',roots,d['methods'],d['methods']);need(shells==d['unproved_shells'],'all unproved shells excluded')
  self.negatives(actual,roots)
  return roots
 def negatives(self,actual,roots):
  negative(REV,actual/'e/e/a',roots,H/'dialogs-more-ownership.json')
  route_negative(REV,actual/'e/e/a',roots['release26'])
  sort_negative(REV,actual/'e/e/a/UiDialogs.smali',roots['release26']/'UiDialogs.smali')
 def trace(self,cache,work,abi,prior_support,run,javac):
  work.mkdir();stub=self.stub(cache,work/'stub',run);out=work/'program';out.mkdir()
  run(javac,'-source','8','-target','8','-g:lines,source','-encoding','UTF-8','-proc:none','-cp',os.pathsep.join(map(str,[stub,prior_support,abi,cache/'deps/api28.jar'])),'-d',out,self.source)
  need({p.relative_to(out).as_posix() for p in out.rglob('*.class')}==set(self.data['classes']),'actual current Java trace inventory')
