"""Current partial outer Inline source proof; generated classes are never donors."""
import json,os,shutil,sys,subprocess
from pathlib import Path
HERE=Path(__file__).resolve().parent
sys.path.insert(0,str(HERE/'tests'))
from verify_inline_next import verify,need,digest,D
class InlineNextOwner:
    def __init__(self,root,parent,accepted):
        self.root=Path(root);self.data=json.loads((HERE/'inline-next-ownership.json').read_text())
        need(self.data['public_parent']==parent and self.data['accepted_candidate']==accepted and self.data['no_runtime_donor'],'exact approved current controller provenance')
        for r in (self.data['source'],self.data['prior_source']):need(digest(self.root/r['path'])==r['sha256'],'exact source pin')
        need(digest(HERE/'tests/verify_inline_next.py')==self.data['proof_sha256'],'reviewed current controller verifier')
        self.source=self.root/self.data['source']['path']
        self.full={'Le/e/a/'+D+'$4;','Le/e/a/'+D+'$4$1;'};self.defs=self.full|{'Le/e/a/'+D+';'}
        self.stock=self.data['stock_abi'];self.stub=self.root/self.stock['stub']['path']
        need(digest(self.stub)==self.stock['stub']['sha256'],'pinned actual-stock compile-only ABI projection')
        need(self.stock['target']=='Le/e/a/v0;->e(Landroid/content/Context;)Z' and self.stock['declaration']=='.method public static e(Landroid/content/Context;)Z','one stock-native exact descriptor')
        need(self.stock['class_sha256']=='15d7f3990e90d853a9db761f969dbc51029d79b0a626bc28abc13b73c76c9d07' and self.stock['method_sha256']=='32c009c8299f7a6cf5e8c28db21e100798fb0dd7b4179cae08ecec102839c99d','independently validated stock ABI receipt')
    def stock_stub(self,cache,work,run):
        work.mkdir()
        run('java','-jar',cache/'deps/ecj.jar','-8','-nowarn','-g:none','-proc:none','-cp',cache/'deps/api28.jar','-d',work,self.stub)
        need({p.relative_to(work).as_posix():digest(p) for p in work.rglob('*.class')}=={'e/e/a/v0.class':self.stock['stub']['class_sha256']},'isolated one compile-only stock ABI, never a program donor')
        return work
    def verify_final(self,actual):
        p=Path(actual)/'e/e/a'
        need(digest(p/(D+'.smali'))==self.data['actual_sha256'],'exact dev113 current approved controller, no runtime change')
        for n,r in {**self.data['nested'],**self.data['workers']}.items():need(digest(p/(n+'.smali'))==r['actual_sha256'],'all current/prior nested raw owners')
        need(self.stock['target'] in (p/(D+'$4$1.smali')).read_text(),'exact present actual stock-native invocation')
    def verify(self,cache,work,support,actual,public,dialog,run,cp):
        self.verify_final(actual);work.mkdir();cache=Path(cache);support=[self.stock_stub(cache,work/'stock-abi',run),*support]
        need(digest(Path(public)/'e/e/a'/(D+'.smali'))==self.data['public_sha256'],'exact original public controller pin')
        need(digest(Path(dialog)/'UiDialogs$1.smali')==self.data['old_dialog_sha256'],'reuse exact previous actual Dialog generation')
        program=work/'program';program.mkdir()
        run('java','-jar',cache/'deps/ecj.jar','-8','-nowarn','-g:lines,source','-encoding','UTF-8','-proc:none','-cp',os.pathsep.join(map(str,[*support,cache/'deps/api28.jar'])),'-d',program,self.source)
        need({p.relative_to(program).as_posix():digest(p) for p in program.rglob('*.class')}==self.data['classes'],'exact isolated JVM class inventory')
        roots={}
        for mode,g in self.data['generation'].items():
            out=work/mode;out.mkdir();dex=out/'dex';dex.mkdir()
            cmd=['java','-Xmx420m','-cp',cache/'deps/r8.jar','com.android.tools.r8.D8','--'+mode,'--min-api','26','--lib',cache/'deps/api28.jar','--lib',Path(shutil.which('java')).resolve().parents[1]]
            for p in support:cmd.extend(['--classpath',p])
            run(*cmd,'--output',dex,*sorted(program.rglob('*.class')))
            need({p.name for p in dex.iterdir()}=={'classes.dex'} and digest(dex/'classes.dex')==g['dex_sha256'],'exact generated isolated DEX '+mode)
            dec=out/'decoded';run('java','-Xmx240m','-cp',cp,'com.android.tools.smali.baksmali.Main','d','-a','26','-j','1',dex/'classes.dex','-o',dec);roots[mode]=dec/'e/e/a'
            need({p.name:digest(p) for p in roots[mode].glob('*.smali')}==g['generated'],'all actual generated type pins '+mode)
        verify(HERE.parent,Path(actual)/'e/e/a',roots['release'],roots['debug'],Path(dialog),Path(public)/'e/e/a',self.data)
        return roots
    def compile_trace(self,cache,work,support,run,javac):
        work.mkdir();support=[self.stock_stub(cache,work/'stock-abi',run),*support]
        out=work/'program';out.mkdir()
        run(javac,'-source','8','-target','8','-g:lines,source','-encoding','UTF-8','-proc:none','-cp',os.pathsep.join(map(str,[*support,cache/'deps/api28.jar'])),'-d',out,self.source)
        need({p.relative_to(out).as_posix() for p in out.rglob('*.class')}==set(self.data['classes']),'actual current single-source trace inventory')
