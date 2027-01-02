"""Complete current ModernShorts source proof; never contributes a runtime donor."""
import hashlib,json,os,shutil,sys
from pathlib import Path
from owner import checked_file,read_json,digest
HERE=Path(__file__).resolve().parent
sys.path.insert(0,str(HERE/'tests'))
import proof_engine as v
from verify_modern_complete import verify,T
from network_abi import prepare_network_abi
need=v.need
class ModernCompleteOwner:
    def __init__(self,root,parent,accepted):
        self.root=root;d=self.data=read_json(HERE/'modern-complete.json')
        need(d['schema']==1 and d['version']=='2.7.3-dev.109' and d['public_parent']==parent and d['accepted_candidate']==accepted,'exact Modern successor')
        need(d['no_runtime_donor'] is True and len(d['actual_methods'])==108 and len(d['adapters'])==32 and len(d['classes'])==6 and len(d['generated'])==42,'Modern full scope')
        self.source=checked_file(root,d['source']);self.stub=checked_file(root,d['network_stub'])
        self.media=read_json(checked_file(root,d['media']))
        self.receipt=read_json(checked_file(root,d['proof']))
        for row in d['proof_scripts']:checked_file(root,row)
        need(set(self.receipt['methods']) and len(self.receipt['methods'])==111 and len(self.receipt['proof_only'])==4 and set(r['actual'] for r in self.receipt['methods'].values())==set(d['actual_methods']),'all 108 runtime methods accounted for')
    def verify_final(self,root):
        a=root/'e/e/a';d=self.data;f=a/'ModernShorts.smali'
        need(digest(f)==d['actual_outer_sha256'],'exact approved ModernShorts class raw')
        need({k:hashlib.sha256(x.encode()).hexdigest() for k,x in v.methods(f.read_text()).items()}==d['actual_methods'],'exact current 108 method definitions')
        need({p.name:digest(p) for p in a.glob('ModernShorts$$ExternalSyntheticLambda*.smali')}==d['adapters'],'exact existing 32 callback definitions')
        need(all(digest(a/n)==h for n,h in d['nested'].items()),'all existing nested ModernShorts runtime definitions')
    def network(self,parent,cache,work,run,smali_cp):
        return prepare_network_abi(parent,work,cache,self.stub,self.media,run,smali_cp)
    def verify(self,parent,abi,current_abi,life,cache,work,root,run,smali_cp):
        self.verify_final(root)
        work.mkdir()
        net=self.network(parent,cache,work/'network',run,smali_cp)
        out=work/'program';out.mkdir();dex=work/'dex';dex.mkdir()
        support=[life,net,current_abi,abi]
        need((life/'e/e/a/ModernShorts$2.class').is_file(),'genuine current lifecycle program support')
        run('java','-jar',cache/'deps/ecj.jar','-8','-nowarn','-g:lines,source','-encoding','UTF-8','-proc:none','-cp',os.pathsep.join(map(str,[*support,cache/'deps/api28.jar'])),'-d',out,self.source)
        files={p.relative_to(out).as_posix() for p in out.rglob('*.class')}
        need(files==set(self.data['classes']),'exact compiler program classes; stable network ABI never emitted')
        cmd=['java','-Xmx450m','-cp',cache/'deps/r8.jar','com.android.tools.r8.D8','--debug','--min-api','26','--lib',cache/'deps/api28.jar','--lib',Path(shutil.which('java')).resolve().parents[1]]
        for s in support:cmd.extend(['--classpath',s])
        run(*cmd,'--output',dex,*[out/p for p in sorted(files)])
        need({p.name for p in dex.iterdir()}=={'classes.dex'},'exact proof DEX scope')
        decoded=work/'decoded'
        run('java','-Xmx240m','-cp',smali_cp,'com.android.tools.smali.baksmali.Main','d','-a','26','-j','1',dex/'classes.dex','-o',decoded)
        need({p.relative_to(decoded).as_posix():digest(p) for p in decoded.rglob('*.smali')}==self.data['generated'],'exact generated D8 program definitions')
        a=root/'e/e/a';g=decoded/'e/e/a'
        need(v.nd((a/'ModernShorts.smali').read_text().split('.method ')[0])==v.nd((g/'ModernShorts.smali').read_text().split('.method ')[0]),'exact outer class/field annotations and definitions')
        result=verify(g,a)
        need(result==self.receipt,'all generated/actual proof result drift')
        run(sys.executable,'-B',HERE/'tests/test_ui_complete_negative.py',g,a,HERE.parent/'v2.7.3-dev.108/tests/verify_modern_projection.py',json.dumps({i:T[i] for i in range(11,22)}))
        run(sys.executable,'-B',HERE/'tests/test_media_negative.py',g,a)
        print('PASS complete ModernShorts current Java source provenance; 108/108 method definitions, 32 callbacks, no runtime class donor',flush=True)
