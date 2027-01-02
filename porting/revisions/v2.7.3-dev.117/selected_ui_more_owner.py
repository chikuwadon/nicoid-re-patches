"""Current successor UI proof without runtime donors or duplicate old extraction."""
import json,os,shutil,sys,importlib.util
from pathlib import Path
H=Path(__file__).resolve().parent;ROOT=H.parents[2];REV=H.parent
from phase5_b7_ui_proof import verify,need
from hashlib import sha256
def digest(p):return sha256(Path(p).read_bytes()).hexdigest()
def old_nico():
 s=importlib.util.spec_from_file_location('nico_previous_proof',REV/'v2.7.3-dev.114/tests/verify_nicolive.py');m=importlib.util.module_from_spec(s);s.loader.exec_module(m);return m
class SelectedUiMore:
 def __init__(self):
  self.data=d=json.loads((H/'phase5-b7-ui-ownership.json').read_text())
  need(d['no_runtime_donor'] and d['new_methods']==13 and d['full_types_added']==['NicolivePlayerFrame'],'exact reviewed new UI scope')
  need(digest(H/'phase5_b7_ui_proof.py')==d['proof_sha256'] and digest(H/'test_phase5_b7_ui_negative.py')==d['negative_sha256'],'pinned UI engine and negative fixtures')
  for g in d['groups']:
   for r in g['sources']:need(digest(ROOT/r['path'])==r['sha256'],'exact current UI source')
 def final(self,helper,material):
  for g in self.data['groups']:
   actual=material if g['id'].startswith('layout') else helper
   for n,r in g['owners'].items():need(digest(actual/'e/e/a'/(n+'.smali'))==r['actual_sha256'],'exact approved raw owner '+n)
 def verify(self,cache,work,abi,current,nico_stub,old_layout,helper,material,run,cp):
  self.final(helper,material);work.mkdir();roots={}
  for g in self.data['groups']:
   name=g['id']
   if name=='layout-existing':
    dec=old_layout/'decoded';need(digest(old_layout/'dex/classes.dex')==g['dex_sha256'],'exact approved prior layout D8')
   else:
    a=work/name;a.mkdir()
    support=[nico_stub,current,abi] if name=='nico' else [abi]
    if name=='layout-debug':program=old_layout/'program'
    else:
     program=a/'program';program.mkdir()
     run('java','-jar',cache/'deps/ecj.jar','-8','-nowarn','-g:lines,source','-encoding','UTF-8','-proc:none','-cp',os.pathsep.join(map(str,[*support,cache/'deps/api28.jar'])),'-d',program,*[ROOT/r['path'] for r in g['sources']])
    need({p.relative_to(program).as_posix() for p in program.rglob('*.class')}==set(g['classes']),'exact program class inventory')
    dex=a/'dex';dex.mkdir();cmd=['java','-Xmx420m','-cp',cache/'deps/r8.jar','com.android.tools.r8.D8',g['compiler_mode'],'--min-api',str(g['min_api']),'--lib',cache/'deps/api28.jar']
    if name=='nico':cmd+=['--lib',Path(shutil.which('java')).resolve().parents[1]]
    for p in support:cmd+=['--classpath',p]
    run(*cmd,'--output',dex,*[program/f for f in sorted(g['classes'])])
    need(digest(dex/'classes.dex')==g['dex_sha256'],'exact isolated source proof DEX '+name)
    dec=a/'decoded';run('java','-Xmx240m','-cp',cp,'com.android.tools.smali.baksmali.Main','d','-a','26','-j','1',dex/'classes.dex','-o',dec)
   need({p.relative_to(dec).as_posix():digest(p) for p in dec.rglob('*.smali') if not p.relative_to(dec).as_posix().startswith('e/e/a/')}==g['additional_generated'],'exact generated class support')
   roots[name]=dec/'e/e/a';verify(ROOT,roots[name],(material if name.startswith('layout') else helper)/'e/e/a',H/'phase5-b7-ui-ownership.json',name)
   if name=='nico':
    before=json.loads((REV/'v2.7.3-dev.114/nicolive-current.json').read_text())['owners'];after=old_nico().verify(REV,helper/'e/e/a',roots[name])
    need(set(before)==set(after),'all previous NicoLive owner proofs')
    for n,r in before.items():
     q=after[n];need(q['actual_sha256']==r['actual_sha256'] and q['actual_count']==r['actual_count'] and set(q['methods'])==set(r['methods']),'exact prior NicoLive selected method set')
     for k,b in r['methods'].items():need({x:q['methods'][k][x] for x in ('mode','paths','actual_sha256')}=={x:b[x] for x in ('mode','paths','actual_sha256')},'prior NicoLive proof result preserved')
  run(sys.executable,'-B',H/'test_phase5_b7_ui_negative.py',ROOT,roots['review'],roots['layout-existing'],roots['layout-debug'],roots['nico'],helper/'e/e/a',material/'e/e/a',H/'phase5-b7-ui-ownership.json')
 def trace(self,cache,work,abi,nico_support,run,javac):
  work.mkdir()
  for g in self.data['groups']:
   name=g['id']
   if name not in ('review','nico'):continue
   p=work/name;p.mkdir();support=[*nico_support,abi] if name=='nico' else [abi]
   run(javac,'-source','8','-target','8','-g:lines,source','-encoding','UTF-8','-proc:none','-cp',os.pathsep.join(map(str,[*support,cache/'deps/api28.jar'])),'-d',p,*[ROOT/r['path'] for r in g['sources']])
   need({f.relative_to(p).as_posix() for f in p.rglob('*.class')}==set(g['classes']),'actual current source extraction inventory '+name)
