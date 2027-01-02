"""Compile exact current state/callback proof inputs, never emit a runtime donor."""
import hashlib, json, os, shutil, sys, io
from pathlib import Path
from zipfile import ZipFile
from owner import checked_file
from shorts_factory_binding import bind
HERE=Path(__file__).resolve().parent;sys.path.insert(0,str(HERE/'tests'))
from verify_playback_current import verify,need,digest,methods,sha
class PlaybackCurrentOwner:
    def __init__(self,root,parent,accepted):
        self.root=Path(root);self.data=d=json.loads((HERE/'playback-current.json').read_text())
        need(d['schema']==1 and d['public_parent']==parent and d['accepted_candidate']==accepted and d['no_runtime_donor'] is True,'reviewed playback source-only baseline')
        need(digest(HERE/'tests/verify_playback_current.py')==d['proof_sha256'],'exact interpreter')
        self.defs={'Le/e/a/'+n+';' for n in (*d['owners'],*d['callbacks'])}
        need(len(self.defs)==13 and sum(r['complete'] for r in d['owners'].values())+len(d['callbacks'])==10 and sum(len(r['methods']) for r in d['owners'].values())+2*len(d['callbacks'])==63,'exact owner and selected method inventory')
        for r in d['sources']+d['stubs']:checked_file(self.root,r)
    def verify_final(self,actual):
        p=Path(actual)/'e/e/a'
        for n,r in {**self.data['owners'],**self.data['callbacks']}.items():
            need(digest(p/(n+'.smali'))==r['actual_sha256'],'approved retained owner '+n)
    def stubs(self,parent,cache,work,run,cp):
        work.mkdir();d=self.data
        with ZipFile(parent) as z:
            native=z.read('nicoid/method-delta.dex');cast=z.read('nicoid/cast-sdk.zip')
        need(hashlib.sha256(cast).hexdigest()=='bb259741bee08bae064af25d1735760caa8fd99e1eaecc697e362d59f35422d0','exact nested SDK')
        with ZipFile(io.BytesIO(cast)) as z:sdk=z.read('sdk-3.dex')
        need(hashlib.sha256(sdk).hexdigest()==d['cast_sdk3_sha256'],'exact nested owner DEX')
        (work/'native.dex').write_bytes(native);(work/'sdk.dex').write_bytes(sdk)
        def selected(member,names,out):
            run('java','-Xmx200m','-cp',cp,'com.android.tools.smali.baksmali.Main','d','-a','26','-j','1','--classes',','.join('L'+p[:-6]+';' for p in names),member,'-o',out)
        selected(work/'native.dex',list(d['native_abi_pins']),work/'native')
        for p,h in d['native_abi_pins'].items():need(digest(work/'native'/p)==h,'exact actual native declaration boundary')
        frag=(work/'native/com/sauzask/nicoid/NicoidVideoFragment.smali').read_text()
        need('.super Landroidx/fragment/app/Fragment;' in frag and '.field public a0:Lcom/devbrackets/android/exomedia/ui/widget/VideoView;' in frag,'native field and super ABI')
        selected(work/'sdk.dex',['e/e/a/PlaybackState.smali'],work/'sdk')
        state=work/'sdk/e/e/a/PlaybackState.smali';need(digest(state)==d['playback_state_sha256'],'actual nested PlaybackState definition')
        for k in ('isPlaying(Ljava/lang/Object;)Z','nonnegativePosition(Ljava/lang/Object;)J'):
            m=methods(state.read_text())[k]
            need(m.splitlines()[0]=='.method public static '+k and 'Ljava/lang/ReflectiveOperationException;' in m,'existing actual member/throws')
        out=work/'program';out.mkdir()
        run('java','-jar',cache/'deps/ecj.jar','-8','-nowarn','-g:none','-proc:none','-cp',cache/'deps/api28.jar','-d',out,*[checked_file(self.root,r) for r in d['stubs']])
        need({p.relative_to(out).as_posix():digest(p) for p in out.rglob('*.class')}==d['stub_classes'],'compile-only ABI source inventory')
        # Scaffolding is solely used to resolve reference types in the
        # already-pinned native declaration; never a program input.
        return out
    def compile(self,abi,support,cache,work,run,javac=None):
        d=self.data;out=work/'program';out.mkdir(parents=True)
        srcs=[checked_file(self.root,z) for z in d['sources'] if not z['path'].endswith('PopupReturnFactories.java')]
        factory=next(checked_file(self.root,z) for z in d['sources'] if z['path'].endswith('PopupReturnFactories.java'))
        cp=os.pathsep.join(map(str,[*support,abi,cache/'deps/api28.jar']))
        compiler=[javac,'-source','8','-target','8'] if javac else ['java','-jar',cache/'deps/ecj.jar','-8','-nowarn']
        run(*compiler,'-g:lines,source','-encoding','UTF-8','-proc:none','-cp',cp,'-d',out,*srcs)
        classes={p.relative_to(out).as_posix():digest(p) for p in out.rglob('*.class')}
        need(set(classes)==set(d['class_pins']) and (javac or classes==d['class_pins']),'exact selected program class inventory')
        f=work/'factory';f.mkdir()
        run(*compiler,'-g','-encoding','UTF-8','-proc:none','-cp',cp,'-d',f,factory)
        fac=f/'e/e/a/PopupReturnFactories.class';need({p.relative_to(f).as_posix() for p in f.rglob('*.class')}=={'e/e/a/PopupReturnFactories.class'} and (javac or digest(fac)==d['factory_class_sha256']),'exact factory compilation')
        return out,fac
    def verify(self,parent,abi,current,cache,work,public,actual,run,cp):
        self.verify_final(actual);work.mkdir();stub=self.stubs(parent,cache,work/'abi',run,cp)
        d=self.data;support=[stub,current,abi]
        out,fac=self.compile(abi,support[:-1],cache,work,run)
        bound,bindings=bind(fac.read_bytes(),factory='e/e/a/PopupReturnFactories',roles={'timeout':'lambda$0','complete':'lambda$1'},aliases={},static_owners={'timeout':'e/e/a/PopupReturn244','complete':'e/e/a/PopupReturn244'})
        need(hashlib.sha256(bound).hexdigest()==d['binding_sha256'] and all(r['binding']==bindings['complete' if n[-1] in '02' else 'timeout'] for n,r in d['callbacks'].items()),'typed factory live target binding')
        b=work/'PopupReturnFactories.class';b.write_bytes(bound)
        for name,mode,inputs,pins in [('current','--release',sorted(out.rglob('*.class')),d['generated']),('callbacks','--debug',[b],d['callback_generated'])]:
            area=work/name;area.mkdir();dex=area/'dex';dex.mkdir()
            cmd=['java','-Xmx400m','-cp',cache/'deps/r8.jar','com.android.tools.r8.D8',mode,'--min-api','26','--lib',cache/'deps/api28.jar','--lib',Path(shutil.which('java')).resolve().parents[1]]
            for s in support:cmd.extend(['--classpath',s])
            run(*cmd,'--output',dex,*inputs)
            need({p.name for p in dex.iterdir()}=={'classes.dex'},'single compiler proof DEX')
            dec=area/'decoded';run('java','-Xmx220m','-cp',cp,'com.android.tools.smali.baksmali.Main','d','-a','26','-j','1',dex/'classes.dex','-o',dec)
            need({p.relative_to(dec).as_posix():digest(p) for p in dec.rglob('*.smali')}==pins,'exact actual compiler output')
        verify(work/'current/decoded/e/e/a',work/'callbacks/decoded/e/e/a',Path(actual)/'e/e/a',Path(public)/'e/e/a',d)
        run(sys.executable,'-B',HERE/'tests/test_playback_current_negative.py',work/'current/decoded/e/e/a',work/'callbacks/decoded/e/e/a',Path(actual)/'e/e/a')
        print('PASS selected transfer, popup return and tab keep source proof: 10 full (8 new), 3 partial, 63 exact current methods incl 8 generated callback ABI methods; no donor',flush=True)
    def compile_trace(self,parent,abi,cache,work,run,cp,javac,support):
        work.mkdir();stub=self.stubs(parent,cache,work/'abi',run,cp)
        self.compile(abi,[stub,*support],cache,work,run,javac)
        print('PASS actual current transfer/popup/tab state source and typed factories, exact trace class inventory',flush=True)
