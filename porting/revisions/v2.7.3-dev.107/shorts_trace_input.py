"""One current ShortsBrowser source trace, never a runtime donor."""
import hashlib,importlib.util,json,os,sys
from pathlib import Path
HERE=Path(__file__).resolve().parent;ROOT=HERE.parents[2]
REL='porting/revisions/v2.7.3-dev.107/trace-java/e/e/a/ShortsBrowser.java'
def need(ok,msg):
    if not ok:raise ValueError(msg)
def sha(raw):return hashlib.sha256(raw).hexdigest()
def fragment(root,filename):
    lock=json.loads((root/'porting/revisions/v2.7.3-dev.107'/filename).read_text())
    row=lock['source'];p=root/row['path'];raw=p.read_bytes()
    need(p.resolve()==p and sha(raw)==row['sha256'],'exact reviewed fragment source drift')
    return raw.decode()
def combine(root=ROOT, *,fragments=None):
    path=root/'porting/revisions/v2.7.3-dev.106/shorts_trace_input.py'
    sp=importlib.util.spec_from_file_location('previous_shorts_trace',path);previous=importlib.util.module_from_spec(sp);sp.loader.exec_module(previous)
    _,raw=previous.contract(root);source=raw.decode()
    if fragments is None:
        fragments=[fragment(root,'shorts-'+name+'-identity.json') for name in ('render','attach','order')]
    render,attach,order=fragments
    start='    // The enclosing method is a compile-only shell.'
    end='    private static final class SearchGlyph extends Drawable {'
    need(source.count(start)==source.count(end)==1 and source.index(start)<source.index(end),'attach splice anchors')
    def only(txt,anchor):
        need(txt.count(anchor)==1 and txt.endswith('}\n'),'fragment method anchor')
        return txt[txt.index(anchor):-2]
    block=only(attach,'    static void attach(')+only(render,'    static void render(')+only(order,'    static void showOrder(')
    block+='    private static int dp(Context c,int size){return PanelUi.dp(c,size);}\n'
    block+='    private static String[] sortNames(Context c){return ShortsList278.sortNames(c);}\n'
    block+='    private static TextView text(Context c,int size,int color){return ShortsList278.text(c,size,color);}\n'
    imports='import android.view.DragEvent;\nimport android.widget.PopupMenu;\nimport android.widget.ListView;\nimport java.util.Random;\n'
    for line in imports.splitlines():need(line not in source,'duplicate import')
    return (source[:source.index(start)]+block+'\n'+source[source.index(end):]).replace('import android.app.Activity;\n','import android.app.Activity;\n'+imports).encode()
def contract(root=ROOT):
    lock=json.loads((root/'porting/revisions/v2.7.3-dev.107/shorts-trace.json').read_text());base=combine(root)
    # Trace real private helper calls, not the compile-only accessor shells.
    access=json.loads((root/'porting/revisions/v2.7.3-dev.107/shorts-accessors.json').read_text())
    need(sha(base)==access['combined_source_sha256'],'exact base composed source drift')
    sys.path.insert(0,str(HERE/'tests'))
    from verify_shorts_accessors import natural
    raw=natural(base);need(sha(raw)==access['source_sha256'],'natural complete trace source drift')
    need(set(lock)=={'schema','source','sha256','lambda_positions','classes'} and lock['schema']==1 and lock['source']==REL and sha(raw)==lock['sha256'],'combined Shorts source SHA')
    need(set(lock['classes'])=={'e/e/a/ShortsBrowser'+x+'.class' for x in ('','$1','$Card','$OrderRow','$Cards','$OrderRows','$SearchGlyph')},'combined trace class scope')
    return lock,raw
def compile(root,abi,cache,work,runner,support,javac):
    lock,raw=contract(root);src=root/REL
    need(not src.exists() and src.resolve()==src,'trace-only source collision')
    need(set(support)=={'Le/e/a/ListLayout279;','Le/e/a/ShortsFlow276;','Le/e/a/ShortsList278;','Le/e/a/ShortsMetadata281;'},'combined helper inventory')
    src.parent.mkdir(parents=True,exist_ok=True);src.write_bytes(raw)
    out=work/'program';out.mkdir(parents=True)
    runner(javac,'-source','8','-target','8','-g:lines,source','-encoding','UTF-8','-proc:none','-cp',os.pathsep.join(map(str,[abi,*[support[t] for t in sorted(support)],cache/'deps/api28.jar'])),'-d',out,src)
    need({p.relative_to(out).as_posix() for p in out.rglob('*.class')}==set(lock['classes']),'combined trace class scope')
    print('PASS one actual current Shorts trace, preserved prior class/lambda bodies and reviewed full attach/render/order methods',flush=True)
