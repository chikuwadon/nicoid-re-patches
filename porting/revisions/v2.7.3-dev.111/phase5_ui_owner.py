"""Current queue/glass and UI source proofs; retained approved runtime only."""
import hashlib,json,os,shutil,sys
from pathlib import Path
from owner import checked_file,digest,read_json
HERE=Path(__file__).resolve().parent;sys.path.insert(0,str(HERE/'tests'))
from verify_phase5_ui import verify_group,need,v,sha
class Phase5UiOwner:
    def __init__(self,root,parent,accepted):
        self.root=Path(root);self.data=d=read_json(HERE/'phase5-ui-ownership.json')
        need(d['schema']==1 and d['accepted_candidate']==accepted and d['public_parent']==parent and d['no_runtime_donor'] is True,'exact approved current UI proof')
        need(digest(HERE/'tests/verify_phase5_ui.py')==d['proof_sha256'],'strict proof script pin')
        need([g['id'] for g in d['groups']]==['queue','glass','legacy-ui','presentation','icons'],'reviewed group scope')
        all_rows=[(k,row) for g in d['groups'] for k,row in g['owners'].items()]
        self.defs={'Le/e/a/'+k+';' for k,row in all_rows};self.full={k for k,row in all_rows if row['complete']}
        need(len(self.defs)==len(all_rows)==44 and len(self.full)==37 and sum(len(r['methods']) for k,r in all_rows)==179,'exact reviewed source owner and method scope')
        for g in d['groups']:
            for src in g['sources']:checked_file(root,src)
        checked_file(root,{k:d['abi_stub'][k] for k in ('path','sha256')})
    def verify_final(self,helper,material):
        for g in self.data['groups']:
            root=Path(material if g['member']=='nicoid/material-slider.mpe' else helper)/'e/e/a'
            need(all(digest(root/(n+'.smali'))==r['actual_sha256'] for n,r in g['owners'].items()),'complete selected actual source definition pins '+g['id'])
    def stub(self,abi,current,cache,work,run,actual=None):
        row=self.data['abi_stub'];src=checked_file(self.root,{k:row[k] for k in ('path','sha256')})
        if actual is not None:
            p=Path(actual)/'e/e/a/Dev139.smali';a=v.methods(p.read_text())['player(Landroid/view/View;)Le/e/a/Media3VideoPlayer;']
            need(digest(p)==row['actual_sha256'] and sha(a)==row['method'] and '.annotation system Ldalvik/annotation/Throws;' in a and 'Ljava/lang/ReflectiveOperationException;' in a,'actual existing checked exception ABI')
        work.mkdir();run('java','-jar',cache/'deps/ecj.jar','-8','-nowarn','-g:none','-proc:none','-cp',os.pathsep.join(map(str,[*current,abi,cache/'deps/api28.jar'])),'-d',work,src)
        need({p.relative_to(work).as_posix() for p in work.rglob('*.class')}=={'e/e/a/Dev139.class'},'single proof-only checked exception ABI')
        return work
    def verify(self,abi,current,cache,work,public,actual,material,run,cp):
        self.verify_final(public,material);self.verify_final(actual,material)
        work.mkdir();stub=self.stub(abi,[current],cache,work/'stub',run,actual)
        for g in self.data['groups']:
            area=work/g['id'];area.mkdir();out=area/'program';out.mkdir();support=[current,abi]
            if g['id']=='presentation':support.insert(0,stub)
            run('java','-jar',cache/'deps/ecj.jar','-8','-nowarn',g['debug'],'-encoding','UTF-8','-proc:none','-cp',os.pathsep.join(map(str,[*support,cache/'deps/api28.jar'])),'-d',out,*[checked_file(self.root,r) for r in g['sources']])
            classes={p.relative_to(out).as_posix() for p in out.rglob('*.class')};need(classes==set(g['classes']),'exact proof class inventory '+g['id'])
            dex=area/'dex';dex.mkdir();cmd=['java','-Xmx450m','-cp',cache/'deps/r8.jar','com.android.tools.r8.D8','--release','--min-api','26','--lib',cache/'deps/api28.jar','--lib',Path(shutil.which('java')).resolve().parents[1]]
            for p in support:cmd.extend(['--classpath',p])
            run(*cmd,'--output',dex,*[out/p for p in sorted(classes)])
            need({p.name for p in dex.iterdir()}=={'classes.dex'},'single actual proof DEX')
            dec=area/'decoded';run('java','-Xmx240m','-cp',cp,'com.android.tools.smali.baksmali.Main','d','-a','26','-j','1',dex/'classes.dex','-o',dec)
            need({p.relative_to(dec).as_posix() for p in dec.rglob('*.smali')}=={'e/e/a/'+n for n in g['generated']},'no unreviewed proof def')
            reference=Path(material if g['member']=='nicoid/material-slider.mpe' else actual)/'e/e/a'
            verify_group(dec/'e/e/a',reference,g)
        run(sys.executable,'-B',HERE/'tests/test_phase5_ui_negative.py',work,actual,material,HERE/'phase5-ui-ownership.json')
        print('PASS Phase5 UI 37 complete (33 newly complete) +7 partial; 179 method proof rows, no runtime donor, 167 ordered/214 caught paths',flush=True)
    def compile_trace(self,abi,cache,work,run,javac,support=()):
        work.mkdir();stub=self.stub(abi,list(support),cache,work/'stub',run)
        for g in self.data['groups']:
            out=work/g['id'];out.mkdir();cp=[*support,abi]
            if g['id']=='presentation':cp.insert(0,stub)
            run(javac,'-source','8','-target','8','-g:lines,source','-encoding','UTF-8','-proc:none','-cp',os.pathsep.join(map(str,[*cp,cache/'deps/api28.jar'])),'-d',out,*[checked_file(self.root,r) for r in g['sources']])
            need({p.relative_to(out).as_posix() for p in out.rglob('*.class')}==set(g['trace_classes']),'actual Java trace class inventory '+g['id'])
        print('PASS actual current Phase5 queue, playback UI and legacy source trace inventory; compiler-only ABI isolated',flush=True)
