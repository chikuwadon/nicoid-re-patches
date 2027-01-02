"""Current full Header and full SelectionD4 Java source proof.
The approved DEX remains the actual runtime. No proof program is emitted.
"""
import importlib.util,os,shutil,hashlib
from pathlib import Path
from zipfile import ZipFile
from owner import checked_file,digest,need,read_json
from runtime_leaves import method_map,hashtext
HERE=Path(__file__).resolve().parent
ROOT=HERE.parents[2]
T='Le/e/a/SelectionD4;'
H='Le/e/a/SelectionD4$Header;'
SUPPORT_CLASS='e/e/a/SelectionLogic280.class'
SOURCE='porting/source-ownership/fragments/batch9-header/java/e/e/a/SelectionD4.java'
PRIOR='porting/source-ownership/fragments/batch7/java/e/e/a/SelectionD4.java'
CLASSES={'e/e/a/SelectionD4'+s+'.class' for s in ('','$Header','$Mark','$Anchor','$State30')}
OLD_NESTED={T.removesuffix(';')+'$'+x+';' for x in ('Mark','Anchor','State30')}
CALLBACKS={H.removesuffix(';')+'$'+str(i)+';' for i in (0,1)}|{T.removesuffix(';')+'$'+str(i)+';' for i in range(8)}
A11Y_STUB='    static void a11y(android.view.View view, boolean selected) { throw new AssertionError(); }'
EXTRA_IMPORTS='''import android.app.Activity;
import android.view.View;
import android.view.MenuItem;
import android.widget.TextView;
import android.widget.Button;
import android.widget.CheckBox;
import android.widget.FrameLayout;
import android.widget.LinearLayout;
import android.graphics.drawable.StateListDrawable;
import android.text.TextUtils;
import android.os.Build;
'''
A11Y_REAL='''    static void a11y(android.view.View view, boolean selected) {
        view.setSelected(selected);
        if(android.os.Build.VERSION.SDK_INT>=30) {
            String text=selected?tr(view.getContext(),"選択済み","Selected","已選取"):tr(view.getContext(),"未選択","Not selected","未選取");
            State30.set(view,text);
        }
    }'''
def inventory(path,ext):return {p.relative_to(path).as_posix() for p in path.rglob('*'+ext)}
def raw_type(root,t):return root/(t[1:-1]+'.smali')
def load_module(path,name):
    spec=importlib.util.spec_from_file_location(name,path);m=importlib.util.module_from_spec(spec);spec.loader.exec_module(m);return m
