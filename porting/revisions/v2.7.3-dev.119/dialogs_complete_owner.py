"""Complete UiDialogs source witness; preserve approved compatibility runtime."""
import json,os,sys,shutil,re,hashlib,importlib.util
from pathlib import Path
H=Path(__file__).resolve().parent;ROOT=H.parents[2];REV=H.parent
sys.path.insert(0,str(H/'tests'))
from final_proof import engine,proof
from test_final_negative import run as negative
def need(x,m):
 if not x:raise ValueError(m)
def digest(p):return hashlib.sha256(Path(p).read_bytes()).hexdigest()
def sha(s):return hashlib.sha256(s.encode()).hexdigest()
def nd(x):return '\n'.join(l for l in x.splitlines() if l.strip() and not l.strip().startswith(('.line ','.source ','#')))
def load(p,n):
 spec=importlib.util.spec_from_file_location(n,p);m=importlib.util.module_from_spec(spec);spec.loader.exec_module(m);return m
class DialogsComplete:
 def __init__(self,parent,accepted):
  self.data=d=json.loads((H/'dialogs-complete-ownership.json').read_text());need(d['public_parent_sha256']==parent['sha256'] and d['accepted_candidate']==accepted and d['complete'] and d['no_runtime_donor'] and len(d['methods'])==172,'exact complete ownership')
  self.source=ROOT/d['source']['path'];need(digest(self.source)==d['source']['sha256'],'current source')
  for f,v in d['proofs'].items():need(digest(H/f)==v,'exact proof pin')
  prev=REV/'v2.7.3-dev.118';need(digest(prev/'dialogs-final-ownership.json')==d['prior_manifest_sha256'],'prior ownership pin')
  self.old=json.loads((prev/'dialogs-final-ownership.json').read_text())
  # Import previous owner using its own revision path, with pinned accepted version.
  sys.path.insert(0,str(prev));self.prior=load(prev/'dialogs_final_owner.py','previous_dialogs_final').DialogsFinal(parent,self.old['accepted_candidate'])
 def final(self,actual):need(digest(Path(actual)/'e/e/a/UiDialogs.smali')==self.data['actual_sha256'],'exact approved raw UiDialogs')
 def verify(self,cache,work,abi,current,prior_support,actual,previous,run,cp):
  self.final(actual);work.mkdir();d=self.data
  rel=work/'related';rel.mkdir();related=load(REV/'v2.7.3-dev.104/glass_fix.py','related_canonical').compile(cache,rel,run)
  need(digest(related/'e/e/a/RelatedTabGlass280.class')==d['related_support_sha256'],'exact genuine predecessor class')
  s=[related,self.prior.stub(cache,work/'stub',abi,run),prior_support,current,abi]
  p=work/'program';p.mkdir();run('java','-jar',cache/'deps/ecj.jar','-8','-nowarn','-g:lines,source','-proc:none','-encoding','UTF-8','-cp',os.pathsep.join(map(str,[*s,cache/'deps/api28.jar'])),'-d',p,self.source)
  need({f.relative_to(p).as_posix():digest(f) for f in p.rglob('*.class')}==d['classes'],'exact compiler-only inventory')
  m=engine(REV);ap=Path(actual)/'e/e/a/UiDialogs.smali';a=m.methods(ap.read_text())
  # Exact class header/field metadata; method descriptor and access flags
  # checked independently on each current method, no generated source donor.
  def classabi(raw):return nd(m.M.sub('',raw))
  roots={};seen=set()
  for mode,g in d['generation'].items():
   q=work/mode;q.mkdir();dex=q/'dex';dex.mkdir();cmd=['java','-Xmx360m','-cp',cache/'deps/r8.jar','com.android.tools.r8.D8','--'+mode[:-2],'--min-api',mode[-2:],'--lib',cache/'deps/api28.jar','--lib',Path(shutil.which('java')).resolve().parents[1]]
   for f in s:cmd+=['--classpath',f]
   run(*cmd,'--output',dex,*[p/f for f in sorted(d['classes'])]);need(digest(dex/'classes.dex')==g['dex_sha256'],'exact generated DEX')
   dec=q/'decoded';run('java','-Xmx220m','-cp',cp,'com.android.tools.smali.baksmali.Main','d','-a','26','-j','1',dex/'classes.dex','-o',dec)
   need({f.relative_to(dec).as_posix():digest(f) for f in dec.rglob('*.smali')}==g['generated'],'exact generated definitions')
   gp=dec/'e/e/a/UiDialogs.smali';b=m.methods(gp.read_text());need(a.keys()==b.keys() and classabi(ap.read_text())==classabi(gp.read_text()),'full class/fields/method ABI')
   previous_file=Path(previous)/mode/'decoded/e/e/a/UiDialogs.smali'
   need(digest(previous_file)==self.old['generation'][mode]['generated']['e/e/a/UiDialogs.smali'],'exact predecessor generation')
   prev=m.methods(previous_file.read_text())
   for k,r in d['methods'].items():
    if r['mode']!=mode:continue
    need(sha(a[k])==r['actual_sha256'] and sha(b[k])==r['generated_sha256'],'exact selected method pins')
    ah,bh=a[k].splitlines()[0],b[k].splitlines()[0]
    if k in {'access$000(Landroid/view/View;IZ)V','lambda$inputs$0(Landroid/widget/AbsListView$OnScrollListener;Landroid/widget/AbsListView;)V'}:
     need(r['category']=='prior-executable-identical' and ah==bh.replace('.method static ','.method static synthetic ',1) and bh==prev[k].splitlines()[0],'exact retained prior compiler-only synthetic flag difference; runtime raw unchanged')
    else:need(ah==bh,'exact selected method access/ABI')
    if r['category']=='prior-executable-identical':
     need(sha(prev[k])==r['previous_generated_sha256']==self.old['methods'][k]['generated_sha256'] and nd(prev[k])==nd(b[k]) and sha(nd(b[k]))==r['normalized_sha256'],'exact prior 169 proof inputs apart from debug')
    else:need(proof(REV,k,a[k],b[k])==r['paths'],'exact new whole method proof')
    seen.add(k)
   roots[mode]=dec/'e/e/a'
  need(seen==set(a) and len(seen)==172,'all 172 actual method declarations covered')
  negative(REV,ap,roots['debug26']/'UiDialogs.smali')
  return roots
 def trace(self,cache,work,abi,prior_support,related,run,javac):
  work.mkdir();s=[related,self.prior.stub(cache,work/'stub',abi,run),prior_support,abi];out=work/'program';out.mkdir()
  run(javac,'-source','8','-target','8','-g:lines,source','-encoding','UTF-8','-proc:none','-cp',os.pathsep.join(map(str,[*s,cache/'deps/api28.jar'])),'-d',out,self.source)
  need({p.relative_to(out).as_posix() for p in out.rglob('*.class')}==set(self.data['classes']),'actual single source extraction inventory')
