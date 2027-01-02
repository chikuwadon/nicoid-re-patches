"""All 51 VideoDetails types/201 real methods have complete current Java provenance.

Both actual public and approved runtime remain byte-identical. Four explicit
proof-only factory methods maintain retired natural D8 adapters and are not
runtime members. Full debug is used only to prove the original reflection
array allocation order; neither proof compiler output becomes a runtime donor.
"""
import hashlib,importlib.util,json,os,re,shutil
from pathlib import Path
from zipfile import ZipFile
SRC='porting/source-ownership/fragments/phase5-batch3-video/java/e/e/a/VideoDetails.java'
R1='porting/revisions/v2.7.3-dev.110/'
R2='porting/revisions/v2.7.3-dev.111/'
ENGINE='porting/revisions/v2.7.3-dev.109/tests/verify_media.py'
PKG='e/e/a/'
REFLECT='lambda$10(Ljava/lang/reflect/Method;Le/e/a/VideoDetails$LikeIcon;Landroid/os/Bundle;Landroid/widget/LinearLayout;Lorg/json/JSONObject;Landroid/view/View;)V'
PROOF_ONLY={'VideoDetails':{'proofFollowFactories(Landroid/widget/Button;Ljava/lang/String;Lorg/json/JSONObject;Z)V','proofLikeAdapter(Le/e/a/VideoDetails$LikeIcon;)Landroid/view/ViewTreeObserver$OnPreDrawListener;','proofTagAdapter(Landroid/content/Context;Ljava/lang/String;)Landroid/view/View$OnClickListener;'},'VideoDetails$SeriesPage':{'proofLoadAdapters()V'},'VideoDetails$TreePage':set()}
def need(ok,e):
    if not ok:raise ValueError(e)
def sha(data):return hashlib.sha256(data).hexdigest()
def digest(p):return sha(Path(p).read_bytes())
def load_module(path):
    sp=importlib.util.spec_from_file_location(Path(path).stem,path);m=importlib.util.module_from_spec(sp);sp.loader.exec_module(m);return m

def metadata(text,old):
    return '\n'.join(l for l in old.METHOD.sub('',text).splitlines() if l.strip() and l.strip() not in ('# direct methods','# virtual methods'))
def context(root,here):
    old=load_module(root/(R1+'video_details_owner.py'));prev=load_module(root/(R2+'video_details_next.py'));engine=load_module(root/ENGINE);mon=load_module(here/'monitor_proof.py');net=load_module(here/'network_request_proof.py');return old,prev,engine,mon,net

def compare_method(a,g,n,k,mode,root,here,*,modules=None):
    old,prev,engine,mon,net=modules or context(root,here)
    if mode=='monitor':need(n=='VideoDetails' and k in mon.MONITOR_NAMES,'exact monitor proof scope');return mon.compare(a,g,engine)
    if mode=='network':need(n=='VideoDetails' and k==net.SIG,'exact network scope');return net.compare(a,g,engine)
    if mode=='reflection-debug':need(n=='VideoDetails' and k==REFLECT,'exact debug method scope');return list(engine.compare(a,g,max_branches=8,nested=True))
    if mode=='current-effects':
        if ' static ' not in a.splitlines()[0] and ' static ' not in g.splitlines()[0]:a=old.static_receiver(a,n,k);g=old.static_receiver(g,n,k)
        return list(engine.compare(a,g,max_branches=16,nested=True))
    return prev.compare_method(a,g,n,k,mode,old,engine)

