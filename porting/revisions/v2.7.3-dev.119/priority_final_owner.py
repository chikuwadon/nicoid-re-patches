"""Current priority source-only compiler groups; no proof output is a runtime donor."""
import hashlib,importlib.util,json,os,shutil,sys
from pathlib import Path
H=Path(__file__).resolve().parent;REV=H.parent;ROOT=REV.parents[1];B8=REV/'v2.7.3-dev.118'
def sha(p):return hashlib.sha256(Path(p).read_bytes()).hexdigest()
def need(x,m):
 if not x:raise ValueError(m)
def load(n,p):
 spec=importlib.util.spec_from_file_location(n,p);m=importlib.util.module_from_spec(spec);spec.loader.exec_module(m);return m
def read(p):return json.loads(Path(p).read_text())
def check_source(r):
 p=ROOT/r['path'];need(p.resolve()==p and p.is_relative_to(ROOT) and sha(p)==r['sha256'],'exact source '+str(r['path']));return p
def ecj(cache,out,sources,support,run,debug='-g:lines,source'):
 out.mkdir(parents=True);run('java','-Xmx360m','-jar',cache/'deps/ecj.jar','-8','-nowarn',debug,'-encoding','UTF-8','-proc:none','-cp',os.pathsep.join(map(str,[*support,cache/'deps/api28.jar'])),'-d',out,*sources);return out
def verify_files(out,ext,pin):
 need({f.relative_to(out).as_posix():sha(f) for f in out.rglob('*'+ext)}==pin,'exact generated inventory '+str(out.name))
def generate(cache,work,program,support,mode,api,run,cp,dex_sha,generated,jdk=True):
 work.mkdir();d=work/'dex';d.mkdir();cmd=['java','-Xmx420m','-cp',cache/'deps/r8.jar','com.android.tools.r8.D8','--'+mode,'--min-api',str(api),'--lib',cache/'deps/api28.jar']
 if jdk:cmd+=['--lib',Path(shutil.which('java')).resolve().parents[1]]
 for x in support:cmd+=['--classpath',x]
 run(*cmd,'--output',d,*sorted(program.rglob('*.class')));need({x.name for x in d.iterdir()}=={'classes.dex'} and sha(d/'classes.dex')==dex_sha,'exact current generated DEX')
 dec=work/'decoded';run('java','-Xmx240m','-cp',cp,'com.android.tools.smali.baksmali.Main','d','-a','26','-j','1',d/'classes.dex','-o',dec)
 verify_files(dec,'.smali',generated);return dec

def trace_compile(cache,out,sources,support,classes,run,javac):
 out.mkdir();run(javac,'-source','8','-target','8','-g:lines,source','-encoding','UTF-8','-proc:none','-cp',os.pathsep.join(map(str,[*support,cache/'deps/api28.jar'])),'-d',out,*sources)
 need({p.relative_to(out).as_posix() for p in out.rglob('*.class')}==set(classes),'exact actual current javac source class inventory')
 return out

def proof_pins(d):
 for name,h in d['proof_files'].items():need(sha(H/name)==h,'current proof engine bytes '+name)

def derive_selected():
 d={}
 def add(n,r,methods):
  t='Le/e/a/'+n+';';need(t not in d and methods,'unique current selected owner '+t)
  d[t]={'actual_sha256':r['actual_sha256'],'methods':{k:r['methods'][k]['actual_sha256'] for k in sorted(methods)}}
 i=read(H/'inline-last-ownership.json');add('VideoTabInlineController248',i,set(i['methods']))
 q=read(H/'dialogs-complete-ownership.json');add('UiDialogs',q,{k for k,r in q['methods'].items() if r['category']!='prior-executable-identical'})
 for n,r in read(H/'state-full-ownership.json')['owners'].items():add(n,r,set(r['methods']))
 for g in read(H/'playback-b9-ownership.json')['groups']:
  for n,r in g['owners'].items():add(n,r,set(r['methods']))
 return d

def selected_methods():
 d=read(H/'selected-methods.json');need(d==derive_selected(),'exact current selected method proof receipts')
 return {t:set(x['methods']) for t,x in d.items()}

def final(helper,material):
 d=read(H/'selected-methods.json');need(d==derive_selected(),'exact approved selection ledger')
 for t,x in d.items():
  f=Path(helper)/(t[1:-1]+'.smali');need(sha(f)==x['actual_sha256'],'exact selected current actual raw '+t)
  import re
  methods={m.splitlines()[0].split()[-1]:hashlib.sha256(m.encode()).hexdigest() for m in re.findall(r'(?ms)^\.method [^\n]+\n.*?^\.end method',f.read_text())}
  for k,h in x['methods'].items():need(methods[k]==h,'exact selected runtime method '+t+' '+k)

