"""Current combined source proof; both newly exercised native descriptors are compile-only."""
import json,os,shutil,sys
from pathlib import Path
HERE=Path(__file__).resolve().parent;REV=HERE.parent
sys.path.insert(0,str(HERE/'tests'))
from verify_inline_final import verify,need,digest,D,mod
from test_inline_state_negative import verify as negative_state
from test_inline_ui_negative import test as negative_ui
import verify_inline_state
class InlineFinalOwner:
 def __init__(self,root,parent,accepted):
  self.root=Path(root);self.data=d=json.loads((HERE/'inline-final-ownership.json').read_text())
  need(d['public_parent']==parent and d['accepted_candidate']==accepted and d['no_runtime_donor'],'exact approved current Inline')
  for r in [d['source'],d['prior_source'],*d['stock_abi']['sources']]:need(digest(self.root/r['path'])==r['sha256'],'exact source proof ABI pin')
  need(digest(HERE/'tests/verify_inline_final.py')==d['proof_sha256'],'actual verifier')
  for p,h in d['aux_pins'].items():need(digest(HERE/p)==h,'exact proof engine, negatives and independent receipt')
  need(digest(HERE/'stock-abi-receipt.json')==d['stock_abi']['receipt_sha256'],'actual original stock ABI receipt')
  self.source=self.root/d['source']['path'];self.defs={'Le/e/a/'+D+';'}
 def verify_final(self,actual):
  p=Path(actual)/'e/e/a';need(digest(p/(D+'.smali'))==self.data['actual_sha256'],'exact current runtime outer raw')
  for n,r in {**self.data['nested'],**self.data['workers']}.items():need(digest(p/(n+'.smali'))==r['actual_sha256'],'retained whole nested raw')
 def stub(self,cache,work,abi,run):
  work.mkdir();d=self.data['stock_abi']
  run('java','-jar',cache/'deps/ecj.jar','-8','-nowarn','-g:none','-proc:none','-cp',os.pathsep.join(map(str,[abi,cache/'deps/api28.jar'])),'-d',work,*[self.root/r['path'] for r in d['sources']])
  need({f.relative_to(work).as_posix():digest(f) for f in work.rglob('*.class')}==d['classes'],'exact stock-native ABI compile-only class inventory')
  return work
 def verify(self,cache,work,support,actual,public,dialog,run,cp):
  self.verify_final(actual);work.mkdir();d=self.data;support=[self.stub(cache,work/'stock-abi',support[-1],run),*support]
  program=work/'program';program.mkdir()
  run('java','-jar',cache/'deps/ecj.jar','-8','-nowarn','-g:lines,source','-encoding','UTF-8','-proc:none','-cp',os.pathsep.join(map(str,[*support,cache/'deps/api28.jar'])),'-d',program,self.source)
  need({p.relative_to(program).as_posix():digest(p) for p in program.rglob('*.class')}==d['classes'],'exact combined current JVM inventory')
  roots={}
  for mode,g in d['generation'].items():
   area=work/mode;area.mkdir();dex=area/'dex';dex.mkdir()
   cmd=['java','-Xmx420m','-cp',cache/'deps/r8.jar','com.android.tools.r8.D8','--'+mode,'--min-api','26','--lib',cache/'deps/api28.jar','--lib',Path(shutil.which('java')).resolve().parents[1]]
   for x in support:cmd+=['--classpath',x]
   run(*cmd,'--output',dex,*sorted(program.rglob('*.class')))
   need(digest(dex/'classes.dex')==g['dex_sha256'],'exact compiled current proof DEX')
   dec=area/'decoded';run('java','-Xmx240m','-cp',cp,'com.android.tools.smali.baksmali.Main','d','-a','26','-j','1',dex/'classes.dex','-o',dec);roots[mode]=dec/'e/e/a'
   need({p.name:digest(p) for p in roots[mode].glob('*.smali')}==g['generated'],'all actual generated owner pins')
  root=Path(actual)/'e/e/a'
  verify(REV,root,roots['release'],roots['debug'],dialog,Path(public)/'e/e/a',d)
  prior=mod('previous_inline_neg_engine',REV/'v2.7.3-dev.117/tests/verify_inline_more.py');p=mod('new_inline_neg_engine',REV/'v2.7.3-dev.114/tests/verify_nicolive.py').engine(REV)
  negative_state(p,prior,verify_inline_state,(root/(D+'.smali')).read_text(),(roots['debug']/(D+'.smali')).read_text())
  negative_ui(REV,root/(D+'.smali'),roots['release']/(D+'.smali'),roots['debug']/(D+'.smali'),HERE/'first-results.json')
  return roots
 def compile_trace(self,cache,work,support,run,javac):
  work.mkdir();support=[self.stub(cache,work/'stock-abi',support[-1],run),*support];out=work/'program';out.mkdir()
  run(javac,'-source','8','-target','8','-g:lines,source','-encoding','UTF-8','-proc:none','-cp',os.pathsep.join(map(str,[*support,cache/'deps/api28.jar'])),'-d',out,self.source)
  need({p.relative_to(out).as_posix() for p in out.rglob('*.class')}==set(self.data['classes']),'actual combined current single-source trace inventory')
