"""Phase 5 VideoDetails source proof only; never replace a parent runtime class.

Historical source was compared to the current public/approved definitions. Four
reviewed lines restore the current nested implementation (other enclosing
methods remain historical and explicitly partial). Strict input hashes,
complete compiler inventory and disassembled definitions reject drift.
"""
import hashlib,importlib.util,json,os,re,shutil
from pathlib import Path
from zipfile import ZipFile
PKG='e/e/a/'
SRC='porting/source-ownership/fragments/phase5-batch1-video/java/e/e/a/VideoDetails.java'
OLD='extensions/extension/src/main/java/e/e/a/VideoDetails.java'
ENGINE='porting/revisions/v2.7.3-dev.109/tests/proof_engine.py'
META=re.compile(r'(?m)^# annotations\n\.annotation runtime Lcom/android/tools/r8/annotations/LambdaMethod;\n    holder = "(Le/e/a/VideoDetails(?:\$SeriesPage|\$TreePage)?;)"\n    method = "(lambda\$[0-9]+)"\n    proto = "(\([^"\n]*\)[^"\n]+)"\n\.end annotation\n\n\n')
METHOD=re.compile(r'(?ms)^\.method [^\n]+\n.*?^\.end method$')
ADAPTERS={f'VideoDetails{fam}$$ExternalSyntheticLambda{i}' for fam,count in [('',27),('$SeriesPage',8),('$TreePage',5)] for i in range(count)}
COMPLETE={'VideoDetails'+n for n in ('$1','$2','$3','$SeriesPage$1','$TreePage$1','$LikeIcon','$FollowIcon','$TagFlow')}
PARTIAL={'VideoDetails','VideoDetails$SeriesPage','VideoDetails$TreePage'}
ALL=ADAPTERS|COMPLETE|PARTIAL
ANNOT='com/android/tools/r8/annotations/LambdaMethod.smali'
def need(ok,error):
    if not ok: raise ValueError(error)
def sha(data):return hashlib.sha256(data).hexdigest()
def digest(p):return sha(Path(p).read_bytes())
def methods(txt):
    rows=METHOD.findall(txt);result={m.splitlines()[0].split()[-1]:m for m in rows}
    need(len(rows)==len(result),'duplicate actual method');return result
def inventory(root,suffix):return {x.relative_to(root).as_posix() for x in root.rglob('*'+suffix)}
def strip_sam(body,generated,actual):
    a=META.search(body);need(a and len(META.findall(body))==1 and body.startswith('.class public final synthetic L'+PKG+generated+';\n') and body.count('.source "D8$$SyntheticClass"')==1,'SAM declaration/debug annotation '+generated)
    holder,meth,proto=a.groups(); expected=holder+'->'+meth+('' if holder=='Le/e/a/VideoDetails;' else '$e-e-a-'+holder.removeprefix('Le/e/a/').removesuffix(';'))+proto
    invokes=re.findall(r'(?m)^    invoke-(static|virtual)(?:/range)? \{[^}\n]*\}, ([^\n]+)$',body)
    kind='static' if holder=='Le/e/a/VideoDetails;' else 'virtual';need(invokes==[(kind,expected)], 'SAM annotation/target/dispatch mismatch')
    return META.sub('',body).replace('L'+PKG+generated+';','L'+PKG+actual+';'),expected,kind

def outer_alias(body,alias):
    return re.sub(r'Le/e/a/(VideoDetails[^;]*);',lambda m:'Le/e/a/'+alias.get(m[1],m[1])+';',body)
def normalized(body,engine):
    # Only jumbo encoding width, numeric labels and line/debug metadata.
    return engine.canonical(body.replace('const-string/jumbo ','const-string '))
def static_receiver(body,name,sig):
    h=body.splitlines()[0];need(' static ' not in h and h.endswith(' '+sig),'instance projection shape');return body.replace(h,h.replace(' '+sig,' static '+sig.replace('(','(L'+PKG+name+';',1)),1)