def inline_support(cache,work,abi,oldstub,run):
 d=read(H/'inline-last-ownership.json');proof_pins(d);stub=check_source(d['stub']);need(d['stub']['sha256']==d['stock_abi']['stub_source_sha256'],'exact stock VideoView source ABI')
 s=ecj(cache,work/'video-stub',[stub],[],run,'-g:none');verify_files(s,'.class',{'com/devbrackets/android/exomedia/ui/widget/VideoView.class':d['stock_abi']['stub_class_sha256']})
 return [s,oldstub]

def verify_inline(cache,work,history,old114,old118,actual,abi,current,run,cp):
 work.mkdir();d=read(H/'inline-last-ownership.json');g=read(H/'prior-generation-receipt.json');need(sha(H/'prior-generation-receipt.json')==d['prior_receipt_sha256'],'prior reproduction receipt')
 old=read(B8/'inline-final-ownership.json');need(check_source(d['prior_source'])==ROOT/old['source']['path'],'exact predecessor current source')
 before=old118/'phase5-batch8/inline-final';support=inline_support(cache,work,abi,before/'stock-abi',run)+[old114/'fix113/bridge/program',history/'phase5-batch3/current/abi/program',current,abi]
 program=ecj(cache,work/'program',[check_source(d['source'])],support,run);verify_files(program,'.class',g['classes'])
 prev=load('inline_prior_b9',REV/'v2.7.3-dev.117/tests/verify_inline_more.py');p=prev.module('engine_b9',REV/'v2.7.3-dev.114/tests/verify_nicolive.py').engine(REV)
 new=load('inline_last_b9',H/'tests/verify_inline_last.py');neg=load('inline_last_neg_b9',H/'tests/test_inline_last_negative.py');D=prev.D
 roots={};total=0
 for mode in ('release','debug'):
  row=g[mode];dec=generate(cache,work/mode,program,support,mode,26,run,cp,row['dex_sha256'],{'e/e/a/'+n:h for n,h in row['generated'].items()});roots[mode]=dec/'e/e/a'
  olddir=before/mode/'decoded/e/e/a';a,b=[prev.rename((f/(D+'.smali')).read_text()) for f in (olddir,roots[mode])]
  am,bm=p.methods(a),p.methods(b);need(p.classabi(a)==p.classabi(b) and set(am)==set(bm),'exact prior Inline class declaration and method set')
  keys={k for k,r in old['methods'].items() if r['generation']==mode};need(len(keys)==row['prior_selected_exact_nondebug'] and all(p.u.cc.norm(p.v,am[k])==p.u.cc.norm(p.v,bm[k]) for k in keys),'all prior selected Inline executable bodies unchanged')
  total+=len(keys);nested=sorted(f.name for f in olddir.glob('*.smali') if f.stem!=D);need(nested==row['nested_exact_nondebug'],'prior generated nested inventory')
  for n in nested:need(p.u.cc.norm(p.v,(olddir/n).read_text())==p.u.cc.norm(p.v,(roots[mode]/n).read_text()),'all prior generated nested bodies exact '+n)
 need(total==204,'prior Inline 204 selected')
 f=actual/'e/e/a'/(D+'.smali');actual_text=f.read_text();gen_text=(roots['debug']/(D+'.smali')).read_text();am=p.methods(actual_text);bm=p.methods(prev.rename(gen_text));need(sha(f)==d['actual_sha256'] and sha(roots['debug']/(D+'.smali'))==d['generated_sha256'],'actual and generated Inline whole pins')
 install=load('install_complete_b9',H/'tests/verify_install.py');install_neg=load('install_complete_neg_b9',H/'tests/test_install_negative.py')
 for k,r in d['methods'].items():
  a,b=am[k],bm[k];mode,x,y=install.prove(p,prev,a,b) if k.startswith('install(') else new.proof(p,prev,k,a,b)
  need((mode,[x,y],prev.sha(a),prev.sha(b))==(r['mode'],r['paths'],r['actual_sha256'],r['generated_sha256']),'exact additional Inline method proof '+k)
  need(r['source_span'] in check_source(d['source']).read_text() and prev.sha(r['source_span'])==r['source_span_sha256'],'exact selected Inline source span '+k)
 neg.verify(p,prev,new,actual_text,gen_text)
 k=next(k for k in d['methods'] if k.startswith('install('));install_neg.verify(p,prev,install,am[k],bm[k])
 print('PASS successor current Inline prior 204 and',len(d['methods']),'new actual methods, all prior nested and worker proofs retained',flush=True)

def trace_inline(cache,work,support,run,javac):
 work.mkdir();d=read(H/'inline-last-ownership.json');g=read(H/'prior-generation-receipt.json');module=load('inline_old_trace_b9',B8/'inline_final_owner.py');old=module.InlineFinalOwner(ROOT,'b617940948c72e23ea14cc536ff1400ea914a8967e928397958d550eac236c90','58f8532aa4e2494c5ea5b10486e7a0978cc9fc34da245ebfb648ce36ba7642ab')
 oldstub=old.stub(cache,work/'old-stock-abi',support[-1],run);s=inline_support(cache,work,support[-1],oldstub,run)
 trace_compile(cache,work/'program',[check_source(d['source'])],[*s,*support],g['classes'],run,javac)

