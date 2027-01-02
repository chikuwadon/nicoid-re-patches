"""Reconstruct current Cards/OrderRow and selected outer methods without
replacing the approved bytecode, preserving all unrelated runtime owners."""
import importlib.util,json,os,shutil,hashlib
from pathlib import Path
from owner import checked_file,digest,need,read_json
from runtime_leaves import method_map,hashtext
HERE=Path(__file__).resolve().parent
ROOT=HERE.parents[2]
SOURCE='porting/source-ownership/fragments/batch8-cards/java/e/e/a/ShortsBrowser.java'
TYPES={'Le/e/a/ShortsBrowser$Card;','Le/e/a/ShortsBrowser$OrderRow;'}
NAMES={'<clinit>','<init>','date','firstIndex277','merge','prefs','label','applyOrder','sort','lambda$applyOrder$11','lambda$static$0','lambda$static$1','lambda$static$2','lambda$sort$10'}
SUPPORT={'Le/e/a/ShortsFlow276;','Le/e/a/ShortsList278;','Le/e/a/ListLayout279;'}
def owner_path(t):return t[1:-1]+'.smali'
def inventory(p,ext):return {x.relative_to(p).as_posix() for x in p.rglob('*'+ext)}
class ShortsUI:
    def __init__(self,parent,accepted,competing):
        d=self.data=read_json(HERE/'shorts-ui-ownership.json')
        need(set(d)=={'schema','version','public_parent','accepted_candidate','source','proof','full_definitions','outer_methods','generated','compiler_only'} and d['schema']==1 and d['version']=='2.7.3-dev.105' and d['public_parent']==parent and d['accepted_candidate']==accepted,'Shorts UI baseline')
        self.source=checked_file(ROOT,d['source']);need(d['source']['path']==SOURCE,'Shorts UI source scope')
        proof=checked_file(ROOT,d['proof']);sp=importlib.util.spec_from_file_location('cards_trace',proof);self.proof=importlib.util.module_from_spec(sp);sp.loader.exec_module(self.proof)
        self.defs=TYPES
        expected=TYPES|{'Le/e/a/ShortsBrowser$Card$$ExternalSyntheticLambda'+str(i)+';' for i in range(3)}|{'Le/e/a/ShortsBrowser$OrderRow$$ExternalSyntheticLambda0;'}|{'Le/e/a/ShortsBrowser$$ExternalSyntheticLambda'+str(i)+';' for i in range(2,7)}
        need(not TYPES&set(competing) and set(d['full_definitions'])==expected and len(d['outer_methods'])==14 and {x.split('(')[0] for x in d['outer_methods']}==NAMES,'Shorts UI owner scope')
        # The nine aliases are corroborating bindings of already registered
        # factory owners, not nine new runtime owners.
        need(d['compiler_only']==['e/e/a/ShortsBrowser$Cards.class'],'Shorts shell inventory')
    def verify_final(self,root,*,successor_date=None):
        for typ,expected in self.data['full_definitions'].items():
            need(digest(root/owner_path(typ))==expected,'Shorts existing definition drift '+typ)
        rows=method_map((root/'e/e/a/ShortsBrowser.smali').read_text())
        expected=dict(self.data['outer_methods'])
        if successor_date is not None:
            sig='date(Le/e/a/ModernShorts$Item;Lorg/json/JSONObject;Lorg/json/JSONObject;)V'
            need(successor_date['before']==expected[sig] and successor_date['after']==hashtext(successor_date['bridge']) and
                 rows[sig]==successor_date['bridge'],'explicit Shorts date prehook successor drift')
            expected[sig]=successor_date['after']
        need(all(hashtext(rows[sig])==h for sig,h in expected.items()),'selected Shorts outer methods drift')
    def compile(self,abi,cache,work,runner,support,*,javac=None):
        need(set(support)==SUPPORT and all(p.exists() for p in support.values()),'missing verified actual helper ABI')
        work.mkdir();out=work/'program';out.mkdir()
        prefix=[javac,'-source','8','-target','8'] if javac else ['java','-jar',cache/'deps/ecj.jar','-8','-nowarn']
        deps=[abi,*[support[t] for t in sorted(support)],cache/'deps/api28.jar']
        runner(*prefix,'-g:lines,source','-encoding','UTF-8','-proc:none','-cp',os.pathsep.join(map(str,deps)),'-d',out,self.source)
        need(inventory(out,'.class')=={'e/e/a/ShortsBrowser.class','e/e/a/ShortsBrowser$Card.class','e/e/a/ShortsBrowser$OrderRow.class',*self.data['compiler_only']},'Shorts compiler program inventory')
        # Trace-only and production proof paths both exclude the explicit ABI shell.
        for p in self.data['compiler_only']:(out/p).unlink()
        return out
    def verify(self,abi,cache,work,root,runner,smali_cp,prior,support):
        self.verify_final(root)
        program=self.compile(abi,cache,work,runner,support)
        jar=work/'program.jar';prior.engine.jar_folder(program,jar)
        d8=work/'d8';d8.mkdir()
        runner('java','-Xmx400m','-cp',cache/'deps/r8.jar','com.android.tools.r8.D8','--debug','--min-api','26','--lib',cache/'deps/api28.jar','--lib',Path(shutil.which('java')).resolve().parents[1],'--classpath',abi,*[v for t in sorted(support) for v in ('--classpath',support[t])],'--output',d8,jar)
        decoded=work/'decoded'
        runner('java','-Xmx240m','-cp',smali_cp,prior.BAK,'d','-a','26','-j','1',d8/'classes.dex','-o',decoded)
        need(inventory(decoded,'.smali')==set(self.data['generated']),'Shorts proof D8 inventory')
        need(all(digest(decoded/p)==h for p,h in self.data['generated'].items()),'Shorts generated class exact pin')
        self.proof.verify(decoded/'e/e/a',root/'e/e/a')
        # The proof program and its debug-only annotation never enter a donor.
        print('PASS full Card/OrderRow and 14 selected outer methods, nine existing natural adapter bindings; approved definitions retained',flush=True)
