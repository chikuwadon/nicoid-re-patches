"""Complete source provenance for all 43 actual ShortsBrowser methods.
Separate proof sources and helper bridges retain the exact approved outer DEX.
"""
import hashlib,json,os,shutil,sys
from pathlib import Path
from owner import digest,need,read_json
from runtime_leaves import method_map,hashtext
from verify_shorts_accessors import natural,verify,ALIASES
from shorts_trace_input import combine
HERE=Path(__file__).resolve().parent;ROOT=HERE.parents[2];T='Le/e/a/ShortsBrowser;';REL='e/e/a/ShortsBrowser.smali'
class ShortsComplete:
    def __init__(self,old,proofs):
        d=self.data=read_json(HERE/'shorts-accessors.json')
        need(set(d)=={'schema','actual','aliases','combined_source_sha256','generated','inventory','note','source_sha256'} and d['schema']==1 and d['aliases']==ALIASES,'complete Shorts source/alias contract')
        inv=d['inventory'];need(set(inv)=={'actual_methods','compiler_glue','current_identity','overlap_old_identity_and_runtime_bridge','previous_identity','runtime_bridges','uncovered'},'complete method inventory schema')
        stages=old[8].stages;cards=old[6]
        previous=set(cards.data['outer_methods'])
        current={sig for p in proofs for sig in p.data['methods']}
        bridges={sig for stage in stages for sig in stage.data['methods'].get(T,{})}
        glue=set(d['actual'])
        need(previous==set(inv['previous_identity']) and current==set(inv['current_identity']) and bridges==set(inv['runtime_bridges']) and glue==set(inv['compiler_glue']) and
             [len(x) for x in (previous,current,bridges,glue)]==[14,11,14,6] and previous&bridges==set(inv['overlap_old_identity_and_runtime_bridge']) and len(previous&bridges)==2 and
             not current&(previous|bridges|glue) and not glue&(previous|bridges),'complete source proof partition drift')
        self.methods=previous|current|bridges|glue
        need(len(self.methods)==43 and self.methods==set(inv['actual_methods']) and inv['uncovered']==[],'complete actual method coverage')
        self.approved=read_json(ROOT/'porting/revisions/v2.7.3-dev.106/candidate.json')['owners'][T]['after']
        self.proofs=proofs
    def verify_final(self,root):
        pp=root/REL;need(digest(pp)==self.approved,'complete approved binary outer drift')
        actual=method_map(pp.read_text())
        need(set(actual)==self.methods and all(hashtext(actual[k])==v for k,v in self.data['actual'].items()),'actual method/compiler glue pin drift')
        for proof in self.proofs:
            d=proof.data;need(all(hashtext(actual[k])==v for k,v in d['methods'].items()),'complete new method raw drift')
            adapters=d.get('adapters',{})
            if 'adapter_sha256' in d:adapters={'e/e/a/ShortsBrowser$$ExternalSyntheticLambda7.smali':d['adapter_sha256']}
            need(all(digest(root/p)==v for p,v in adapters.items()),'complete prior callback binary drift')
    def verify(self,abi,cache,work,root,parent,runner,smali_cp,prior,helpers):
        self.verify_final(root)
        need(all(hashtext(method_map((parent/REL).read_text())[k])==v for k,v in self.data['actual'].items()),'actual public compiler glue drift')
        raw=combine(ROOT)
        need(hashlib.sha256(raw).hexdigest()==self.data['combined_source_sha256'],'base combined source drift')
        derived=natural(raw);need(hashlib.sha256(derived).hexdigest()==self.data['source_sha256'],'natural Java source drift')
        work.mkdir();src=work/'ShortsBrowser.java';src.write_bytes(derived)
        out=work/'program';out.mkdir()
        required={'Le/e/a/ListLayout279;','Le/e/a/ShortsFlow276;','Le/e/a/ShortsList278;','Le/e/a/ShortsMetadata281;'}
        need(set(helpers)==required and all(x.is_file() for x in helpers.values()),'actual helper program ABI inventory')
        cp=[abi,*[helpers[k] for k in sorted(helpers)],cache/'deps/api28.jar']
        runner('java','-m','jdk.compiler/com.sun.tools.javac.Main','-source','8','-target','8','-g:lines,source','-encoding','UTF-8','-proc:none','-cp',os.pathsep.join(map(str,cp)),'-d',out,src)
        classes={p.relative_to(out).as_posix() for p in out.rglob('*.class')}
        need(classes=={'e/e/a/ShortsBrowser'+n+'.class' for n in ('','$1','$Card','$OrderRow','$Cards','$OrderRows','$SearchGlyph')},'actual natural compiler class scope')
        d8=work/'dex';d8.mkdir()
        runner('java','-Xmx400m','-cp',cache/'deps/r8.jar','com.android.tools.r8.D8','--debug','--min-api','26','--lib',cache/'deps/api28.jar','--lib',Path(shutil.which('java')).resolve().parents[1],'--classpath',abi,
               *[v for k in sorted(helpers) for v in ('--classpath',helpers[k])],'--output',d8,*sorted(out.rglob('*.class')))
        decoded=work/'decoded'
        runner('java','-Xmx220m','-cp',smali_cp,prior.BAK,'d','-a','26','-j','1',d8/'classes.dex','-o',decoded)
        g=(decoded/REL).read_text();a=(root/REL).read_text();verify(g,a,self.data)
        old='invoke-static {p0, p1, p2}, Le/e/a/ShortsBrowser;->round'
        need(old in g,'missing accessor mutation anchor')
        try:verify(g.replace(old,old.replace('->round','->unexpectedRound'),1),a,self.data)
        except ValueError:print('PASS natural accessor target mutation rejected',flush=True)
        else:raise ValueError('accessor target mutation accepted')
        print('PASS complete 43 actual ShortsBrowser source provenance; no whole binary replacement',flush=True)
        return decoded
