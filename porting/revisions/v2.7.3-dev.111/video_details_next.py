"""Phase5 batch2 exact current VideoDetails method source provenance.

The three enclosing classes are still partial. All runtime definitions remain
raw and unchanged; compiler-only historical factories retain actual generated
SAM target bodies, but their outer shells are never distributed. New selected
methods use exact post-compile ABI/instruction parity or complete typed effects
and caught exception paths. Remaining 12 are explicitly unproven.
"""
import hashlib,importlib.util,json,os,re,shutil
from pathlib import Path
from zipfile import ZipFile
SRC='porting/source-ownership/fragments/phase5-batch2-video/java/e/e/a/VideoDetails.java'
REV='porting/revisions/v2.7.3-dev.110/'
P1=REV+'video_details_owner.py';P1LOCK=REV+'video-details.json'
ENGINE='porting/revisions/v2.7.3-dev.109/tests/verify_media.py'
PKG='e/e/a/'
PROOF_ONLY={'VideoDetails':{'proofFollowFactories(Landroid/widget/Button;Ljava/lang/String;Lorg/json/JSONObject;Z)V','proofLikeAdapter(Le/e/a/VideoDetails$LikeIcon;)Landroid/view/ViewTreeObserver$OnPreDrawListener;'},'VideoDetails$SeriesPage':{'proofLoadAdapters()V'},'VideoDetails$TreePage':set()}
ZERO_LOOPS={('VideoDetails$SeriesPage','lambda$5$e-e-a-VideoDetails$SeriesPage(Le/e/a/NetworkTask;ILorg/json/JSONArray;)V'),('VideoDetails$TreePage','lambda$3$e-e-a-VideoDetails$TreePage(Le/e/a/NetworkTask;ILorg/json/JSONArray;)V')}
def need(ok,e):
    if not ok:raise ValueError(e)
def sha(data):return hashlib.sha256(data).hexdigest()
def digest(p):return sha(Path(p).read_bytes())
def module(root,path):
    sp=importlib.util.spec_from_file_location(Path(path).stem,root/path);m=importlib.util.module_from_spec(sp);sp.loader.exec_module(m);return m

def canonical(s,engine):
    # Full label correspondence includes catch regions and dispatch, not debug offsets.
    ls=engine.nd(s.replace('const-string/jumbo ','const-string '));labels={a:':L'+str(i) for i,a in enumerate(x for x in ls if x.startswith(':'))}
    return [re.sub(r':(?:cond|goto|try_start|try_end|catch|catchall)_[0-9a-f]+',lambda m:labels.get(m[0],m[0]),x) for x in ls if x!='nop']

def zero_loop(a,g,engine):
    # Literal p1=0 dominates the only copied zero; no branch can enter the
    # region from outside after the origin; all backedges enter after the copy.
    ls=engine.nd(g);need(ls.count('move p2, p1')==ls.count('const/4 p1, 0x0')==1,'exact pagination zero-copy anchors')
    start=ls.index('const/4 p1, 0x0');end=ls.index('move p2, p1');need(start<end,'dominating zero assignment')
    for i,l in enumerate(ls[start+1:end],start+1):
        # Any operation writing the first operand p1 is forbidden. Calls and
        # field writes only read their registers; branch conditions read too.
        if l.startswith(':'):continue
        need(not re.match(r'(?:const\S*|move\S*|[is]get\S*|aget\S*|new-\S*|add\S*|sub\S*|mul\S*|div\S*|rem\S*|and\S*|or\S*|xor\S*|sh[lr]\S*|cmp\S*|check-cast|instance-of|array-length) p1(?:,|$)',l),'pagination zero overwritten')
    inner=set(l for l in ls[start+1:end] if l.startswith(':'))
    for i,l in enumerate(ls):
        if start<=i<=end:continue
        need(not any(re.search(r'(?<!\w)'+re.escape(label)+r'(?!\w)',l) for label in inner),'branch enters zero-copy region without origin')
    need(canonical(a,engine)==canonical(g.replace('move p2, p1','const/4 p2, 0x0',1),engine),'pagination all CFG/opcode/receiver parity')
    return [0,0]

def compare_method(a,g,n,k,mode,old,engine):
    if mode=='normalized':need(canonical(a,engine)==canonical(g,engine),'complete instruction/label/exception parity '+k);return [0,0]
    if mode=='zero-loop':need((n,k) in ZERO_LOOPS,'unreviewed loop');return zero_loop(a,g,engine)
    need(mode=='effects','unknown proof mode')
    if ' static ' not in a.splitlines()[0] and ' static ' not in g.splitlines()[0]:a=old.static_receiver(a,n,k);g=old.static_receiver(g,n,k)
    result=engine.compare(a,g,max_branches=16 if k.startswith('metadata(') else 8,nested=True)
    return list(result)

