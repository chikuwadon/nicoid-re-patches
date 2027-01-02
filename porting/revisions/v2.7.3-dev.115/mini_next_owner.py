"""Pinned source-only successor proof, preserving actual approved runtime."""
from pathlib import Path
import sys,json,os,shutil
from owner import checked_file
HERE=Path(__file__).resolve().parent
sys.path.insert(0,str(HERE/'tests'))
from verify_mini_next import verify,sha,need
class MiniNextOwner:
    def __init__(self,root,parent,accepted):
        self.root=Path(root);self.data=d=json.loads((HERE/'mini-next-ownership.json').read_text())
        need(d['schema']==1 and d['accepted_candidate']==accepted and d['public_parent_sha256']==parent['sha256'] and d['no_runtime_donor'],'exact approved current source contract')
        need(sha(HERE/'tests/verify_mini_next.py')==d['proof_sha256'] and sha(HERE/'tests/typed_effects.py')==d['engine_sha256'],'exact proof engine pins')
        self.defs={'Le/e/a/'+t+';' for g in d['groups'] for t in g['owners']}
        self.full={'Le/e/a/'+t+';' for g in d['groups'] for t,r in g['owners'].items() if r['complete']}
        need(len(self.defs)==5 and len(self.full)==2 and d['counts']==[15,1027,3502],'scope 15 methods, 2 newly complete type proofs')
        for g in d['groups']:
            for r in g['sources']:
                checked_file(self.root,{k:r[k] for k in ('path','sha256')})
                need(sha(self.root/r['prior_path'])==r['prior_sha256'],'exact prior source')
        for r in d['stubs']:checked_file(self.root,r)
    def final(self,actual):
        for g in self.data['groups']:
            for n,r in g['owners'].items():need(sha(Path(actual)/'e/e/a'/(n+'.smali'))==r['actual_sha256'],'exact final approved affected type '+n)
    def stub(self,cache,work,run,actual=None,native=None):
        work.mkdir();d=self.data
        if native is not None:
            for n,h in d['native_actual_pins'].items():need(sha(Path(native)/n)==h,'actual native declaration projection')
            service=(Path(native)/'com/sauzask/nicoid/NicoidPopupViewService.smali').read_text();video=(Path(native)/'com/devbrackets/android/exomedia/ui/widget/VideoView.smali').read_text()
            for decl in ('.super Landroid/app/Service;','.field public static p0:Z = false','.field public a:Landroid/view/View;','.field public b:Landroid/view/WindowManager;','.field public e:Lcom/devbrackets/android/exomedia/ui/widget/VideoView;','.method public final b(Z)V'):
                need(decl in service,'exact native service ABI')
            need('.super Landroid/widget/RelativeLayout;' in video and '.field public releaseOnDetachFromWindow:Z' in video,'actual native video ABI')
            # Existing actual member ref; full stock target was independently
            # verified from prior stock ledger, not injected as a runtime donor.
            need('Lcom/devbrackets/android/exomedia/ui/widget/VideoView;->setReleaseOnDetachFromWindow(Z)V' in (Path(actual)/'e/e/a/DirectBackground235.smali').read_text(),'unchanged actual method reference')
        run('java','-Xmx200m','-jar',cache/'deps/ecj.jar','-8','-nowarn','-g:none','-encoding','UTF-8','-proc:none','-cp',cache/'deps/api28.jar','-d',work,*[checked_file(self.root,r) for r in d['stubs']])
        need({p.relative_to(work).as_posix():sha(p) for p in work.rglob('*.class')}==d['stub_classes'],'exact solely compile-only native support classes')
        return work
    def verify(self,cache,work,abi,current,state_support,ui_stub,actual,native,run,cp):
        self.final(actual);work.mkdir();stub=self.stub(cache,work/'stub',run,actual,native);roots={}
        support={'mini':[stub,state_support,abi],'presentation':[ui_stub,current,abi]}
        for g in self.data['groups']:
            name=g['id'];area=work/name;area.mkdir();program=area/'program';program.mkdir();s=support[name]
            sources=[checked_file(self.root,{k:r[k] for k in ('path','sha256')}) for r in g['sources']]
            run('java','-Xmx320m','-jar',cache/'deps/ecj.jar','-8','-nowarn','-g:lines,source','-encoding','UTF-8','-proc:none','-cp',os.pathsep.join(map(str,[*s,cache/'deps/api28.jar'])),'-d',program,*sources)
            need({p.relative_to(program).as_posix():sha(p) for p in program.rglob('*.class')}==g['classes'],'exact proof-only JVM inventory')
            dex=area/'dex';dex.mkdir();cmd=['java','-Xmx400m','-cp',cache/'deps/r8.jar','com.android.tools.r8.D8','--debug' if name=='mini' else '--release','--min-api','26','--lib',cache/'deps/api28.jar','--lib',Path(shutil.which('java')).resolve().parents[1]]
            for p in s:cmd.extend(['--classpath',p])
            run(*cmd,'--output',dex,*[program/p for p in sorted(g['classes'])])
            need({p.name for p in dex.iterdir()}=={'classes.dex'} and sha(dex/'classes.dex')==g['dex_sha256'],'exact one generated same-proof DEX')
            dec=area/'decoded';run('java','-Xmx240m','-cp',cp,'com.android.tools.smali.baksmali.Main','d','-a','26','-j','1',dex/'classes.dex','-o',dec)
            need({p.relative_to(dec).as_posix():sha(p) for p in dec.rglob('*.smali')}==g['generated'],'exact full proof generated type inventory')
            roots[name]=dec
        verify(HERE.parent,actual,roots['mini'],roots['presentation'],self.data)
        return roots
    def compile_trace(self,cache,work,abi,state_support,ui_support,run,javac):
        work.mkdir();stub=self.stub(cache,work/'stub',run)
        support={'mini':[stub,state_support,abi],'presentation':[*ui_support,abi]}
        for g in self.data['groups']:
            out=work/g['id'];out.mkdir()
            run(javac,'-source','8','-target','8','-g:lines,source','-encoding','UTF-8','-proc:none','-cp',os.pathsep.join(map(str,[*support[g['id']],cache/'deps/api28.jar'])),'-d',out,*[checked_file(self.root,{k:r[k] for k in ('path','sha256')}) for r in g['sources']])
            need({p.relative_to(out).as_posix() for p in out.rglob('*.class')}==set(g['trace_classes']),'exact current javac trace inventory')
        print('PASS actual Mini/Direct and presentation current 21+3 classes no runtime donor',flush=True)