def dialog_owner():
 from dialogs_complete_owner import DialogsComplete
 return DialogsComplete({'sha256':'b617940948c72e23ea14cc536ff1400ea914a8967e928397958d550eac236c90'},'da22e7446c9694da2a2c1c94c346a0c43aa5f2f023bc14248b12708118624290')
def trace_dialogs(cache,work,abi,prior_support,related,run,javac):
 dialog_owner().trace(cache,work,abi,prior_support,related,run,javac)

def icons_stub(parent,cache,work,run,cp):
 d=read(H/'playback-b9-ownership.json');proof_pins(d);work.mkdir();m=load('sdk3_abi_actual_b9',H/'sdk3_abi_receipt.py');dex=work/'sdk3.dex';m.extract(parent,dex);dec=work/'decoded'
 run('java','-Xmx220m','-cp',cp,'com.android.tools.smali.baksmali.Main','d','-a','28','-j','1','--classes','Le/e/a/PlayerActions281;,Le/e/a/CastGlyph282;',dex,'-o',dec)
 sources=[check_source(r) for r in d['stubs']];program=ecj(cache,work/'program',sources,[],run,'-g:none');need(m.verify(dec,H/'compile-only/icons',program)==read(H/'sdk3-abi-receipt.json'),'exact real nested Cast ABI')
 verify_files(program,'.class',{'e/e/a/'+n+'.class':r['class'] for n,r in m.TYPES.items()});return program

def verify_icons(parent,cache,work,history,old118,actual,abi,oldcurrent,run,cp):
 work.mkdir();d=read(H/'playback-b9-ownership.json');st=icons_stub(parent,cache,work/'sdk-stub',run,cp);support=[st,history/'phase5-batch2/ui/stub',oldcurrent,abi];roots={}
 for g in d['groups']:
  name=g['id'];sources=[check_source(r) for r in g['sources']]
  for profile in [name+'-final',name+'-final-debug']:
   a=work/profile;a.mkdir();spec=d['profiles'][profile];debug=profile.endswith('-debug');prg=ecj(cache,a/'program',sources,support,run,'-g' if debug else '-g:lines,source');verify_files(prg,'.class',spec['classes'])
   roots[profile]=generate(cache,a/'generated',prg,support,'debug' if debug else 'release',26,run,cp,spec['dex_sha256'],spec['generated'])
 previous={n:old118/'phase5-batch8/playback-remaining'/n/'decoded' for n in ('presentation','icons')};m=load('playback_b9_selected',H/'tests/verify_playback_b9.py')
 m.verify(REV,actual,{n:roots[n+'-final'] for n in ('presentation','icons')},roots['icons-final-debug'],previous,read(H/'playback-b9-proof.json'),presentation_debug=roots['presentation-final-debug'])
 run(sys.executable,'-B',H/'tests/test_playback_b9_negative.py',REV,actual,roots['presentation-final'],roots['icons-final'],roots['icons-final-debug'],roots['presentation-final-debug'])

def state_owner():
 sys.path.insert(0,str(ROOT/'porting/source-ownership'));sys.path.insert(0,str(H));from state_full_owner import StateFullOwner
 return StateFullOwner(ROOT,{'sha256':'b617940948c72e23ea14cc536ff1400ea914a8967e928397958d550eac236c90'},'da22e7446c9694da2a2c1c94c346a0c43aa5f2f023bc14248b12708118624290')

def verify_state(parent,cache,work,history,old115,old117,old118,actual,abi,oldcurrent,run,cp):
 support=[old115/'phase5-batch5/mini-next/stub',old117/'phase5-batch7/state-next/stub/support',history/'phase5-batch3/current/abi/program',oldcurrent,abi]
 roots=state_owner().verify(cache,work,support,actual,old118/'phase5-batch8/playback-remaining/state/decoded',run,cp,parent_mpp=parent)
 need(sha(H/'tests/test_state_full_negative.py')=='abe55bfc966deee2f6a478a3635e7d2ec760036d95c394ee303f9702a8fb686a','exact state negative test')
 run(sys.executable,'-B',H/'tests/test_state_full_negative.py',REV,actual,roots['standard'],roots['vars'])
 return roots


def verify_current(parent,cache,stage,history,old114,old115,old116,old117,old118,actual,material,native,abi,current,oldcurrent,public,run,cp):
 final(actual,material)
 verify_inline(cache,stage/'inline-full',history,old114,old118,actual,abi,current,run,cp)
 dialog_owner().verify(cache,stage/'dialogs',abi,current,old115/'phase5-batch5/insets/stub',actual,old118/'phase5-batch8/dialogs-final',run,cp)
 verify_state(parent,cache,stage/'state-full',history,old115,old117,old118,actual,abi,oldcurrent,run,cp)
 verify_icons(parent,cache,stage/'playback-ui',history,old118,actual,abi,oldcurrent,run,cp)
