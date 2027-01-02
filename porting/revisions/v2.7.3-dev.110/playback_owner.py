"""Phase5 current data/geometry/icon/insets source-only ownership, no runtime donor."""
import hashlib,json,os,shutil,sys
from pathlib import Path
from owner import checked_file,digest,read_json
HERE=Path(__file__).resolve().parent
sys.path.insert(0,str(HERE/'tests'))
from verify_playback_data import verify_data,FULL as DATA_FULL,PARTIAL as DATA_PARTIAL
from verify_playback_ui import verify_icons,verify_insets,ICON,INSETS,ALIAS
def need(ok,msg):
    if not ok:raise ValueError(msg)
class PlaybackOwner:
    def __init__(self,root,parent,accepted):
        self.root=root;d=self.data=read_json(HERE/'playback-ownership.json')
        need(d['schema']==1 and d['public_parent']==parent and d['approved_candidate']==accepted and d['no_runtime_donor'] is True,'exact playback source-only contract')
        self.full=DATA_FULL|set(ALIAS.values())|{'NormalVideoInsets$Alignment'}
        self.partial=set(DATA_PARTIAL)|set(ICON)|{'NormalVideoInsets'}
        need(set(d['full'])==self.full and set(d['partial'])==self.partial and set(d['actual'])==self.full|self.partial,'exact source proof scope')
        self.defs={'Le/e/a/'+n+';' for n in self.full|self.partial}
        self.proof=read_json(checked_file(root,d['proof']))
        for row in [*d['source'],*d['stubs'],*d['proof_scripts']]:checked_file(root,row)
        need(len(self.full)==14 and len(self.partial)==4 and len(self.proof['data'])==38 and len(self.proof['icons']['methods'])==16 and len(self.proof['insets'])==10,'complete selected proof inventory')
    def verify_final(self,root):
        need(all(digest(root/'e/e/a'/(n+'.smali'))==h for n,h in self.data['actual'].items()),'exact all current selected runtime classes')
    def sdk_abi(self,cache,work,run):
        work.mkdir();sources=[checked_file(self.root,r) for r in self.data['stubs']]
        run('java','-jar',cache/'deps/ecj.jar','-8','-nowarn','-g:none','-proc:none','-d',work,*sources)
        need({p.relative_to(work).as_posix() for p in work.rglob('*.class')}=={'android/view/WindowInsets.class','android/view/WindowInsets$Type.class','android/graphics/Insets.class'},'compile-only existing guarded API signature scope')
        return work
    def verify(self,abi,current_abi,cache,work,parent,root,run,cp):
        self.verify_final(parent);self.verify_final(root)
        work.mkdir();sdk=self.sdk_abi(cache,work/'sdk-abi',run)
        outputs={}
        for group in self.data['groups']:
            n=group['id'];area=work/n;area.mkdir();out=area/'program';out.mkdir()
            support=[current_abi,abi]
            if n=='insets':support.insert(0,sdk)
            sources=[self.root/x for x in group['sources']]
            run('java','-jar',cache/'deps/ecj.jar','-8','-nowarn',group['debug'],'-encoding','UTF-8','-proc:none',
                '-cp',os.pathsep.join(map(str,[*support,cache/'deps/api28.jar'])),'-d',out,*sources)
            files={p.relative_to(out).as_posix() for p in out.rglob('*.class')}
            need(files==set(group['classes']),'exact program inventory '+n)
            dest=area/'dex';dest.mkdir()
            cmd=['java','-Xmx450m','-cp',cache/'deps/r8.jar','com.android.tools.r8.D8','--release','--min-api','26','--lib',cache/'deps/api28.jar','--lib',Path(shutil.which('java')).resolve().parents[1]]
            for x in support:cmd.extend(['--classpath',x])
            run(*cmd,'--output',dest,*[out/x for x in sorted(files)])
            need({p.name for p in dest.iterdir()}=={'classes.dex'},'exact single proof dex '+n)
            decoded=area/'decoded'
            run('java','-Xmx240m','-cp',cp,'com.android.tools.smali.baksmali.Main','d','-a','26','-j','1',dest/'classes.dex','-o',decoded)
            need({p.relative_to(decoded).as_posix():digest(p) for p in decoded.rglob('*.smali')}==group['generated'],'actual D8 definition pins '+n)
            outputs[n]=decoded/'e/e/a'
        observed={'data':verify_data(outputs['data'],root/'e/e/a'),'icons':verify_icons(outputs['icons'],root/'e/e/a'),'insets':verify_insets(outputs['insets'],root/'e/e/a')}
        need(observed==self.proof,'exact all selected method/adapter proof results')
        run(sys.executable,'-B',HERE/'tests/test_playback_proof_negative.py',outputs['data'],outputs['icons'],outputs['insets'],root/'e/e/a')
        print('PASS Phase5 playback 14 complete source-owned types, 70 current methods incl 22 partial, no runtime donor or registration change',flush=True)
    def compile_trace(self,abi,cache,work,run,javac):
        work.mkdir();sdk=self.sdk_abi(cache,work/'sdk-abi',run)
        # SessionOrder265 exact historical source is already a real compile
        # input in trace-dev265.py; PlayerIcons historical source is already
        # a Gradle helper compile input. Re-extraction is not needed.
        data=next(g for g in self.data['groups'] if g['id']=='data')
        srcs=[self.root/x for x in data['sources'] if not x.endswith('/SessionOrder265.java')]
        out=work/'data';out.mkdir()
        run(javac,'-source','8','-target','8','-g:lines,source','-encoding','UTF-8','-proc:none','-cp',
            os.pathsep.join(map(str,[abi,cache/'deps/api28.jar'])),'-d',out,*srcs)
        expected=set(data['classes'])-{'e/e/a/SessionOrder265.class','e/e/a/SessionOrder265$Item.class'}
        need({p.relative_to(out).as_posix() for p in out.rglob('*.class')}==expected,'actual data trace scope')
        out=work/'insets';out.mkdir();g=next(g for g in self.data['groups'] if g['id']=='insets')
        run(javac,'-source','8','-target','8','-g:lines,source','-encoding','UTF-8','-proc:none','-cp',
            os.pathsep.join(map(str,[sdk,abi,cache/'deps/api28.jar'])),'-d',out,self.root/g['sources'][0])
        need({p.relative_to(out).as_posix() for p in out.rglob('*.class')}==set(g['classes']),'actual normal inset trace scope')
        print('PASS actual Phase5 playback data 14 trace classes, insets 2; exact existing SessionOrder/PlayerIcons historical compiler inputs reused',flush=True)
