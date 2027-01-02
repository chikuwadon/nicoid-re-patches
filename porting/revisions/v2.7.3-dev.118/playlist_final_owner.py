"""Exact all-sixteen PlaylistChromeD3 methods and prior nested classes."""
from pathlib import Path
import json,sys,hashlib,os
H=Path(__file__).resolve().parent;ROOT=H.parents[2];REV=H.parent
sys.path.insert(0,str(REV/'v2.7.3-dev.116'))
from phase5_b6_ui_proof import verify,need
from verify_phase5_b6_nested import verify as nested
def sha(p):return hashlib.sha256(Path(p).read_bytes()).hexdigest()
class PlaylistFinal:
 def __init__(self):
  self.data=d=json.loads((H/'phase5-b8-playlist-ownership.json').read_text());need(d['no_runtime_donor'] and d['new_methods']==1 and len(d['groups'])==1,'exact last method')
  self.g=g=d['groups'][0];need(sha(ROOT/g['source']['path'])==g['source']['sha256'],'exact genuine source')
 def final(self,actual):
  for n,r in self.g['owners'].items():need(sha(actual/'e/e/a'/(n+'.smali'))==r['actual_sha256'],'exact retained runtime Playlist owner')
 def verify(self,cache,work,abi,actual,run,cp):
  self.final(actual);work.mkdir();g=self.g;program=work/'program';program.mkdir()
  run('java','-jar',cache/'deps/ecj.jar','-1.8','-g:lines,source','-proc:none','-encoding','UTF-8','-cp',os.pathsep.join(map(str,[abi,cache/'deps/api28.jar'])),'-d',program,ROOT/g['source']['path'])
  need({p.relative_to(program).as_posix() for p in program.rglob('*.class')}==set(g['classes']),'exact program inventory')
  dex=work/'dex';dex.mkdir();run('java','-Xmx380m','-cp',cache/'deps/r8.jar','com.android.tools.r8.D8','--debug','--min-api','26','--lib',cache/'deps/api28.jar','--classpath',abi,'--output',dex,*sorted(program.rglob('*.class')));need(sha(dex/'classes.dex')==g['dex_sha256'],'exact actual generated proof DEX')
  dec=work/'decoded';run('java','-Xmx200m','-cp',cp,'com.android.tools.smali.baksmali.Main','d','-a','26','-j','1',dex/'classes.dex','-o',dec)
  need({p.relative_to(dec).as_posix():sha(p) for p in dec.rglob('*.smali') if not p.relative_to(dec).as_posix().startswith('e/e/a/')}==g['additional_generated'],'exact generated support')
  manifest=H/'phase5-b8-playlist-ownership.json';verify(ROOT,dec/'e/e/a',actual/'e/e/a',manifest,g['id']);nested(ROOT,dec/'e/e/a',actual/'e/e/a',manifest,g['id'])
  run(sys.executable,'-B',H/'test_phase5_b8_playlist_negative.py',ROOT,actual/'e/e/a',dec/'e/e/a')
 def trace(self,cache,work,abi,run,javac):
  work.mkdir();g=self.g;run(javac,'-source','8','-target','8','-g:lines,source','-encoding','UTF-8','-proc:none','-cp',os.pathsep.join(map(str,[abi,cache/'deps/api28.jar'])),'-d',work,ROOT/g['source']['path'])
  need({p.relative_to(work).as_posix() for p in work.rglob('*.class')}==set(g['classes']),'exact current source extraction')