def verify_pair(root,generated,public,final,spec):
    old=module(root,P1);engine=module(root,ENGINE);prior=json.loads((root/P1LOCK).read_text());prior_engine=old.engine_from(root)
    need(old.inventory(generated,'.smali')==set(spec['generated']) and all(digest(generated/k)==v for k,v in spec['generated'].items()),'exact complete generated D8 inventory')
    for tree in (public,final):
        need({p.stem for p in (tree/PKG).glob('VideoDetails*.smali')}==old.ALL,'public/final type inventory drift')
        need(all(digest(tree/(PKG+n+'.smali'))==h for n,h in prior['actual'].items()),'approved/public VideoDetails runtime changed')
    alias={r['generated']:n for n,r in spec['adapters'].items()};need(set(spec['adapters'])==old.ADAPTERS and len(alias)==40,'exact adapter inventory')
    for n,row in spec['adapters'].items():
        g=(generated/(PKG+row['generated']+'.smali')).read_text();a=(final/(PKG+n+'.smali')).read_text();body,target,kind=old.strip_sam(g,row['generated'],n)
        need(body==a and target==row['target']==prior['adapters'][n]['target'] and kind==row['invoke']==prior['adapters'][n]['invoke'],'complete prior SAM capture/target/ABI '+n)
        holder,method=target.split('->');actual=old.methods((final/(holder[1:-1]+'.smali')).read_text());need(method in actual and ((' static ' in actual[method].splitlines()[0])==(kind=='static')),'SAM target actual dispatch '+target)
    for n,mode in prior['complete'].items():
        a=(final/(PKG+n+'.smali')).read_text();g=(generated/(PKG+n+'.smali')).read_text();need(old.complete_type(a,g,n,prior_engine)==mode,'prior complete handwritten type drift '+n)
    totals=[];paths=caught=0
    for n,rows in spec['partial'].items():
        a=old.methods((final/(PKG+n+'.smali')).read_text());g=old.methods(old.outer_alias((generated/(PKG+n+'.smali')).read_text(),alias));need(set(g)-set(a)==PROOF_ONLY[n],'proof-only extra methods drift')
        need(set(rows['methods'])|set(rows['unproven'])==set(a) and not set(rows['methods'])&set(rows['unproven']) and set(prior['partial'][n]['methods'])<=set(rows['methods']),'full current/previous method census')
        need(rows['total']==len(a),'current method total')
        for k,r in rows['methods'].items():
            need(k in g and sha(a[k].encode())==r['actual_sha256'] and sha(g[k].encode())==r['generated_sha256'],'typed method raw pin '+n+' '+k)
            p=compare_method(a[k],g[k],n,k,r['mode'],old,engine);need(p==r['paths'],'complete effects and exception proof '+n+' '+k);paths+=p[0];caught+=p[1]
        totals.append((n,len(rows['methods']),len(a)))
    need(totals==[('VideoDetails',67,77),('VideoDetails$SeriesPage',10,11),('VideoDetails$TreePage',7,8)],'exact selected and residual methods')
    need([paths,caught]==spec['effect_paths'],'exact complete effect/caught count')
    print('PASS VideoDetails 40 SAM + 8 prior complete handwritten types; 84/96 partial methods (+47), 12 unproven; normal/caught effects',paths,caught,flush=True)

class VideoDetailsNextOwner:
    def __init__(self,root,manifest,*,parent,accepted,competing=()):
        self.root=root;self.data=d=json.loads(Path(manifest).read_text());self.source=root/SRC
        need(d['schema']==1 and d['public_parent']==parent and d['approved_parent']==accepted and d['source']==SRC,'exact VideoDetails successor source/parent')
        need(digest(self.source)==d['source_sha256'] and digest(root/P1)==d['prior_owner_sha256'] and digest(root/P1LOCK)==d['prior_manifest_sha256'] and digest(root/ENGINE)==d['effect_engine_sha256'],'exact prior source/proof and successor source hash')
        prior=json.loads((root/P1LOCK).read_text());need(digest(root/prior['source'])==prior['source_sha256'],'prior raw source untouched')
        need(set(d['partial'])==set(prior['partial']) and set(d['adapters'])==set(prior['adapters']),'exact owner scope')
        self.defs={'L'+PKG+n+';' for n in prior['actual']};need(not self.defs&set(competing),'VideoDetails competing owner scope')
    def verify(self,abi,cache,work,public,final,runner,smali_cp):
        work.mkdir();out=work/'program';out.mkdir()
        runner('java','-Xmx320m','-jar',cache/'deps/ecj.jar','-8','-nowarn','-g:lines,source','-encoding','UTF-8','-proc:none','-cp',os.pathsep.join(map(str,[cache/'deps/api28.jar',abi])),'-d',out,self.source)
        need({x.relative_to(out).as_posix() for x in out.rglob('*.class')}==set(self.data['classes']),'exact successor ECJ class inventory')
        j=work/'proof-only.jar'
        with ZipFile(j,'x') as z:
            for p in sorted(out.rglob('*.class')):z.write(p,p.relative_to(out).as_posix())
        dex=work/'dex';dex.mkdir()
        runner('java','-Xmx512m','-cp',cache/'deps/r8.jar','com.android.tools.r8.D8','--debug','--min-api','26','--lib',cache/'deps/api28.jar','--lib',Path(shutil.which('java')).resolve().parents[1],'--classpath',abi,'--output',dex,j)
        need({x.name for x in dex.iterdir()}=={'classes.dex'},'exact successor D8 inventory')
        target=work/'decoded';runner('java','-Xmx256m','-cp',smali_cp,'com.android.tools.smali.baksmali.Main','d','-a','26','-j','1',dex/'classes.dex','-o',target)
        verify_pair(self.root,target,public,final,self.data)
