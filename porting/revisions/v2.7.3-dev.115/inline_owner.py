"""Source-only owner. All generated classes are isolated proof programs."""
import json,os,shutil,sys
from pathlib import Path
HERE=Path(__file__).resolve().parent
sys.path.insert(0,str(HERE/'tests'))
from verify_inline import verify,need,digest,normline,sha,NEW,PRIOR
class InlineOwner:
    def __init__(self,root,parent,accepted):
        self.root=Path(root);self.data=json.loads((HERE/'inline-ownership.json').read_text())
        need(self.data['public_parent']==parent and self.data['accepted_candidate']==accepted and self.data['no_runtime_donor'],'approved exact Inline provenance')
        for r in self.data['sources']+[self.data['prior_source'],self.data['historical_dialog_source']]:need(digest(self.root/r['path'])==r['sha256'],'exact pinned source')
        need(digest(HERE/'tests/verify_inline.py')==self.data['proof_sha256'],'reviewed proof engine')
        self.defs={'Le/e/a/'+n+';' for n in NEW}
        self.full=set(self.defs)
        self.sources={Path(r['path']).stem:self.root/r['path'] for r in self.data['sources']}
        # Historical javac source and isolated proof source contain the exact
        # same listener expression. The former is already extracted once by
        # normal Gradle; no duplicated UiDialogs source in current trace.
        old=(self.root/self.data['historical_dialog_source']['path']).read_text()
        new=self.sources['UiDialogs'].read_text()
        needle=next(l.strip() for l in new.splitlines() if 'listener=new AbsListView.OnScrollListener()' in l)
        need(old.count(needle)==1,'verbatim existing genuine scroll listener source')
        previous=(self.root/self.data['prior_source']['path']).read_text();current=self.sources['VideoTabInlineController248'].read_text()
        # Both prior complete nested declarations remain exact source spans.
        for start,end in [('private static final class Parked','    // Referenced type only'),('private static final class Request','\n}')]:
            fragment=previous[previous.index(start):previous.index(end,previous.index(start))].rstrip()
            need(current.count(fragment)==1,'retained original selected source '+start)
    def verify_final(self,actual):
        a=Path(actual)/'e/e/a'
        for n,r in self.data['owners'].items():need(digest(a/(n+'.smali'))==r['actual_sha256'],'exact actual selected nested '+n)
        for n,h in self.data['owner_sha256'].items():need(digest(a/(n+'.smali'))==h,'retained current enclosing owner '+n)
    def verify(self,abi,current,cache,work,actual,public,run,cp,javac=None):
        self.verify_final(actual);work.mkdir();cache=Path(cache)
        support=[current,abi];classpath=os.pathsep.join(map(str,[*support,cache/'deps/api28.jar']))
        roots={}
        for n,files,mode in [('inline','VideoTabInlineController248','--release'),('dialog','UiDialogs','--debug')]:
            w=work/n;w.mkdir();program=w/'program';program.mkdir()
            if n=='inline':
                run('java','-jar',cache/'deps/ecj.jar','-8','-nowarn','-g:lines,source','-encoding','UTF-8','-proc:none','-cp',classpath,'-d',program,self.sources[files])
                need({p.relative_to(program).as_posix():digest(p) for p in program.rglob('*.class')}==self.data['classes'],'exact Inline ECJ inventory')
            else:
                j=javac or shutil.which('javac');need(j,'real JDK javac required')
                run(j,'-source','8','-target','8','-g','-encoding','UTF-8','-proc:none','-cp',classpath,'-d',program,self.sources[files])
                need(sorted(p.relative_to(program).as_posix() for p in program.rglob('*.class'))==self.data['dialog_classes'],'exact isolated Dialog javac inventory')
            dex=w/'dex';dex.mkdir();cmd=['java','-Xmx420m','-cp',cache/'deps/r8.jar','com.android.tools.r8.D8',mode,'--min-api','26','--lib',cache/'deps/api28.jar','--lib',Path(shutil.which('java')).resolve().parents[1]]
            for p in support:cmd.extend(['--classpath',p])
            run(*cmd,'--output',dex,*sorted(program.rglob('*.class')))
            need({p.name for p in dex.iterdir()}=={'classes.dex'},'one generated proof DEX')
            if n=='inline':need(digest(dex/'classes.dex')==self.data['dex_sha256'],'exact real generated Inline DEX')
            dec=w/'decoded';run('java','-Xmx240m','-cp',cp,'com.android.tools.smali.baksmali.Main','d','-a','26','-j','1',dex/'classes.dex','-o',dec);roots[n]=dec/'e/e/a'
            if n=='inline':need({p.name:digest(p) for p in roots[n].glob('*.smali')}==self.data['generated'],'exact all generated Inline definitions')
            else:need(sorted(p.name for p in roots[n].glob('*.smali'))==self.data['dialog_generated_inventory'],'exact dialog proof-only type inventory')
        verify(HERE.parent,Path(actual)/'e/e/a',roots['inline'],roots['dialog'],Path(public)/'e/e/a',self.data)
        return roots
    def compile_trace(self,abi,cache,work,run,javac):
        work.mkdir();run(javac,'-source','8','-target','8','-g:lines,source','-encoding','UTF-8','-proc:none','-cp',os.pathsep.join(map(str,[abi,cache/'deps/api28.jar'])),'-d',work,self.sources['VideoTabInlineController248'])
        need({p.relative_to(work).as_posix() for p in work.rglob('*.class')}==set(self.data['classes']),'actual successor Inline trace class inventory')