def tagflow(actual,generated):
    # Precisely prove the only differences: D8 coalesces zero literals into
    # moves from a positively established immutable zero register, including
    # the loop back edge. All remaining code/labels/ABI exactly identical.
    for sig,base,edits in (
        ('onLayout(ZIIII)V','p2',[('p3','p2'),('p5','p3'),('v0','p5'),('p5','p2'),('v0','p5')]),
        ('onMeasure(II)V','v1',[('v2','v1'),('v3','v2'),('v4','v3'),('v5','v4'),('v3','v1'),('v5','v3')])):
        a=methods(actual)[sig];g=methods(generated)[sig]
        marker='    const/4 '+base+', 0x0';need(g.count(marker)==1,'unique immutable zero origin '+sig)
        before,after=g.split(marker);need(':goto_' not in before and ':cond_' not in before,'zero origin must dominate loops')
        # The complete method is pinned and the only uses of the source register
        # after its dominating definition are read-only move operands or call args.
        for l in after.splitlines():
            if not re.search(r'\b'+base+r'\b',l):continue
            need(re.fullmatch(r'    move [vp]\d+, '+base,l) or (sig=='onMeasure(II)V' and re.fullmatch(r'    invoke-static \{'+base+r', (?:v0|'+base+r')\}, (?:Ljava/lang/Math;->max\(II\)I|Landroid/view/View\$MeasureSpec;->makeMeasureSpec\(II\)I)',l)), 'zero register not invariant '+sig+' '+l)
        observed=[];out=[];known={base}
        # Convert only the listed consecutive zero copies; split straight line
        # (source immutable across all branches). Every other instruction kept.
        for l in g.splitlines():
            m=re.fullmatch(r'    move ([vp]\d+), ([vp]\d+)',l)
            if m:
                dest,src=m.groups();need(src in known,'unproved zero copy '+sig);observed.append((dest,src));known.add(dest);out.append('    const/4 '+dest+', 0x0')
            else:
                if l.startswith('    :'):known={base}
                out.append(l)
        need(observed==edits and '\n'.join(out)==a,'TagFlow control/loop/read-write parity '+sig)
        generated=generated.replace(g,a,1)
    need(actual==generated,'TagFlow class ABI parity')

def complete_type(actual,generated,name,engine):
    if actual==generated:return 'raw'
    if name=='VideoDetails$TagFlow':tagflow(actual,generated);return 'zero-loop'
    expected={'VideoDetails$3':{'onViewAttachedToWindow(Landroid/view/View;)V'},'VideoDetails$FollowIcon':{'onDraw(Landroid/graphics/Canvas;)V'},'VideoDetails$LikeIcon':{'onDraw(Landroid/graphics/Canvas;)V','fixedPath()Landroid/graphics/Path;'}}
    need(name in expected,'unreviewed runtime source divergence '+name)
    aa=methods(actual);gg=methods(generated);need(set(aa)==set(gg),'method ABI drift '+name);changed={k for k in aa if aa[k]!=gg[k]};need(changed==expected[name],'unreviewed differing methods '+name)
    for sig in changed:
        a,g=aa[sig],gg[sig]
        if name=='VideoDetails$LikeIcon' and sig.startswith('fixedPath('):
            need(engine.compare(static_receiver(a,name,sig),static_receiver(g,name,sig))==(2,0),'cached Path effects parity')
        elif name=='VideoDetails$3':
            need(engine.compare(static_receiver(a,name,sig),static_receiver(g,name,sig))==(3,0),'retry accessibility effects parity');need(normalized(a,engine)==normalized(g,engine),'retry instructions beyond jumbo drift')
        else:need(normalized(a,engine)==normalized(g,engine),'glyph instructions drift '+name)
        generated=generated.replace(g,a,1)
    need(actual==generated,'nested ABI/fields/annotations drift '+name);return 'effects' if name.endswith(('LikeIcon','$3')) else 'nondebug'

def engine_from(root):
    sp=importlib.util.spec_from_file_location('video_details_prior_proof_engine',root/ENGINE);m=importlib.util.module_from_spec(sp);sp.loader.exec_module(m);return m

