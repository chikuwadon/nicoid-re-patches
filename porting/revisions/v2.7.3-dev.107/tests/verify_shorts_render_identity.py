"""Fail-closed identity proof of current Shorts render and seed callback."""
import hashlib,json,re,os,shutil
from pathlib import Path
from owner import checked_file,digest,need,read_json
T='Le/e/a/ShortsBrowser;';PKG='e/e/a/'
RENDER='render(Landroid/app/Activity;Le/e/a/ModernShorts$State;Le/e/a/ModernShorts$Home;)V'
TARGET='lambda$render$5(Le/e/a/ModernShorts$Home;)Ljava/lang/Long;'
GENERATED='lambda$0(Le/e/a/ModernShorts$Home;)Ljava/lang/Long;'
ADAPTER='ShortsBrowser$$ExternalSyntheticLambda7'
FILE='ShortsBrowser.java'
SOURCE='porting/source-ownership/fragments/batch10-render/java/e/e/a/ShortsBrowser.java'
M=re.compile(r'(?ms)^\.method [^\n]+\n.*?^\.end method$')
def h(s):return hashlib.sha256(s.encode()).hexdigest()
def methods(text):return {v.splitlines()[0].rsplit(' ',1)[-1]:v for v in M.findall(text)}
def nd(s):
    return [l.strip() for l in s.splitlines() if l.strip() and not l.strip().startswith(('.line ','.param ','.local ','.end local','.restart local','#'))]
def identity(generated,accepted,adapter_g,adapter_a):
    gm=methods(generated);am=methods(accepted)
    body=gm[RENDER].replace('Le/e/a/ShortsBrowser$0;','Le/e/a/'+ADAPTER+';')
    # The two genuine D8 allocators differ only in the final index's dead
    # register assignment. Verify the entire suffix, then canonicalize it.
    old_suffix=['iget v0, p2, Le/e/a/ModernShorts$Home;->order:I',
                'invoke-static {p0}, Le/e/a/ShortsBrowser;->sortNames(Landroid/content/Context;)[Ljava/lang/String;',
                'move-result-object p0','aget-object p0, p0, v0',
                'invoke-static {p1, p0, v0}, Le/e/a/ShortsChrome274;->sortLabel(Landroid/widget/TextView;Ljava/lang/CharSequence;I)V',
                'return-void','.end method']
    new_suffix=['iget p2, p2, Le/e/a/ModernShorts$Home;->order:I',old_suffix[1],old_suffix[2],
                'aget-object p0, p0, p2',
                'invoke-static {p1, p0, p2}, Le/e/a/ShortsChrome274;->sortLabel(Landroid/widget/TextView;Ljava/lang/CharSequence;I)V',
                'return-void','.end method']
    a,b=nd(am[RENDER]),nd(body)
    need(a[-7:]==old_suffix and b[-7:]==new_suffix and a[:-7]==b[:-7],
         'render instruction/ABI or final register liveness drift')
    need(nd(gm[GENERATED].replace(GENERATED,TARGET))==nd(am[TARGET]),'random seed callback target drift')
    expected_meta='''# annotations
.annotation runtime Lcom/android/tools/r8/annotations/LambdaMethod;
    holder = "Le/e/a/ShortsBrowser;"
    method = "lambda$0"
    proto = "(Le/e/a/ModernShorts$Home;)Ljava/lang/Long;"
.end annotation


'''
    need(adapter_g.count(expected_meta)==1,'unexpected render lambda annotation')
    bound=adapter_g.replace(expected_meta,'').replace('Le/e/a/ShortsBrowser$0;','Le/e/a/'+ADAPTER+';').replace(GENERATED,TARGET)
    need(nd(bound)==nd(adapter_a),'render lambda class/ABI/target drift')
    print('PASS render/seed target and existing Function adapter, all executable ops exact after only the proven dead register assignment and typed generated aliases',flush=True)

class ShortsRenderIdentity:
    def __init__(self,root,manifest,*,parent,accepted):
        d=self.data=read_json(manifest);self.root=root
        need(set(d)=={'schema','version','public_parent','accepted_candidate','source','methods','adapter_sha256','generated'} and
             d['schema']==1 and d['public_parent']==parent and d['accepted_candidate']==accepted,'render proof baseline drift')
        self.source=checked_file(root,d['source']);need(d['source']['path']==SOURCE,'render exact source scope')
        need(set(d['methods'])=={RENDER,TARGET} and all(re.fullmatch('[0-9a-f]{64}',x) for x in d['methods'].values()),
             'render method scope')
        need(set(d['generated'])=={PKG+'ShortsBrowser.smali',PKG+'ShortsBrowser$Cards.smali',PKG+'ShortsBrowser$0.smali',
             'com/android/tools/r8/annotations/LambdaMethod.smali'},'render proof output scope')
    def verify(self,abi,cache,work,parent,final,runner,smali_cp):
        work.mkdir();out=work/'program';out.mkdir()
        runner('java','-jar',cache/'deps/ecj.jar','-8','-nowarn','-g:lines,source','-encoding','UTF-8','-proc:none',
               '-cp',os.pathsep.join(map(str,(abi,cache/'deps/api28.jar'))),'-d',out,self.source)
        files={p.relative_to(out).as_posix() for p in out.rglob('*.class')}
        need(files=={PKG+'ShortsBrowser.class',PKG+'ShortsBrowser$Cards.class'},'render compiler proof scope')
        dex=work/'dex';dex.mkdir()
        runner('java','-Xmx400m','-cp',cache/'deps/r8.jar','com.android.tools.r8.D8','--debug','--min-api','26',
               '--lib',cache/'deps/api28.jar','--lib',Path(shutil.which('java')).resolve().parents[1],
               '--classpath',abi,'--output',dex,out/(PKG+'ShortsBrowser.class'),out/(PKG+'ShortsBrowser$Cards.class'))
        need({p.name for p in dex.iterdir()}=={'classes.dex'},'render proof D8 scope')
        decoded=work/'decoded'
        runner('java','-Xmx240m','-cp',smali_cp,'com.android.tools.smali.baksmali.Main','d','-a','26','-j','1',dex/'classes.dex','-o',decoded)
        d=self.data
        need({p.relative_to(decoded).as_posix() for p in decoded.rglob('*.smali')}==set(d['generated']) and
             all(digest(decoded/p)==v for p,v in d['generated'].items()),'render generated proof hash drift')
        rel=PKG+'ShortsBrowser.smali';ad=PKG+ADAPTER+'.smali'
        for tree in (parent,final):
            actual=methods((tree/rel).read_text())
            need(all(h(actual[sig])==v for sig,v in d['methods'].items()) and digest(tree/ad)==d['adapter_sha256'],
                 'render/seed/adapter actual definition drift')
        identity((decoded/rel).read_text(),(final/rel).read_text(),
                 (decoded/(PKG+'ShortsBrowser$0.smali')).read_text(),(final/ad).read_text())