class HeaderOwner:
    def __init__(self,parent,accepted,competing=()):
        d=self.data=read_json(HERE/'header-ownership.json')
        need(set(d)=={'schema','version','public_parent','accepted_candidate','source','prior_source',
                      'proof','outer_proof','trace_proof','full_definition','prior_nested','callbacks',
                      'outer_methods','outer_raw','generated','classes','support'} and d['schema']==1 and
             d['version']=='2.7.3-dev.106' and d['public_parent']==parent and d['accepted_candidate']==accepted,'Header baseline')
        self.source=checked_file(ROOT,d['source']);prior=checked_file(ROOT,d['prior_source'])
        need(d['source']['path']==SOURCE and d['prior_source']['path']==PRIOR,'Header source path')
        old=prior.read_text();new=self.source.read_text()
        # Preserve every previously selected real nested source body; replace
        # only the explicit enclosing compile-only a11y stub.
        need(old.endswith('}\n') and old.count(A11Y_STUB)==1 and new.count(A11Y_REAL)==1 and new.count(EXTRA_IMPORTS)==1 and
             new.replace(EXTRA_IMPORTS,'',1).startswith(old[:-2].replace(A11Y_STUB,A11Y_REAL,1).replace('/** Compile-only enclosing shell. Only Mark is emitted. */','/** Current Selection UI Java source; approved runtime definitions retained. */',1).replace('final class SelectionD4 {','final class SelectionD4 { SelectionD4() {}',1)),'prior selected source body drift')
        self.proof=load_module(checked_file(ROOT,d['proof']),'header_trace')
        self.outer=load_module(checked_file(ROOT,d['outer_proof']),'selection_outer_trace')
        self.trace=checked_file(ROOT,d['trace_proof'])
        self.defs={H,T}
        need(not self.defs&set(competing) and set(d['full_definition'])==self.defs and
             set(d['prior_nested'])==OLD_NESTED and set(d['callbacks'])==CALLBACKS and
             len(d['outer_methods'])==36 and set(d['generated'])=={T[1:-1]+'.smali',H[1:-1]+'.smali'} and
             set(d['classes'])==CLASSES and d['support']['type']=='Le/e/a/SelectionLogic280;','Header ownership or class scope drift')
        sm=read_json(ROOT/'porting/revisions/v2.7.3-dev.105/selection-logic.json')
        need(sm['source']['sha256']==d['support']['source_sha256'] and sm['owner']==d['support']['type'] and sm['generated_sha256']==d['support']['dex_sha256'],'actual prior helper proof drift')
    def verify_final(self,root):
        for t,h in {**self.data['full_definition'],**self.data['prior_nested'],**self.data['callbacks'],T:self.data['outer_raw']}.items():
            need(digest(raw_type(root,t))==h,'approved current Header/outer/adapter raw drift '+t)
        rows=method_map(raw_type(root,T).read_text())
        need(set(rows)==set(self.data['outer_methods']) and all(hashtext(rows[k])==v for k,v in self.data['outer_methods'].items()),'approved complete outer ABI hash drift')
    def compile(self,abi,cache,work,runner,support,*,javac=None):
        need(support.exists() and support.resolve()==support,'missing exact generated prior SelectionLogic ABI')
        if support.is_file():
            with ZipFile(support) as z:
                need(set(z.namelist())=={SUPPORT_CLASS},'unexpected support program jar scope')
                raw=z.read(SUPPORT_CLASS)
        else:
            need(inventory(support,'.class')=={SUPPORT_CLASS},'unexpected support class scope')
            raw=(support/SUPPORT_CLASS).read_bytes()
        if javac is None:
            need(hashlib.sha256(raw).hexdigest()==self.data['support']['ecj_class_sha256'],'actual prior ECJ support class drift')
        work.mkdir();out=work/'program';out.mkdir()
        prefix=[javac,'-source','8','-target','8'] if javac else ['java','-jar',cache/'deps/ecj.jar','-8','-nowarn']
        runner(*prefix,'-g:lines,source','-encoding','UTF-8','-proc:none','-cp',
               os.pathsep.join(map(str,[abi,support,cache/'deps/api28.jar'])),'-d',out,self.source)
        need(inventory(out,'.class')==CLASSES,'current combined Selection class inventory')
        # Trace every genuine nested source once. The enclosing proof-only
        # class now contains all owned outer methods.
        # For independent D8 proof, old three runtime nested owners remain
        # separately proved/owned, never enter this proof program.
        if javac is None:
            for t in OLD_NESTED:(out/(t[1:-1]+'.class')).unlink()
        print('PASS actual current combined Selection source compile (Header and prior three nested), enclosing shell excluded from runtime',flush=True)
        return out
    def verify(self,abi,cache,work,root,runner,smali_cp,prior,support):
        self.verify_final(root)
        program=self.compile(abi,cache,work,runner,support)
        jar=work/'program.jar';prior.engine.jar_folder(program,jar)
        d8=work/'d8';d8.mkdir()
        runner('java','-Xmx300m','-cp',cache/'deps/r8.jar','com.android.tools.r8.D8','--release','--min-api','26','--lib',cache/'deps/api28.jar',
               '--lib',Path(shutil.which('java')).resolve().parents[1],'--classpath',abi,'--classpath',support,'--output',d8,jar)
        decoded=work/'decoded'
        runner('java','-Xmx220m','-cp',smali_cp,prior.BAK,'d','-a','26','-j','1',d8/'classes.dex','-o',decoded)
        need(inventory(decoded,'.smali')==set(self.data['generated']),'Header proof D8 scope')
        need(all(digest(decoded/p)==v for p,v in self.data['generated'].items()),'Header generated D8 pin drift')
        self.proof.verify(raw_type(decoded,H),raw_type(root,H))
        self.outer.verify(raw_type(decoded,T),raw_type(root,T),self.trace)
        print('PASS full existing Header and complete SelectionD4 36-method source proof; no runtime proof donor',flush=True)
        return decoded
