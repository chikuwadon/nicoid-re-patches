"""Current comment source ownership proof (Phase5 batch1); no runtime donor."""
import hashlib,json,os,shutil,sys
from pathlib import Path
from owner import checked_file,digest,read_json
HERE=Path(__file__).resolve().parent
sys.path.insert(0,str(HERE/'tests'))
from verify_comment_sources import verify,FULL,PARTIAL
def need(ok,msg):
    if not ok:raise ValueError(msg)
class CommentOwner:
    def __init__(self,root,manifest,*,parent,accepted):
        self.root=Path(root);self.manifest=Path(manifest);d=self.data=read_json(manifest)
        need(d['schema']==1 and d['public_parent']==parent and d['accepted_candidate']==accepted and d['no_runtime_donor'] is True,'exact approved comment successor')
        self.defs={'Le/e/a/'+n+';' for n in FULL|set(PARTIAL)}
        proof=d['proof']['methods'];self.proof=proof
        need(set(proof)==self.defs and sum(len(r['methods']) for r in proof.values())==56 and {n[7:-1] for n,r in proof.items() if r['complete']}==FULL,'exact selected 56 comment methods')
        need(len(d['source'])==6 and len(d['compiler_groups'])==2 and d['negatives']==14 and len(d['trace_classes'])==9,'exact comment source proof scope')
        need(all(checked_file(root,r).name==n for n,r in d['source'].items()),'current source pins')
        need(digest(HERE/'tests/verify_comment_sources.py')==d['verifier_sha256'] and digest(HERE/'tests/test_comment_sources_negative.py')==d['negative_test_sha256'],'comment proof script pins')
        self.interpreter=HERE.parent/'v2.7.3-dev.109/tests/proof_engine.py'
        # Receipt serialization itself is pinned as well as every individual method row.
        raw=(json.dumps(proof,sort_keys=True,indent=2)+'\n').encode()
        need(hashlib.sha256(raw).hexdigest()==d['proof']['sha256'],'exact selected proof receipt digest')
    def verify_final(self,root):
        need(all(digest(Path(root)/(t[1:-1]+'.smali'))==r['actual_sha256'] for t,r in self.proof.items()),'exact comment runtime scope retained')
    def verify(self,abi,current_abi,cache,work,parent_root,final_root,run,cp):
        self.verify_final(parent_root);self.verify_final(final_root)
        work.mkdir();outputs={};rule=None
        for group in self.data['compiler_groups']:
            n=group['id'];area=work/n;area.mkdir();out=area/'program';out.mkdir()
            need(n in ('motion-rules','comment-current') and group['compiler']==('release-g:none' if n=='motion-rules' else 'debug-g:lines,source'),'comment compile flags')
            support=[abi,current_abi]
            if n=='comment-current':
                need(rule is not None,'actual prior rule class support');support.insert(0,rule)
            sources=[checked_file(self.root,self.data['source'][x]) for x in group['sources']]
            flags='-g:none' if n=='motion-rules' else '-g:lines,source'
            run('java','-jar',cache/'deps/ecj.jar','-8','-nowarn',flags,'-encoding','UTF-8','-proc:none',
                '-cp',os.pathsep.join(map(str,[*support,cache/'deps/api28.jar'])),'-d',out,*sources)
            files={p.relative_to(out).as_posix() for p in out.rglob('*.class')}
            need(files==set(group['classes']),'exact comment program inventory '+n)
            dest=area/'dex';dest.mkdir()
            cmd=['java','-Xmx450m','-cp',cache/'deps/r8.jar','com.android.tools.r8.D8','--release' if n=='motion-rules' else '--debug','--min-api','26',
                 '--lib',cache/'deps/api28.jar','--lib',Path(shutil.which('java')).resolve().parents[1]]
            for x in support:cmd.extend(['--classpath',x])
            run(*cmd,'--output',dest,*[out/x for x in sorted(files)])
            need({p.name for p in dest.iterdir()}=={'classes.dex'} and digest(dest/'classes.dex')==group['dex_sha256'],'exact comment proof dex '+n)
            decoded=area/'decoded'
            run('java','-Xmx240m','-cp',cp,'com.android.tools.smali.baksmali.Main','d','-a','26','-j','1',dest/'classes.dex','-o',decoded)
            need({p.relative_to(decoded).as_posix():digest(p) for p in decoded.rglob('*.smali')}==group['generated'],'exact comment generated artifact inventory '+n)
            outputs[n]=decoded/'e/e/a'
            if n=='motion-rules':rule=out
        observed=verify(Path(final_root)/'e/e/a',outputs['comment-current'],outputs['motion-rules'],self.interpreter)
        need(observed==self.proof,'exact current comment selected method proofs')
        run(sys.executable,'-B',HERE/'tests/test_comment_sources_negative.py',Path(final_root)/'e/e/a',outputs['comment-current'],outputs['motion-rules'],self.interpreter)
        print('PASS Phase5 comments: 5 complete types / 42 methods; 4 partial / 14 methods, 64 ordered / 85 caught paths, no donor or registration change',flush=True)
    def compile_trace(self,abi,cache,work,run,javac):
        work.mkdir();out=work/'program';out.mkdir()
        sources=[checked_file(self.root,r) for r in self.data['source'].values()]
        run(javac,'-source','8','-target','8','-g:lines,source','-encoding','UTF-8','-proc:none','-cp',os.pathsep.join(map(str,[abi,cache/'deps/api28.jar'])),'-d',out,*sources)
        need({p.relative_to(out).as_posix() for p in out.rglob('*.class')}==set(self.data['trace_classes']),'exact actual comment Java trace class scope')
        print('PASS actual Phase5 current 6 comment source files, 9 JVM classes, proof-only scope kept out of runtime DEX',flush=True)
