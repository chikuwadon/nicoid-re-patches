"""Final current Review and MyPage source-only proof."""
from pathlib import Path
import hashlib,json,os,sys,shutil
from phase5_b8_mypage_proof import verify as page,need
from phase5_b8_review_proof import verify as review
H=Path(__file__).resolve().parent;ROOT=H.parents[2]
def sha(p):return hashlib.sha256(Path(p).read_bytes()).hexdigest()
class UiFinalOwner:
 def __init__(self):
  self.page=p=json.loads((H/'phase5-b8-mypage-ownership.json').read_text());self.review=r=json.loads((H/'phase5-b8-review-ownership.json').read_text())
  self.native=json.loads((H/'review-native-receipt.json').read_text())
  need(p['no_runtime_donor'] and r['no_runtime_donor'] and p['new_methods']==2 and r['new_actual_logic_methods']==5 and r['retained_compiler_glue']==1 and not r['unproved'],'actual reviewed 2+6 source-only methods')
  for t in [p['source'],p['stub'],r['source'],*self.native['compile_only_sources']]:need(sha(ROOT/t['path'])==t['sha256'],'exact current source and compile-only ABI')
 def final(self,helper,material):
  for spec,root in ((self.page,material),(self.review,helper)):
   for n,r in spec['owners'].items():need(sha(root/'e/e/a'/(n+'.smali'))==r['actual_sha256'],'exact retained runtime '+n)
  p=self.page['stub'];text=(helper/'e/e/a'/(p['actual_class'][7:-1]+'.smali')).read_text()
  need(hashlib.sha256(text.encode()).hexdigest()==p['actual_sha256'] and p['actual_target'] in text,'actual existing callback capture ABI')
  for n,s in self.native['existing_helper_abi'].items():need(sha(helper/'e/e/a'/(n+'.smali'))==s,'actual approved legacy seek target')
 def stub(self,cache,work,group,run):
  work.mkdir()
  if group=='page':
   spec=self.page['stub'];src=[ROOT/spec['path']];expected={'e/e/a/'+Path(spec['path']).stem+'.class':spec['class_sha256']}
  else:src=[ROOT/x['path'] for x in self.native['compile_only_sources']];expected=self.native['compile_only_classes']
  run('java','-jar',cache/'deps/ecj.jar','-8','-nowarn','-g:none','-proc:none','-cp',cache/'deps/api28.jar','-d',work,*src)
  need({p.relative_to(work).as_posix():sha(p) for p in work.rglob('*.class')}==expected,'exact compile-only ABI classes')
  return work
 def verify(self,cache,work,abi,helper,material,run,cp):
  self.final(helper,material);work.mkdir();roots={}
  for group,spec in [('page',self.page),('review',self.review)]:
   area=work/group;area.mkdir();stub=self.stub(cache,area/'stub',group,run)
   if group=='review':run(sys.executable,'-B',H/'verify_review_native_abi.py',ROOT,stub,helper/'e/e/a',abi,H/'review-native-receipt.json')
   clazz=area/'program';clazz.mkdir()
   def compile(target,flags,expected):
    run('java','-jar',cache/'deps/ecj.jar','-8','-nowarn',flags,'-proc:none','-encoding','UTF-8','-cp',os.pathsep.join(map(str,[stub,abi,cache/'deps/api28.jar'])),'-d',target,ROOT/spec['source']['path'])
    need({p.relative_to(target).as_posix() for p in target.rglob('*.class')}==set(expected),'exact isolated program classes')
   compile(clazz,'-g:lines,source',spec['classes'])
   variants=[('release',clazz,'--release','15',spec['release_dex_sha256'],spec['additional_generated']),('debug',clazz,'--debug','15',spec['debug_dex_sha256'],spec['debug_additional_generated'])] if group=='page' else []
   if group=='review':
    vars=area/'vars-program';vars.mkdir();compile(vars,'-g',spec['vars_classes'])
    variants=[('standard',clazz,'--debug','26',spec['dex_sha256'],spec['additional_generated']),('vars',vars,'--debug','26',spec['vars_dex_sha256'],spec['vars_additional_generated'])]
   got={}
   for mode,p,flag,api,pin,other in variants:
    a=area/mode;a.mkdir();dex=a/'dex';dex.mkdir();cmd=['java','-Xmx420m','-cp',cache/'deps/r8.jar','com.android.tools.r8.D8',flag,'--min-api',api,'--lib',cache/'deps/api28.jar']
    if group=='page' and mode=='release':cmd+=['--lib',Path(shutil.which('java')).resolve().parents[1]]
    run(*cmd,'--classpath',stub,'--classpath',abi,'--output',dex,*sorted(p.rglob('*.class')))
    need(sha(dex/'classes.dex')==pin,'exact isolated generated proof dex '+group+' '+mode)
    dec=a/'decoded';run('java','-Xmx240m','-cp',cp,'com.android.tools.smali.baksmali.Main','d','-a','26','-j','1',dex/'classes.dex','-o',dec)
    need({p.relative_to(dec).as_posix():sha(p) for p in dec.rglob('*.smali') if not p.relative_to(dec).as_posix().startswith('e/e/a/')}==other,'exact generated non-owner support')
    got[mode]=dec/'e/e/a'
   roots[group]=got
   if group=='page':page(ROOT,got['release'],got['debug'],material/'e/e/a',H/'phase5-b8-mypage-ownership.json')
   else:review(ROOT,got['standard'],got['vars'],helper/'e/e/a',H/'phase5-b8-review-ownership.json')
  run(sys.executable,'-B',H/'test_phase5_b8_mypage_negative.py',ROOT,material/'e/e/a',roots['page']['release'])
  run(sys.executable,'-B',H/'test_phase5_b8_review_negative.py',ROOT,helper/'e/e/a',roots['review']['standard'],roots['review']['vars'],H/'phase5-b8-review-ownership.json')
  return roots
 def trace(self,cache,work,abi,run,javac):
  work.mkdir()
  for group,spec in [('page',self.page),('review',self.review)]:
   a=work/group;a.mkdir();stub=self.stub(cache,a/'stub',group,run);out=a/'program';out.mkdir()
   run(javac,'-source','8','-target','8','-g:lines,source','-encoding','UTF-8','-proc:none','-cp',os.pathsep.join(map(str,[stub,abi,cache/'deps/api28.jar'])),'-d',out,ROOT/spec['source']['path'])
   need({p.relative_to(out).as_posix() for p in out.rglob('*.class')}==set(spec['classes']),'single actual current UI source trace')
