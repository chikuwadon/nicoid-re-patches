"""Portable proof-only compiler for the approved current playback successor."""
import json,sys,os,shutil
from pathlib import Path
from owner import checked_file
HERE=Path(__file__).resolve().parent
sys.path.insert(0,str(HERE.parent/'v2.7.3-dev.117/tests'));sys.path.insert(0,str(HERE/'tests'))
from verify_playback_remaining import verify,sha,need
class PlaybackRemainingOwner:
 def __init__(self,root,parent,accepted):
  self.root=Path(root);self.data=d=json.loads((HERE/'playback-remaining-ownership.json').read_text())
  need(d['schema']==1 and d['accepted_candidate']==accepted and d['public_parent_sha256']==parent['sha256'] and d['no_runtime_donor'] and d['new_methods']==13 and d['full_types_added']==1,'exact approved source-only successor')
  need(sha(HERE/'tests/verify_playback_remaining.py')==d['proof_sha256'] and sha(HERE/'tests/table_proof.py')==d['table_proof_sha256'],'exact proof engines')
  self.defs={'Le/e/a/'+n+';' for g in d['groups'] for n in g['owners']};self.full={'Le/e/a/'+n+';' for g in d['groups'] for n,x in g['owners'].items() if x['complete']}
  need(len(self.defs)==6 and len(self.full)==1,'exact selected scope')
  for g in d['groups']:
   for r in g['sources']:
    checked_file(self.root,{k:r[k] for k in ('path','sha256')});need(sha(self.root/r['prior_path'])==r['prior_sha256'],'exact predecessor source')
 def final(self,actual):
  for g in self.data['groups']:
   for n,r in g['owners'].items():need(sha(Path(actual)/'e/e/a'/(n+'.smali'))==r['actual_sha256'],'exact current actual raw '+n)
 def compile(self,cache,work,support,run,cp):
  work.mkdir();roots={}
  for g in self.data['groups']:
   name=g['id'];area=work/name;area.mkdir();p=area/'program';p.mkdir();s=support[name];sources=[checked_file(self.root,{k:r[k] for k in ('path','sha256')}) for r in g['sources']]
   run('java','-Xmx320m','-jar',cache/'deps/ecj.jar','-8','-nowarn','-g:lines,source','-encoding','UTF-8','-proc:none','-cp',os.pathsep.join(map(str,[*s,cache/'deps/api28.jar'])),'-d',p,*sources)
   need({x.relative_to(p).as_posix():sha(x) for x in p.rglob('*.class')}==g['classes'],'exact source compiled JVM inventory')
   dex=area/'dex';dex.mkdir();cmd=['java','-Xmx400m','-cp',cache/'deps/r8.jar','com.android.tools.r8.D8','--debug' if name=='state' else '--release','--min-api','26','--lib',cache/'deps/api28.jar','--lib',Path(shutil.which('java')).resolve().parents[1]]
   for x in s:cmd.extend(['--classpath',x])
   run(*cmd,'--output',dex,*[p/x for x in sorted(g['classes'])])
   need({x.name for x in dex.iterdir()}=={'classes.dex'} and sha(dex/'classes.dex')==g['dex_sha256'],'exact isolated real D8 output')
   dec=area/'decoded';run('java','-Xmx240m','-cp',cp,'com.android.tools.smali.baksmali.Main','d','-a','26','-j','1',dex/'classes.dex','-o',dec);roots[name]=dec
  return roots
 def verify(self,cache,work,support,actual,previous,run,cp):
  self.final(actual);roots=self.compile(cache,work,support,run,cp);verify(HERE.parent,actual,roots,previous,self.data);return roots