def verify_pair(root,generated,public,final,spec):
    engine=engine_from(root)
    need(inventory(generated,'.smali')==set(spec['generated']),'D8 full proof class inventory')
    need(all(digest(generated/k)==v for k,v in spec['generated'].items()),'D8 raw proof hash')
    for tree in (public,final):
        need({p.stem for p in (tree/PKG).glob('VideoDetails*.smali')}==ALL,'public/actual VideoDetails complete inventory')
        need(all(digest(tree/(PKG+n+'.smali'))==h for n,h in spec['actual'].items()),'public/actual raw definition hash')
    names={r['generated']:n for n,r in spec['adapters'].items()};need(len(names)==len(ADAPTERS),'SAM alias bijection')
    for name,row in spec['adapters'].items():
        g=(generated/(PKG+row['generated']+'.smali')).read_text();a=(final/(PKG+name+'.smali')).read_text();body,target,kind=strip_sam(g,row['generated'],name)
        need(body==a and target==row['target'] and kind==row['invoke'],'actual SAM capture/forward ABI mismatch '+name)
        holder,method=target.split('->');owner=(final/(holder[1:-1]+'.smali')).read_text(); need(method in methods(owner),'SAM live target absent '+target)
        hdr=methods(owner)[method].splitlines()[0];need((' static ' in hdr)==(kind=='static'),'SAM live target dispatch drift '+target)
    proven=0
    for n,mode in spec['complete'].items():
        a=(final/(PKG+n+'.smali')).read_text();g=(generated/(PKG+n+'.smali')).read_text();need(complete_type(a,g,n,engine)==mode,'nested type comparison route drift '+n);proven+=len(methods(a))
    partial=0
    for n,rows in spec['partial'].items():
        a=methods((final/(PKG+n+'.smali')).read_text());g=methods(outer_alias((generated/(PKG+n+'.smali')).read_text(),names));need(len(a)==rows['total'],'actual partial owner method count')
        ok={k:{'sha256':sha(v.encode()),'generated_sha256':sha(g[k].encode()),'mode':'raw' if g[k]==v else 'nondebug'} for k,v in a.items() if k in g and normalized(v,engine)==normalized(g[k],engine)}
        need(ok==rows['methods'],'selected partial method proof drift '+n);need(set(a)-set(ok)==set(rows['unproven']),'remaining method inventory drift '+n);partial+=len(ok)
    need(proven==25 and partial==37,'proof owned method count')
    print('PASS VideoDetails 40 real compiler adapters, 8 complete handwritten types (25 methods), 3 partial 37/96 methods; all actual raw preserved',flush=True)

class VideoDetailsOwner:
    def __init__(self,root,manifest,*,parent,accepted,competing=()):
        self.root=root;self.data=d=json.loads(Path(manifest).read_text());self.source=root/SRC
        need(d['schema']==1 and d['public_parent']==parent and d['approved_parent']==accepted and d['source']==SRC and d['historical_source']==OLD,'VideoDetails version/source contract')
        need(set(d['actual'])==ALL and set(d['adapters'])==ADAPTERS and set(d['complete'])==COMPLETE and set(d['partial'])==PARTIAL,'VideoDetails exact owner scope')
        self.defs={'L'+PKG+n+';' for n in ALL};need(not self.defs&set(competing),'VideoDetails competing source owner')
        need(digest(self.source)==d['source_sha256'] and digest(root/OLD)==d['historical_sha256'] and digest(root/ENGINE)==d['proof_engine_sha256'],'source/proof input SHA')
        old=(root/OLD).read_text().splitlines(keepends=True);current=self.source.read_text().splitlines(keepends=True)
        need(len(old)==len(current) and [i+1 for i,(x,y) in enumerate(zip(old,current)) if x!=y]==[44,48,67,85],'source-only precise four edited lines')
        need(d['edits']==[{ 'line':i,'before':sha(old[i-1].encode()),'after':sha(current[i-1].encode())} for i in [44,48,67,85]],'source edit anchors')
    def verify(self,abi,cache,work,public,final,runner,smali_cp):
        work.mkdir();out=work/'program';out.mkdir()
        runner('java','-Xmx320m','-jar',cache/'deps/ecj.jar','-8','-nowarn','-g:lines,source','-encoding','UTF-8','-proc:none','-cp',os.pathsep.join(map(str,[cache/'deps/api28.jar',abi])),'-d',out,self.source)
        need(inventory(out,'.class')==set(self.data['classes']),'actual ECJ class inventory')
        j=work/'proof-only.jar'
        with ZipFile(j,'x') as z:
            for p in sorted(out.rglob('*.class')):z.write(p,p.relative_to(out).as_posix())
        dex=work/'dex';dex.mkdir()
        runner('java','-Xmx512m','-cp',cache/'deps/r8.jar','com.android.tools.r8.D8','--debug','--min-api','26','--lib',cache/'deps/api28.jar','--lib',Path(shutil.which('java')).resolve().parents[1],'--classpath',abi,'--output',dex,j)
        need({x.name for x in dex.iterdir()}=={'classes.dex'},'D8 exact proof DEX inventory')
        target=work/'decoded';runner('java','-Xmx256m','-cp',smali_cp,'com.android.tools.smali.baksmali.Main','d','-a','26','-j','1',dex/'classes.dex','-o',target)
        verify_pair(self.root,target,public,final,self.data)
        # No donor return, file write to runtime, class registration, or outer replacement.
