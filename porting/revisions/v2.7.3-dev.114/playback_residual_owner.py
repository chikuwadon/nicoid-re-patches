"""Current approved source proof continuation, no generated DEX donor."""
from pathlib import Path
import sys,os,json,shutil
from owner import checked_file
HERE=Path(__file__).resolve().parent
sys.path.insert(0,str(HERE/'tests'))
from verify_residual import need,sha,verify_pair
class PlaybackResidualOwner:
    def __init__(self,root,parent,accepted):
        self.root=Path(root);self.data=d=json.loads((HERE/'playback-residual.json').read_text())
        need(d['schema']==1 and d['public_parent_sha256']==parent['sha256'] and d['accepted_candidate']==accepted and d['no_runtime_donor'],'exact approved playback residual source-only contract')
        need(sha(HERE/'tests/verify_residual.py')==d['proof_sha256'],'exact residual semantic interpreter')
        self.defs={'Le/e/a/'+n+';' for g in d['groups'] for n in g['owners']}
        self.full={'Le/e/a/'+n+';' for g in d['groups'] for n,r in g['owners'].items() if r['complete']}
        need(len(self.defs)==10 and len(self.full)==2 and d['counts']==[27,135,199],'exact new owner/method inventory')
        for g in d['groups']:
            for r in g['sources']:
                checked_file(self.root,{k:r[k] for k in ('path','sha256')})
                need(sha(self.root/r['prior_path'])==r['prior_sha256'],'exact predecessor source bytes')
    def verify_final(self,actual):
        for g in self.data['groups']:
            for n,r in g['owners'].items():
                need(sha(Path(actual)/'e/e/a'/(n+'.smali'))==r['actual_sha256'],'retained approved actual owner '+n)
    def compile(self,cache,work,support,run,cp):
        work.mkdir();roots={}
        for g in self.data['groups']:
            name=g['id'];area=work/name;area.mkdir();out=area/'program';out.mkdir();s=support[name]
            sources=[checked_file(self.root,{k:r[k] for k in ('path','sha256')}) for r in g['sources']]
            run('java','-Xmx320m','-jar',cache/'deps/ecj.jar','-8','-nowarn','-g:lines,source','-encoding','UTF-8','-proc:none','-cp',os.pathsep.join(map(str,[*s,cache/'deps/api28.jar'])),'-d',out,*sources)
            need({p.relative_to(out).as_posix():sha(p) for p in out.rglob('*.class')}==g['classes'],'exact proof-only class inventory '+name)
            for mode,suf,dp,sp in ([('--debug','',g['dex_sha256'],g['generated']),('--release','-release',g['release_dex_sha256'],g['release_generated'])] if name=='state' else [('--debug' if name=='mini' else '--release','',g['dex_sha256'],g['generated'])]):
                dex=area/('dex'+suf);dex.mkdir()
                cmd=['java','-Xmx400m','-cp',cache/'deps/r8.jar','com.android.tools.r8.D8',mode,'--min-api','26','--lib',cache/'deps/api28.jar','--lib',Path(shutil.which('java')).resolve().parents[1]]
                for p in s:cmd.extend(['--classpath',p])
                run(*cmd,'--output',dex,*[out/p for p in sorted(g['classes'])])
                need({p.name for p in dex.iterdir()}=={'classes.dex'} and sha(dex/'classes.dex')==dp,'exact actual D8 one proof output '+name+suf)
                dec=area/('decoded'+suf);run('java','-Xmx240m','-cp',cp,'com.android.tools.smali.baksmali.Main','d','-a','26','-j','1',dex/'classes.dex','-o',dec)
                base=dec if suf=='-release' else dec/'e'
                need({p.relative_to(base).as_posix():sha(p) for p in base.rglob('*.smali')}==sp,'exact proof type inventory '+name+suf)
                roots[name+suf]=dec
        return roots
    def verify(self,cache,work,support,actual,run,cp):
        self.verify_final(actual)
        roots=self.compile(cache,work,support,run,cp)
        verify_pair(HERE.parent,actual,roots,self.data)
        return roots
    def compile_trace(self,cache,work,support,run,javac):
        work.mkdir()
        for g in self.data['groups']:
            name=g['id'];out=work/name;out.mkdir()
            src=[checked_file(self.root,{k:r[k] for k in ('path','sha256')}) for r in g['sources'] if r['trace']]
            run(javac,'-source','8','-target','8','-g:lines,source','-encoding','UTF-8','-proc:none','-cp',os.pathsep.join(map(str,[*support[name],cache/'deps/api28.jar'])),'-d',out,*src)
            need({p.relative_to(out).as_posix() for p in out.rglob('*.class')}==set(g['trace_classes']),'actual javac trace inventory '+name)
        print('PASS actual current mini/state/UI successor source trace 21+4+7 JVM classes, no runtime donor',flush=True)
