"""Full current Java proof for the inherited SelectionSurface runtime owner."""
import importlib.util,os,shutil
from pathlib import Path
from owner import checked_file,digest,need,read_json
from runtime_leaves import method_map,hashtext
HERE=Path(__file__).resolve().parent
ROOT=HERE.parents[2]
T='Le/e/a/SelectionSurface263;'
REL=T[1:-1]+'.smali'
CLASS=T[1:-1]+'.class'
SOURCE='porting/source-ownership/java/batch10/e/e/a/SelectionSurface263.java'
HISTORY='porting/revisions/v2.7.3-dev.7/selection-surface-ownership.json'
def inventory(root,suffix):return {p.relative_to(root).as_posix() for p in root.rglob('*'+suffix)}
class SurfaceOwner:
    def __init__(self,parent,accepted,previous):
        d=self.data=read_json(HERE/'surface-ownership.json')
        need(set(d)=={'schema','version','public_parent','accepted_candidate','source','historical','proof','negative','definition','methods','generated','classes'} and
             d['schema']==1 and d['version']=='2.7.3-dev.107' and d['public_parent']==parent and d['accepted_candidate']==accepted,'surface owner baseline')
        self.source=checked_file(ROOT,d['source'])
        historic=checked_file(ROOT,d['historical'])
        need(d['source']['path']==SOURCE and d['historical']['path']==HISTORY and previous.names=={'SelectionSurface263'} and set(previous.defs)=={T} and
             set(d['definition'])=={T} and d['definition'][T]==read_json(historic)['definitions'][T]['sha256'] and
             d['definition'][T]==previous.defs[T]['sha256'],'explicit prior composite successor boundary')
        need(len(d['methods'])==22 and d['classes']==[CLASS] and set(d['generated'])=={'dex','smali'},'surface full generated scope')
        self.defs={T};self.n=checked_file(ROOT,d['negative'])
        pf=checked_file(ROOT,d['proof']);spec=importlib.util.spec_from_file_location('surface_current_trace',pf)
        self.proof=importlib.util.module_from_spec(spec);spec.loader.exec_module(self.proof)
    def verify_final(self,root):
        target=root/REL;need(digest(target)==self.data['definition'][T],'approved SelectionSurface binary owner drift')
        rows=method_map(target.read_text())
        need(set(rows)==set(self.data['methods']) and all(hashtext(v)==self.data['methods'][k] for k,v in rows.items()),'approved complete surface methods drift')
    def compile(self,abi,cache,work,runner,*,javac=None):
        work.mkdir();out=work/'program';out.mkdir()
        prefix=[javac,'-source','8','-target','8'] if javac else ['java','-jar',cache/'deps/ecj.jar','-8','-nowarn']
        runner(*prefix,'-g:lines,source','-encoding','UTF-8','-proc:none','-cp',os.pathsep.join(map(str,[abi,cache/'deps/api28.jar'])),'-d',out,self.source)
        need(inventory(out,'.class')=={CLASS},'current surface class inventory')
        return out
    def verify(self,abi,cache,work,root,runner,smali_cp,prior):
        self.verify_final(root);out=self.compile(abi,cache,work,runner)
        jar=work/'program.jar';prior.engine.jar_folder(out,jar)
        d8=work/'d8';d8.mkdir()
        runner('java','-Xmx300m','-cp',cache/'deps/r8.jar','com.android.tools.r8.D8','--release','--min-api','26','--lib',cache/'deps/api28.jar','--lib',Path(shutil.which('java')).resolve().parents[1],'--classpath',abi,'--output',d8,jar)
        need({p.name for p in d8.iterdir()}=={'classes.dex'} and digest(d8/'classes.dex')==self.data['generated']['dex'],'surface D8 candidate pin')
        decoded=work/'decoded'
        runner('java','-Xmx220m','-cp',smali_cp,prior.BAK,'d','-a','26','-j','1',d8/'classes.dex','-o',decoded)
        need(inventory(decoded,'.smali')=={REL} and digest(decoded/REL)==self.data['generated']['smali'],'surface generated exact type pin')
        result=self.proof.verify(decoded/REL,root/REL)
        need(result=={'exact':13,'symbolic_methods':9,'symbolic_paths':5249},'surface proof coverage')
        runner('python3','-B',self.n,decoded/REL,root/REL)
        return decoded