def verify_pair(root,here,generated,debug,public,final,spec):
    modules=context(root,here);old,prev,engine,mon,net=modules;prior=json.loads((root/(R1+'video-details.json')).read_text());prior2=json.loads((root/(R2+'video-details-next.json')).read_text());prior_engine=old.engine_from(root)
    for tree,expected in ((generated,spec['generated']),(debug,spec['debug_generated'])):
        need(old.inventory(tree,'.smali')==set(expected) and all(digest(tree/k)==v for k,v in expected.items()),'exact compiler output inventory + hashes')
    for tree in (public,final):
        need({p.stem for p in (tree/PKG).glob('VideoDetails*.smali')}==old.ALL,'complete actual public/final type census')
        need(all(digest(tree/(PKG+n+'.smali'))==h for n,h in prior['actual'].items()),'approved raw VideoDetails runtime changed')
        txt=(tree/(PKG+'VideoDetails.smali')).read_text();need('.field private static final DETAILS:Ljava/util/Map;' in txt and len(re.findall(r'(?m)^    sput-object [vp]\d+, Le/e/a/VideoDetails;->DETAILS:Ljava/util/Map;$',txt))==1,'exact private immutable monitor lock field')
    alias={r['generated']:n for n,r in spec['adapters'].items()};need(set(spec['adapters'])==old.ADAPTERS and len(alias)==40,'complete natural adapter scope')
    for n,row in spec['adapters'].items():
        g=(generated/(PKG+row['generated']+'.smali')).read_text();a=(final/(PKG+n+'.smali')).read_text();body,target,kind=old.strip_sam(g,row['generated'],n)
        need(body==a and target==row['target']==prior['adapters'][n]['target'] and kind==row['invoke']==prior['adapters'][n]['invoke'],'exact same adapter capture/target/ABI '+n)
        holder,method=target.split('->');actual=old.methods((final/(holder[1:-1]+'.smali')).read_text());need(method in actual and ((' static ' in actual[method].splitlines()[0])==(kind=='static')),'actual SAM target dispatch '+target)
    hand=0
    for n,mode in prior['complete'].items():
        a=(final/(PKG+n+'.smali')).read_text();g=(generated/(PKG+n+'.smali')).read_text();need(old.complete_type(a,g,n,prior_engine)==mode,'prior complete handwritten type proof '+n);hand+=len(old.methods(a))
    need(hand==25,'prior nested handwritten census')
    total=paths=caught=0;newpaths=newcaught=0
    for n,rows in spec['methods'].items():
        atext=(final/(PKG+n+'.smali')).read_text();gtext=old.outer_alias((generated/(PKG+n+'.smali')).read_text(),alias)
        need(metadata(atext,old)==metadata(gtext,old),'complete class field/annotation/access flags ABI '+n)
        a=old.methods(atext);g=old.methods(gtext);need(set(g)-set(a)==PROOF_ONLY[n] and set(rows)==set(a),'complete real methods + explicit proof-only factories '+n)
        for k,r in rows.items():
            chosen=g[k]
            if n=='VideoDetails' and k==REFLECT:chosen=old.methods((debug/(PKG+n+'.smali')).read_text())[k]
            need(sha(a[k].encode())==r['actual_sha256'] and sha(chosen.encode())==r['generated_sha256'],'exact method source/approved DEX pin '+n+' '+k)
            p=compare_method(a[k],chosen,n,k,r['mode'],root,here,modules=modules);need(p==r['paths'],'exact method proof census '+k)
            if k in prior2['partial'][n]['methods']:
                before=prior2['partial'][n]['methods'][k];need(p==before['paths'] and r['mode']==before['mode'],'prior 84 method proof route/effects drift')
            else:newpaths+=p[0];newcaught+=p[1]
            total+=1;paths+=p[0];caught+=p[1]
    need(total==96 and total+hand+80==201 and [paths,caught]==spec['effect_paths'] and [newpaths,newcaught]==spec['new_effect_paths'],'all 201 actual methods and exact effects census')
    print('PASS 51 VideoDetails types/201 real methods complete source provenance, four proof-only factories excluded; new normal/caught',newpaths,newcaught,flush=True)

class VideoDetailsCompleteOwner:
    def __init__(self,root,manifest,*,parent,accepted,competing=()):
        self.root=root;self.here=Path(manifest).parent;self.data=d=json.loads(Path(manifest).read_text());self.source=root/SRC
        need(d['schema']==1 and d['public_parent']==parent and d['approved_parent']==accepted and d['source']==SRC,'exact complete VideoDetails source/parents')
        need(digest(self.source)==d['source_sha256'] and digest(root/(R1+'video-details.json'))==d['prior1_sha256'] and digest(root/(R2+'video-details-next.json'))==d['prior2_sha256'] and digest(root/ENGINE)==d['effect_engine_sha256'],'complete current + prior owner SHA')
        need(all(digest(self.here/k)==h for k,h in d['proof_files'].items()),'exact complete proof component files')
        p=json.loads((root/(R1+'video-details.json')).read_text());p2=json.loads((root/(R2+'video-details-next.json')).read_text());need(digest(root/p['source'])==p['source_sha256'] and digest(root/p2['source'])==p2['source_sha256'],'historical source contracts retained')
        need(set(d['methods'])==set(p2['partial']) and set(d['adapters'])==set(p['adapters']),'exact complete owner class scope')
        self.defs={'L'+PKG+n+';' for n in p['actual']};need(len(self.defs)==51 and not self.defs&set(competing),'competing complete VideoDetails owner')
    def network(self,public_mpp,cache,work,runner,smali_cp):
        m=load_module(self.here/'video_openapi_abi.py');return m.prepare(public_mpp,work,cache,self.here/'compile-only/ReadOnlyConnection239.java',self.data,runner,smali_cp)
    def verify(self,abi,cache,work,public,final,runner,smali_cp,*,public_mpp):
        work.mkdir();extra=self.network(public_mpp,cache,work/'stable-network-abi',runner,smali_cp)
        outputs=[]
        for name,flags in [('line','-g:lines,source'),('debug','-g')]:
            area=work/name;area.mkdir();out=area/'program';out.mkdir()
            runner('java','-Xmx280m','-jar',cache/'deps/ecj.jar','-8','-nowarn',flags,'-encoding','UTF-8','-proc:none','-cp',os.pathsep.join(map(str,[cache/'deps/api28.jar',abi,extra])),'-d',out,self.source)
            need({x.relative_to(out).as_posix() for x in out.rglob('*.class')}==set(self.data['classes']),'exact actual JVM proof class inventory')
            j=area/'proof-only.jar'
            with ZipFile(j,'x') as z:
                for p in sorted(out.rglob('*.class')):z.write(p,p.relative_to(out).as_posix())
            dex=area/'dex';dex.mkdir()
            runner('java','-Xmx320m','-cp',cache/'deps/r8.jar','com.android.tools.r8.D8','--debug','--min-api','26','--lib',cache/'deps/api28.jar','--lib',Path(shutil.which('java')).resolve().parents[1],'--classpath',abi,'--classpath',extra,'--output',dex,j)
            need({x.name for x in dex.iterdir()}=={'classes.dex'},'exact proof DEX inventory');target=area/'decoded';runner('java','-Xmx160m','-cp',smali_cp,'com.android.tools.smali.baksmali.Main','d','-a','26','-j','1',dex/'classes.dex','-o',target);outputs.append(target)
        verify_pair(self.root,self.here,outputs[0],outputs[1],public,final,self.data)
