from pathlib import Path
import sys,os,json,shutil,hashlib
from owner import checked_file
HERE=Path(__file__).resolve().parent
sys.path.insert(0,str(HERE/'tests'))
from verify_mini_complete import verify,PLAN,predecessor
class MiniCompleteOwner:
    def __init__(self,root,parent,accepted):
        self.root=Path(root);self.data=d=json.loads((HERE/'mini-complete-ownership.json').read_text());p=predecessor(HERE.parent);self.need=p.need;self.sha=p.sha
        self.need(d['accepted_candidate']==accepted and d['public_parent_sha256']==parent['sha256'] and d['schema']==1 and d['no_runtime_donor'] and d['counts']==[4,725,1632],'exact approved Mini completion contract')
        self.need(self.sha(HERE/'tests/verify_mini_complete.py')==d['proof_sha256'] and self.sha(HERE.parent/'v2.7.3-dev.115/mini-next-ownership.json')==d['prior_manifest_sha256'],'exact predecessor and current proof engine')
        self.defs={'Le/e/a/'+n+';' for n in PLAN};self.full=set(self.defs)
        for r in d['sources']:
            checked_file(self.root,{k:r[k] for k in ('path','sha256')});self.need(self.sha(self.root/r['prior_path'])==r['prior_sha256'],'old authoritative source pins')
    def final(self,actual):
        for n,r in self.data['owners'].items():self.need(self.sha(Path(actual)/'e/e/a'/(n+'.smali'))==r['actual_sha256'],'exact actual complete owner '+n)
    def verify(self,cache,work,abi,stub,state_support,actual,previous,run,cp):
        self.final(actual);work.mkdir();d=self.data;s=[stub,state_support,abi];sources=[checked_file(self.root,{k:r[k] for k in ('path','sha256')}) for r in d['sources']];program=work/'program';program.mkdir()
        run('java','-Xmx320m','-jar',cache/'deps/ecj.jar','-8','-nowarn','-g:lines,source','-encoding','UTF-8','-proc:none','-cp',os.pathsep.join(map(str,[*s,cache/'deps/api28.jar'])),'-d',program,*sources)
        self.need({p.relative_to(program).as_posix():self.sha(p) for p in program.rglob('*.class')}==d['classes'],'exact regenerated proof-only classes')
        dex=work/'dex';dex.mkdir();cmd=['java','-Xmx400m','-cp',cache/'deps/r8.jar','com.android.tools.r8.D8','--debug','--min-api','26','--lib',cache/'deps/api28.jar','--lib',Path(shutil.which('java')).resolve().parents[1]]
        for p in s:cmd.extend(['--classpath',p])
        run(*cmd,'--output',dex,*[program/p for p in sorted(d['classes'])]);self.need({p.name for p in dex.iterdir()}=={'classes.dex'} and self.sha(dex/'classes.dex')==d['dex_sha256'],'exact one isolated proof DEX')
        dec=work/'decoded';run('java','-Xmx240m','-cp',cp,'com.android.tools.smali.baksmali.Main','d','-a','26','-j','1',dex/'classes.dex','-o',dec)
        verify(HERE.parent,actual,dec,previous,d)
        return dec
    def compile_trace(self,cache,work,abi,stub,state_support,run,javac):
        work.mkdir();run(javac,'-source','8','-target','8','-g:lines,source','-encoding','UTF-8','-proc:none','-cp',os.pathsep.join(map(str,[stub,state_support,abi,cache/'deps/api28.jar'])),'-d',work,*[checked_file(self.root,{k:r[k] for k in ('path','sha256')}) for r in self.data['sources']]);self.need(sorted(p.relative_to(work).as_posix() for p in work.rglob('*.class'))==self.data['trace_classes'],'actual JDK21 current 21-class compile inventory')
        print('PASS actual current complete Mini/Direct Java successor 21 classes',flush=True)
