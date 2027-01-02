"""All 74 current outer methods, and eleven previously owned real nested sources.
Whole accepted compatibility definitions retained; no new donor.
"""
import hashlib,importlib.util,os,shutil
from pathlib import Path
from owner import checked_file,digest,need,read_json
from runtime_leaves import method_map,hashtext
HERE=Path(__file__).resolve().parent;ROOT=HERE.parents[2]
N={'CatalogReorder98','PlaylistCatalogD2'}
P='e/e/a/'
def inventory(root,suffix):return {p.relative_to(root).as_posix() for p in root.rglob('*'+suffix)}
def smali(root,n):return root/(P+n+'.smali')
class CatalogCompleteOwner:
    def __init__(self,parent,accepted,prior_group):
        d=self.data=read_json(HERE/'catalog-outer-ownership.json')
        need(set(d)=={'schema','version','public_parent','accepted_candidate','sources','nested','classes','trace_classes','no_runtime_donor','trace_omit_prior_outer_sources','trace_abi_support','proof','generated_dex_sha256','accepted_actual_method_count','selected_method_count','selected_paths','combined_trace','negative','span_proof','proof_dependencies'} and d['schema']==1 and d['version']=='2.7.3-dev.108' and d['public_parent']==parent and d['accepted_candidate']==accepted and d['no_runtime_donor'] is True,'catalog complete source baseline')
        need(set(d['sources'])==N and d['selected_method_count']=={'CatalogReorder98':46,'PlaylistCatalogD2':28} and d['accepted_actual_method_count']=={'CatalogReorder98':46,'PlaylistCatalogD2':28} and set(d['trace_omit_prior_outer_sources'])==N,'catalog selected source scope')
        self.sources={n:checked_file(ROOT,{k:row[k] for k in ('path','sha256')}) for n,row in d['sources'].items()}
        self.prior={n:checked_file(ROOT,row['prior_source']) for n,row in d['sources'].items()}
        expected_nested={t[1:-1].split('/')[-1] for t in prior_group.defs if t[1:-1].split('/')[-1].split('$')[0] in N}
        need(expected_nested==set(d['nested']) and len(expected_nested)==11,'catalog predecessor nested scope')
        need(all(row['approved_sha256']==prior_group.defs['L'+P+n+';']['sha256'] for n,row in d['nested'].items()),'prior catalog definition collision')
        self.proof_path=checked_file(ROOT,d['proof']);self.negative=checked_file(ROOT,d['negative'])
        import sys
        sys.path.insert(0,str(HERE/'tests'))
        for row in d['proof_dependencies']:checked_file(ROOT,row)
        sp=importlib.util.spec_from_file_location('catalog_predecessor_source_spans',checked_file(ROOT,d['span_proof']));spans=importlib.util.module_from_spec(sp);sp.loader.exec_module(spans)
        spans.verify(ROOT,HERE/'catalog-outer-ownership.json')
        sp=importlib.util.spec_from_file_location('catalog_current_effect_proof',self.proof_path);self.proof=importlib.util.module_from_spec(sp);sp.loader.exec_module(self.proof)
        self.classes={P+n+'.class' for n in N|expected_nested}
        need(set(d['classes'])==set(d['trace_classes'])==self.classes and len(self.classes)==13,'catalog source inventory')
        ct=d['combined_trace'];self.catalog_data=checked_file(ROOT,ct['actual_catalog_data_source'])
        need(ct['omit_prior_catalog_data_trace_compile'] is True and ct['prior_nested_source_spans_exact']==11 and set(ct['classes'])==self.classes|{P+'CatalogData281.class'} and self.catalog_data.relative_to(ROOT).as_posix()=='porting/source-ownership/java/e/e/a/CatalogData281.java','combined CatalogData trace source/ABI scope')
        self.support=set(d['trace_abi_support'])-{'Le/e/a/CatalogData281;'}
        need(self.support=={'Le/e/a/RuntimeLogic274;','Le/e/a/CatalogLogic275;','Le/e/a/CatalogOrder276;','Le/e/a/ListLayout279;','Le/e/a/SelectionLogic280;'},'combined catalog helper scope')
    def verify_final(self,root):
        for n,row in self.data['sources'].items():
            target=smali(root,n);need(digest(target)==row['accepted_sha256'],'whole approved complete outer drift '+n)
            actual=method_map(target.read_text())
            selected={v['accepted_method']:v['sha256'] for v in row['selected'].values()}
            need(len(actual)==self.data['accepted_actual_method_count'][n] and len(selected)==self.data['selected_method_count'][n] and set(actual)==set(selected)|set(row['unverified_accepted_methods']) and not row['unverified_accepted_methods'],'complete method ownership inventory')
            need(all(hashtext(actual[k])==v for k,v in selected.items()),'selected method drift '+n)
        for n,row in self.data['nested'].items():need(digest(smali(root,n))==row['approved_sha256'],'approved catalog nested drift '+n)
    def trace_compile(self,abi,cache,work,runner,support,javac):
        need(set(support)==self.support and all(x.is_dir() for x in support.values()),'actual prior helper classpath')
        work.mkdir();out=work/'program';out.mkdir()
        runner(javac,'-source','8','-target','8','-g:lines,source','-encoding','UTF-8','-proc:none','-cp',os.pathsep.join(map(str,[abi,*[support[t] for t in sorted(support)],cache/'deps/api28.jar'])),'-d',out,*[self.sources[n] for n in sorted(N)],self.catalog_data)
        need(inventory(out,'.class')==set(self.data['combined_trace']['classes']),'actual combined catalog/Entry + data source class inventory')
        print('PASS single actual current Catalog/Playlist source trace and CatalogData281 with real Entry, no duplicate enclosing shells',flush=True)
        return out
    def verify(self,abi,cache,work,root,prior_generated,runner,smali_cp,prior):
        self.verify_final(root)
        work.mkdir();overlay_abi=work/'current-helper-abi.jar'
        runner('python3','-B',ROOT/'porting/revisions/v2.6.5-dev.12/compile_abi.py',ROOT/'porting/tools/helper_compile_stubs.py',root,overlay_abi)
        out=work/'program';out.mkdir()
        runner('java','-jar',cache/'deps/ecj.jar','-8','-nowarn','-g:lines,source','-encoding','UTF-8','-proc:none','-cp',os.pathsep.join(map(str,[overlay_abi,abi,cache/'deps/api28.jar'])),'-d',out,*[self.sources[n] for n in sorted(N)])
        need(inventory(out,'.class')==self.classes,'catalog actual ECJ class inventory')
        jar=work/'program.jar';prior.engine.jar_folder(out,jar)
        d8=work/'d8';d8.mkdir()
        runner('java','-Xmx320m','-cp',cache/'deps/r8.jar','com.android.tools.r8.D8','--release','--min-api','26','--lib',cache/'deps/api28.jar','--lib',Path(shutil.which('java')).resolve().parents[1],'--classpath',overlay_abi,'--classpath',abi,'--output',d8,jar)
        need({p.name for p in d8.iterdir()}=={'classes.dex'} and digest(d8/'classes.dex')==self.data['generated_dex_sha256'],'catalog actual generated DEX pin')
        decoded=work/'decoded'
        runner('java','-Xmx220m','-cp',smali_cp,prior.BAK,'d','-a','26','-j','1',d8/'classes.dex','-o',decoded)
        need(inventory(decoded,'.smali')=={P+n+'.smali' for n in N|set(self.data['nested'])},'catalog generated type scope')
        for n,row in self.data['sources'].items():need(digest(smali(decoded,n))==row['generated_sha256'],'current complete outer D8 pin '+n)
        def nh(p):return hashlib.sha256(('\n'.join(self.proof.nd(p.read_text()))+'\n').encode()).hexdigest()
        for n,row in self.data['nested'].items():
            need(digest(smali(decoded,n))==row['generated_sha256'] and nh(smali(decoded,n))==row['new_generated_nondebug_sha256']==row['prior_generated_nondebug_sha256']==nh(smali(prior_generated,n)),'proved predecessor nested generated equality '+n)
        rows=self.proof.verify(decoded/P,root/P)
        need(rows=={n:row['selected'] for n,row in self.data['sources'].items()},'catalog selected effect proof receipt')
        runner('python3','-B',self.negative,decoded/P,root/P)
        print('PASS all 74 current Catalog/Playlist methods and eleven predecessor nested definitions; exact accepted binaries retained',flush=True)
        return decoded
