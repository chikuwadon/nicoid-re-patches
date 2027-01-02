from pathlib import Path
import sys,json,os,shutil
from owner import checked_file
HERE=Path(__file__).resolve().parent;sys.path.insert(0,str(HERE/'tests'))
from verify_state_next import verify,PLAN,load_context
from native_interface_abi import build as interface_abi
class StateNextOwner:
    def __init__(self,root,parent,accepted):
        self.root=Path(root);self.data=d=json.loads((HERE/'state-next-ownership.json').read_text());p,_=load_context(HERE.parent);self.need=p.need;self.sha=p.sha
        self.need(d['accepted_candidate']==accepted and d['public_parent_sha256']==parent['sha256'] and d['schema']==1 and d['no_runtime_donor'] and d['counts']==[12,194,892],'exact current state successor contract')
        for n,h in [('verify_state_next.py','proof_sha256'),('typed_effects_current.py','engine_sha256')]:self.need(self.sha(HERE/'tests'/n)==d[h],'exact proof engine')
        self.need(self.sha(HERE/'native-interface-abi.json')==d['interfaces_manifest_sha256'] and self.sha(HERE/'native_interface_abi.py')==d['interfaces_builder_sha256'],'exact audited trace-only native interface projection')
        for r in d['sources']:
            checked_file(self.root,{k:r[k] for k in ('path','sha256')});self.need(self.sha(self.root/r['prior_path'])==r['prior_sha256'],'exact predecessor source')
        checked_file(self.root,{k:d['stub'][k] for k in ('path','sha256')})
        self.defs={'Le/e/a/'+n+';' for n in PLAN};self.full={'Le/e/a/TabKeepD7;'}
    def final(self,actual):
        for n,r in self.data['owners'].items():self.need(self.sha(Path(actual)/'e/e/a'/(n+'.smali'))==r['actual_sha256'],'exact retained current owner '+n)
    def stub(self,cache,work,run,cp=None,sdk=None):
        work.mkdir();d=self.data
        if sdk is not None:
            self.need(self.sha(Path(sdk))==d['sdk_target']['sdk_sha256'],'exact pinned nested SDK3')
            dec=work/'nested';run('java','-Xmx240m','-cp',cp,'com.android.tools.smali.baksmali.Main','d','-a','28','-j','1','--classes','Le/e/a/PlaybackHandoffOptions;',sdk,'-o',dec)
            t=dec/'e/e/a/PlaybackHandoffOptions.smali';self.need(self.sha(t)==d['sdk_target']['class_sha256'] and d['sdk_target']['method'] in t.read_text().splitlines(),'actual nested target definition and member')
        out=work/'support';out.mkdir();r=d['stub'];run('java','-Xmx200m','-jar',cache/'deps/ecj.jar','-8','-nowarn','-g:none','-encoding','UTF-8','-proc:none','-d',out,checked_file(self.root,{k:r[k] for k in ('path','sha256')}))
        self.need({p.relative_to(out).as_posix():self.sha(p) for p in out.rglob('*.class')}=={'e/e/a/PlaybackHandoffOptions.class':r['class_sha256']},'only existing compile-only support class')
        return out
    def verify(self,cache,work,abi,current,state_support,actual,previous,sdk,run,cp):
        self.final(actual);work.mkdir();d=self.data;support=[self.stub(cache,work/'stub',run,cp,sdk),state_support,current,abi];program=work/'program';program.mkdir();sources=[checked_file(self.root,{k:r[k] for k in ('path','sha256')}) for r in d['sources']]
        run('java','-Xmx320m','-jar',cache/'deps/ecj.jar','-8','-nowarn','-g:lines,source','-encoding','UTF-8','-proc:none','-cp',os.pathsep.join(map(str,[*support,cache/'deps/api28.jar'])),'-d',program,*sources)
        self.need({p.relative_to(program).as_posix():self.sha(p) for p in program.rglob('*.class')}==d['classes'],'exact current proof-only class inventory')
        dex=work/'dex';dex.mkdir();cmd=['java','-Xmx400m','-cp',cache/'deps/r8.jar','com.android.tools.r8.D8','--debug','--min-api','26','--lib',cache/'deps/api28.jar','--lib',Path(shutil.which('java')).resolve().parents[1]]
        for s in support:cmd.extend(['--classpath',s])
        run(*cmd,'--output',dex,*[program/p for p in sorted(d['classes'])]);self.need({x.name for x in dex.iterdir()}=={'classes.dex'} and self.sha(dex/'classes.dex')==d['dex_sha256'],'exact D8 isolated source proof')
        dec=work/'decoded';run('java','-Xmx240m','-cp',cp,'com.android.tools.smali.baksmali.Main','d','-a','26','-j','1',dex/'classes.dex','-o',dec);verify(HERE.parent,actual,dec,previous,d);return dec
    def compile_trace(self,cache,work,support,run,javac):
        work.mkdir();native=work/'native-interface-abi.jar';interface_abi(HERE/'native-interface-abi.json',native);stub=self.stub(cache,work/'stub',run);out=work/'program';out.mkdir()
        cp=os.pathsep.join(map(str,[native,stub,*support,cache/'deps/api28.jar']));run(javac,'-source','8','-target','8','-g:lines,source','-encoding','UTF-8','-proc:none','-cp',cp,'-d',out,*[checked_file(self.root,{k:r[k] for k in ('path','sha256')}) for r in self.data['sources']]);self.need(sorted(p.relative_to(out).as_posix() for p in out.rglob('*.class'))==self.data['trace_classes'],'exact current state javac inventory')
        print('PASS actual current transfer/popup/tab successor 9 proof-only JVM classes, native interfaces resolve exact real target',flush=True)
