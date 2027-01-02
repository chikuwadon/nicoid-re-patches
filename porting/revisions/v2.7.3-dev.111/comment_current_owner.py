"""Complete current comment provenance; old runtime bytes retained."""
import hashlib,json,os,shutil,sys
from pathlib import Path
from owner import checked_file,digest,read_json
HERE=Path(__file__).resolve().parent
sys.path.insert(0,str(HERE/'tests'))
from verify_comment_full import check
def need(ok,msg):
    if not ok:raise ValueError(msg)
class CommentCurrentOwner:
    def __init__(self,root,manifest,*,parent,accepted):
        self.root=Path(root);self.manifest=Path(manifest);d=self.data=read_json(manifest)
        need(d['schema']==1 and d['public_parent']==parent and d['accepted_candidate']==accepted and d['no_runtime_donor'] is True,'exact approved comment successor')
        p=HERE.parent/'v2.7.3-dev.110'
        old=p/'comment-ownership.json';need(digest(old)==d['prior_manifest_sha256'],'prior 56 comment method manifest pin')
        self.old=read_json(old);self.prev_verifier=p/'tests/verify_comment_sources.py';self.interpreter=p.parent/'v2.7.3-dev.109/tests/proof_engine.py'
        self.proof=d['proof']['methods'];self.defs={'Le/e/a/'+n+';' for n in self.proof}|{'Le/e/a/CommentMotionRules;'}
        need(len(self.defs)==10 and sum(r['actual_count'] for r in self.proof.values())==86 and all(r['full'] for r in self.proof.values()),'exact 86 new-proof +10 prior Rules methods')
        need(d['proof']['sha256']==hashlib.sha256((json.dumps(self.proof,sort_keys=True,indent=2)+'\n').encode()).hexdigest(),'exact current comment proof receipt')
        # All predecessor selected actual methods remain pinned, independently of generated register layout.
        for t,r in self.old['proof']['methods'].items():
            if t=='Le/e/a/CommentMotionRules;':continue
            n=t[7:-1];q=self.proof[n]
            need(r['actual_sha256']==q['actual_sha256'] and all(q['methods'][k]['actual_sha256']==v['actual_sha256'] for k,v in r['methods'].items()),'prior 56 method proof retained '+n)
        need(digest(HERE/'tests/verify_comment_full.py')==d['verifier_sha256'] and digest(HERE/'tests/test_comment_full_negative.py')==d['negative_sha256'],'new strict comment verifier pins')
        need(all(checked_file(root,r).name==n for n,r in d['source'].items()),'exact chosen source files')
        checked_file(root,d['compile_only'])
    def verify_final(self,root):
        root=Path(root)
        need(all(digest(root/('e/e/a/'+t+'.smali'))==r['actual_sha256'] for t,r in self.proof.items()),'exact current comment runtime raw preserved')
        need(digest(root/'e/e/a/CommentMotionRules.smali')==self.old['proof']['methods']['Le/e/a/CommentMotionRules;']['actual_sha256'],'exact prior Rules raw')
    def stub(self,cache,work,run):
        work.mkdir();out=work/'classes';out.mkdir()
        run('java','-Xmx250m','-jar',cache/'deps/ecj.jar','-8','-nowarn','-g:none','-proc:none','-cp',cache/'deps/api28.jar','-d',out,checked_file(self.root,self.data['compile_only']))
        need({x.relative_to(out).as_posix():digest(x) for x in out.rglob('*.class')}==self.data['compile_only_classes'],'exact excluded View signature projection')
        return out
    def verify(self,abi,current_abi,cache,work,parent_root,final_root,run,cp):
        self.verify_final(parent_root);self.verify_final(final_root)
        work.mkdir();stub=self.stub(cache,work/'api35',run)
        rules=work/'rules';rules.mkdir()
        # Only this predecessor source class is needed while compiling current siblings.
        run('java','-Xmx250m','-jar',cache/'deps/ecj.jar','-8','-nowarn','-g:none','-encoding','UTF-8','-proc:none','-cp',os.pathsep.join(map(str,[abi,cache/'deps/api28.jar'])),'-d',rules,checked_file(self.root,self.data['source']['CommentMotionRules.java']))
        need({x.relative_to(rules).as_posix():digest(x) for x in rules.rglob('*.class')}==self.data['prior_rules_compile_classes'],'exact prior Rules Java program support')
        outputs={}
        for group in self.data['compiler_groups']:
            n=group['id'];area=work/n;area.mkdir();out=area/'program';out.mkdir()
            supports=[abi,rules] if n=='current' else [stub,abi]
            sources=[checked_file(self.root,self.data['source'][x]) for x in group['sources']]
            run('java','-Xmx300m','-jar',cache/'deps/ecj.jar','-8','-nowarn','-g:lines,source','-encoding','UTF-8','-proc:none','-cp',os.pathsep.join(map(str,[*supports,cache/'deps/api28.jar'])),'-d',out,*sources)
            files={p.relative_to(out).as_posix() for p in out.rglob('*.class')}
            need(files==set(group['classes']),'actual comment program inventory '+n)
            dest=area/'dex';dest.mkdir()
            # Use only the public actual ABI and old Rules class as D8 classpath.
            # API35 stub supplies javac only, not runtime or emitted DEX.
            cmd=['java','-Xmx450m','-cp',cache/'deps/r8.jar','com.android.tools.r8.D8','--debug','--min-api','26','--lib',cache/'deps/api28.jar','--lib',Path(shutil.which('java')).resolve().parents[1],'--classpath',abi]
            if n=='current':cmd.extend(['--classpath',rules])
            run(*cmd,'--output',dest,*[out/x for x in sorted(files)])
            need({p.name for p in dest.iterdir()}=={'classes.dex'} and digest(dest/'classes.dex')==group['dex_sha256'],'exact current comment proof DEX '+n)
            decoded=area/'decoded';run('java','-Xmx240m','-cp',cp,'com.android.tools.smali.baksmali.Main','d','-a','26','-j','1',dest/'classes.dex','-o',decoded)
            need({p.relative_to(decoded).as_posix():digest(p) for p in decoded.rglob('*.smali')}==group['generated'],'exact current comment proof generated definition inventory '+n)
            outputs[n]=decoded/'e/e/a'
        observed=check(Path(final_root)/'e/e/a',outputs['current'],outputs['rate'],self.prev_verifier,self.interpreter)
        need(observed==self.proof,'actual complete comment proof receipt')
        run(sys.executable,'-B',HERE/'tests/test_comment_full_negative.py',Path(final_root)/'e/e/a',outputs['current'],outputs['rate'],self.prev_verifier,self.interpreter)
        print('PASS Phase5 complete comment 10 types / 96 methods (new 5 types / 40 methods); all prior runtime raw kept, 432 ordered / 5156 caught paths',flush=True)
    def compile_trace(self,abi,cache,work,run,javac):
        work.mkdir();stub=self.stub(cache,work/'api35',run)
        for group in self.data['trace_groups']:
            n=group['id'];out=work/n;out.mkdir()
            support=[abi] if n=='current' else [stub,abi]
            sources=[checked_file(self.root,self.data['source'][x]) for x in group['sources']]
            run(javac,'-source','8','-target','8','-g:lines,source','-encoding','UTF-8','-proc:none','-cp',os.pathsep.join(map(str,[*support,cache/'deps/api28.jar'])),'-d',out,*sources)
            need({p.relative_to(out).as_posix() for p in out.rglob('*.class')}==set(group['classes']),'exact full current comment Java trace scope '+n)
        print('PASS actual complete comment current 6 Java sources, 9 JVM classes, API35 stub isolated',flush=True)
