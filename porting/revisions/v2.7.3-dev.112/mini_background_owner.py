"""Current two playback owner families. Source/ABI proof only, never a DEX donor."""
import hashlib,json,os,shutil,sys
from pathlib import Path
from owner import checked_file,digest,read_json
HERE=Path(__file__).resolve().parent
sys.path.insert(0,str(HERE/'tests'))
from verify_mini_background import verify,need
class MiniBackgroundOwner:
    def __init__(self,root,parent,accepted):
        self.root=Path(root);d=self.data=read_json(HERE/'mini-background-ownership.json')
        need(d['schema']==1 and d['public_parent']==parent and d['approved_candidate']==accepted and d['no_runtime_donor'] is True,'exact approved Mini/Direct successor')
        need(digest(HERE/'tests/verify_mini_background.py')==d['proof_sha256'],'strict selected owner proof pin')
        self.defs={'Le/e/a/'+t+';' for t in set(d['adapter_rows'])|set(d['named'])}
        self.full={'Le/e/a/'+t+';' for t in d['adapter_rows']}|{'Le/e/a/'+t+';' for t,r in d['named'].items() if r['full']}
        need(len(self.defs)==51 and len(self.full)==45 and len(d['all_current_raw'])==52,'exact 45 complete /6 partial /1 unproven owner scope')
        for r in d['source']:checked_file(root,{k:r[k] for k in ('path','sha256')});need(digest(root/r['historical_path'])==r['historical_sha256'],'pinned predecessor Java source')
        for r in d['compile_only'].values():checked_file(root,{k:r[k] for k in ('path','sha256')})
    def verify_final(self,actual):
        root=Path(actual)/'e/e/a'
        need(all(digest(root/(t+'.smali'))==h for t,h in self.data['all_current_raw'].items()),'all 52 current Mini/Direct actual raw pins')
    def support(self,abi,cache,work,run,actual=None,native=None):
        work.mkdir();supports=[]
        for name in ('video','state'):
            r=self.data['compile_only'][name];out=work/name;out.mkdir()
            src=checked_file(self.root,{k:r[k] for k in ('path','sha256')})
            run('java','-Xmx250m','-jar',cache/'deps/ecj.jar','-8','-nowarn','-g:none','-encoding','UTF-8','-proc:none','-cp',os.pathsep.join(map(str,[cache/'deps/api28.jar',abi])),'-d',out,src)
            need({p.relative_to(out).as_posix():digest(p) for p in out.rglob('*.class')}==r['classes'],'exact compile-only source signatures '+name)
            supports.append(out)
            if actual is not None and name=='state':
                f=Path(actual)/'e/e/a/MiniState225.smali'
                need(digest(f)==r['actual_sha256'] and '.field static final MINI:I = 0x0' in f.read_text() and '.field static final RESTORING:I = 0x3' in f.read_text(),'actual MiniState constant pins')
            if native is not None and name=='video':
                f=Path(native)/'com/devbrackets/android/exomedia/ui/widget/VideoView.smali'
                need(digest(f)==r['actual_native_sha256'] and '.super Landroid/widget/RelativeLayout;' in f.read_text(),'actual native VideoView superclass pin')
        return supports
    def verify(self,abi,cache,work,actual,native,run,cp):
        self.verify_final(actual);work.mkdir()
        supports=self.support(abi,cache,work/'support',run,actual,native)
        # Compile the genuine historical MiniState class to obtain exact ConstantValue
        # metadata. Independently compare its member ABI to the actual owner; never ship it.
        out=work/'state-dex';out.mkdir()
        run('java','-Xmx300m','-cp',cache/'deps/r8.jar','com.android.tools.r8.D8','--release','--min-api','26','--lib',cache/'deps/api28.jar','--lib',Path(shutil.which('java')).resolve().parents[1],'--classpath',abi,'--output',out,supports[1]/'e/e/a/MiniState225.class')
        row=self.data['compile_only']['state']
        need(digest(out/'classes.dex')==row['generated_dex_sha256'],'exact proof-only MiniState signature DEX')
        dec=work/'state-decoded';run('java','-Xmx200m','-cp',cp,'com.android.tools.smali.baksmali.Main','d','-a','26','-j','1',out/'classes.dex','-o',dec)
        f=dec/'e/e/a/MiniState225.smali';a=Path(actual)/'e/e/a/MiniState225.smali'
        need(digest(f)==row['generated_smali_sha256'],'exact MiniState proof-only output')
        abi_rows=lambda p:[l for l in p.read_text().splitlines() if l.startswith(('.class ','.super ','.field ','.method '))]
        need(abi_rows(f)==abi_rows(a),'actual MiniState member/constant ABI')
        program=work/'program';program.mkdir()
        run('java','-Xmx320m','-jar',cache/'deps/ecj.jar','-8','-nowarn','-g:lines,source','-encoding','UTF-8','-proc:none','-cp',os.pathsep.join(map(str,[*supports,cache/'deps/api28.jar',abi])),'-d',program,*[checked_file(self.root,{k:r[k] for k in ('path','sha256')}) for r in self.data['source']])
        need({p.relative_to(program).as_posix() for p in program.rglob('*.class')}==set(self.data['classes']),'exact 21 current emitted JVM classes; support excluded')
        dex=work/'dex';dex.mkdir();cmd=['java','-Xmx450m','-cp',cache/'deps/r8.jar','com.android.tools.r8.D8','--debug','--min-api','26','--lib',cache/'deps/api28.jar','--lib',Path(shutil.which('java')).resolve().parents[1]]
        for p in [*supports,abi]:cmd.extend(['--classpath',p])
        run(*cmd,'--output',dex,*[program/p for p in sorted(self.data['classes'])])
        need({p.name for p in dex.iterdir()}=={'classes.dex'} and digest(dex/'classes.dex')==self.data['dex_sha256'],'exact proof-only current D8')
        decoded=work/'decoded';run('java','-Xmx240m','-cp',cp,'com.android.tools.smali.baksmali.Main','d','-a','26','-j','1',dex/'classes.dex','-o',decoded)
        need({p.relative_to(decoded).as_posix():digest(p) for p in decoded.rglob('*.smali')}==self.data['generated'],'exact current generated definitions; no support class in output')
        verify(Path(actual)/'e/e/a',decoded/'e/e/a',HERE.parent,self.data)
        print('PASS complete runtime 52 Mini/Direct raw files; no donor, 185 selected methods, 30 unproven retained',flush=True)
    def compile_trace(self,abi,cache,work,run,javac):
        work.mkdir();supports=self.support(abi,cache,work/'support',run);out=work/'program';out.mkdir()
        run(javac,'-source','8','-target','8','-g:lines,source','-encoding','UTF-8','-proc:none','-cp',os.pathsep.join(map(str,[*supports,cache/'deps/api28.jar',abi])),'-d',out,*[checked_file(self.root,{k:r[k] for k in ('path','sha256')}) for r in self.data['source']])
        need({p.relative_to(out).as_posix() for p in out.rglob('*.class')}==set(self.data['trace_classes']),'real current Mini/Direct Java trace 21 classes')
        print('PASS actual current Mini/Direct two source trace, 21 JVM classes, compile-only ABI isolated',flush=True)
