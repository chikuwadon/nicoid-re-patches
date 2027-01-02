"""Compare real emitted DEX for all eleven new layout leaves through controlled Android boundary doubles."""
import argparse,hashlib,importlib.util,json,os,re,sys,tempfile
from pathlib import Path
from zipfile import ZipFile,ZIP_STORED
HERE=Path(__file__).resolve().parent
def need(ok,msg):
    if not ok:raise ValueError(msg)
def sha(p):return hashlib.file_digest(p.open('rb'),'sha256').hexdigest()
def h(s):return hashlib.sha256(s.encode()).hexdigest()
HELPER='ListLayout279'
PINS={'b617940948c72e23ea14cc536ff1400ea914a8967e928397958d550eac236c90','ea86eab30373dc2851f3eec6f71f10787fa7dbbbcfead1f4ce4092e7ce90491d'}
STUBS={
 'android/content/Context.java':"""package android.content;public class Context {public int mode,locale;public static java.util.List<String> events=new java.util.ArrayList<>();public static void ev(String s){events.add(s);}public Object getSystemService(String key){ev("service:"+key);if(mode==1)return null;if(mode==2)return "wrong";return new android.view.inputmethod.InputMethodManager(this);}}""",
 'android/os/Build.java':'package android.os;public final class Build {public static class VERSION {public static int SDK_INT;}}',
 'android/os/IBinder.java':'package android.os;public interface IBinder {}',
 'android/view/ViewParent.java':'package android.view;public interface ViewParent {}',
 'android/view/View.java':"""package android.view;import android.content.Context;public class View {public final Context context;public final String name;public Object tag;public ViewParent parent; public View(Context c){this(c,"v");}public View(Context c,String n){context=c;name=n;}public Object getTag(){Context.ev("tag:"+name);return tag;}public void setBackgroundColor(int c){Context.ev("background:"+name+":"+c);if(context.mode==3)throw new IllegalStateException();}public ViewParent getParent(){Context.ev("parent:"+name);return parent;}public String toString(){return name;}public static class MeasureSpec {public static final int EXACTLY=0x40000000;public static int getSize(int spec){Context.ev("size:"+spec);return spec&0x3fffffff;}public static int makeMeasureSpec(int size,int mode){Context.ev("measureSpec:"+size+":"+mode);return (size&0x3fffffff)|(mode&0xc0000000);}}}""",
 'android/view/ViewGroup.java':"""package android.view;import android.content.Context;import java.util.*;public class ViewGroup extends View implements ViewParent {public List<View> children=new ArrayList<>();public ViewGroup(Context c,String n){super(c,n);}public void adopt(View v){children.add(v);v.parent=this;}public int getChildCount(){Context.ev("count:"+name);return children.size();}public View getChildAt(int i){Context.ev("child:"+name+":"+i);return i<0||i>=children.size()?null:children.get(i);}public int indexOfChild(View v){Context.ev("index:"+name+":"+v);return children.indexOf(v);}public void removeView(View v){Context.ev("remove:"+name+":"+v);if(context.mode==4)throw new IllegalStateException();if(children.remove(v))v.parent=null;}public void addView(View v,int i){Context.ev("add:"+name+":"+v+":"+i);if(v.parent!=null)throw new IllegalStateException();if(i<0)i=children.size();children.add(i,v);v.parent=this;}}""",
 'android/widget/LinearLayout.java':'package android.widget;public class LinearLayout extends android.view.ViewGroup {public LinearLayout(android.content.Context c,String n){super(c,n);}}',
 'android/widget/FrameLayout.java':'package android.widget;import android.content.Context;public class FrameLayout extends android.view.ViewGroup {public String measured;public FrameLayout(Context c){super(c,"frame");}private void baseMeasure(int a,int b){Context.ev("measure:"+a+":"+b);measured=a+"/"+b;}protected void onMeasure(int a,int b){baseMeasure(a,b);}public void fixtureMeasure(int a,int b){baseMeasure(a,b);}}',
 'android/widget/ScrollView.java':'package android.widget;public class ScrollView extends android.view.ViewGroup {public ScrollView(android.content.Context c,String n){super(c,n);}}',
 'android/widget/TextView.java':"""package android.widget;import android.content.Context;public class TextView extends android.view.View {String text;float size;int color;String padding;boolean heading;public TextView(Context c){super(c,"text");Context.ev("newText");if(c==null)throw new IllegalArgumentException();}public void setText(CharSequence s){Context.ev("text:"+s);text=String.valueOf(s);}public void setTextSize(float f){Context.ev("textSize:"+f);size=f;}public void setTextColor(int c){Context.ev("color:"+c);color=c;}public void setPaddingRelative(int a,int b,int c,int d){padding=a+"/"+b+"/"+c+"/"+d;Context.ev("padding:"+padding);}public void setAccessibilityHeading(boolean h){Context.ev("heading:"+h);heading=h;}public String toString(){return text+"/"+size+"/"+color+"/"+padding+"/"+heading;}}""",
 'android/widget/EditText.java':"""package android.widget;import android.content.Context;public class EditText extends TextView {public boolean focus;public EditText(Context c){super(c);}public boolean hasFocus(){Context.ev("focus");return focus;}public android.os.IBinder getWindowToken(){Context.ev("token");return null;}public void clearFocus(){Context.ev("clearFocus");focus=false;}}""",
 'android/view/inputmethod/InputMethodManager.java':'package android.view.inputmethod;import android.content.Context;public class InputMethodManager {final Context c;public InputMethodManager(Context c){this.c=c;}public boolean hideSoftInputFromWindow(android.os.IBinder b,int f){Context.ev("hide:"+f);if(c.mode==5)throw new IllegalStateException();return true;}}',
 'e/e/a/LocalPlaylists.java':'package e.e.a;import android.content.Context;public class LocalPlaylists {public static String tr(Context c,String ja,String en,String zh){Context.ev("tr:"+ja+":"+en+":"+zh);if(c==null||c.mode==6)throw new IllegalStateException();return c.locale==0?ja:c.locale==1?en:zh;}}',
 'e/e/a/PlaylistVisualD2.java':'package e.e.a;import android.content.Context;public class PlaylistVisualD2 {public static int surface(Context c){Context.ev("surface");return c.mode*17;}public static int ink(int c){Context.ev("ink:"+c);return c+19;}public static int mix(int a,int b,int p){Context.ev("mix:"+a+":"+b+":"+p);return a+b+p;}public static int legible(int a,int b){Context.ev("legible:"+a+":"+b);return a^b;}public static int dp(Context c,int n){Context.ev("dp:"+n);return n*(c.mode+1);}}',
 'e/e/a/ShortsCard274.java':'package e.e.a;import android.content.Context;public class ShortsCard274 {public static int cardHeight(android.widget.FrameLayout card,int w){Context.ev("height:"+w);if(card.context.mode==6)throw new IllegalStateException();return w/2+33;}}'
}
TARGET_FIELDS={'CatalogReorder98':['hovered','rows'],'PlaylistCatalogD2':['c','host','query'],'ShortsBrowser$Card':[]}
CONSTRUCTORS={
 'CatalogReorder98':""".method constructor <init>(Landroid/widget/LinearLayout;Landroid/view/View;)V
    .registers 3
    invoke-direct {p0}, Ljava/lang/Object;-><init>()V
    iput-object p1,p0,Le/e/a/CatalogReorder98;->rows:Landroid/widget/LinearLayout;
    iput-object p2,p0,Le/e/a/CatalogReorder98;->hovered:Landroid/view/View;
    return-void
.end method""",
 'PlaylistCatalogD2':""".method constructor <init>(Landroid/content/Context;Le/e/a/CatalogReorder98;Landroid/widget/EditText;)V
    .registers 4
    invoke-direct {p0}, Ljava/lang/Object;-><init>()V
    iput-object p1,p0,Le/e/a/PlaylistCatalogD2;->c:Landroid/content/Context;
    iput-object p2,p0,Le/e/a/PlaylistCatalogD2;->host:Le/e/a/CatalogReorder98;
    iput-object p3,p0,Le/e/a/PlaylistCatalogD2;->query:Landroid/widget/EditText;
    return-void
.end method""",
 'ShortsBrowser$Card':""".method constructor <init>(Landroid/content/Context;)V
    .registers 2
    invoke-direct {p0,p1},Landroid/widget/FrameLayout;-><init>(Landroid/content/Context;)V
    return-void
.end method"""}
def main():
    p=argparse.ArgumentParser()
    for n in ('baseline','candidate','cache','repo'):p.add_argument(n,type=Path)
    p.add_argument('--probe',action='store_true');p.add_argument('--manifest',type=Path);a=p.parse_args()
    base,cand,cache,repo=(getattr(a,n).resolve() for n in ('baseline','candidate','cache','repo'))
    need(sha(base) in PINS,'unreviewed baseline')
    need(not a.probe or sha(cand)=='fdecef776c9a2ae4eef432884eb7972ed16552547dbc624ada0b2a2e3df8bffd','unreviewed probe DEX')
    spec=importlib.util.spec_from_file_location('runtime_oracle',repo/'porting/revisions/v2.7.3-dev.3/tests/verify_runtime_logic_parity.py')
    prev=importlib.util.module_from_spec(spec);spec.loader.exec_module(prev);selected,run=prev.selected,prev.run
    manifest=json.loads((a.manifest or HERE.parent/'list-layout.json').read_text())
    methods={typ[7:-1]:rows for typ,rows in manifest['methods'].items()}
    sys.path.insert(0,str(repo/'porting/tests'));from current_runtime_regression import test_inputs,CACHE_MANIFEST
    projector=test_inputs(cache,json.loads(CACHE_MANIFEST.read_text()))
    def extract(inp,work,inventory):
        work.mkdir(parents=True);dex=work/'source.dex';out=work/'raw'
        if inp.suffix=='.dex':dex.write_bytes(inp.read_bytes())
        else:
            with ZipFile(inp) as z:need(z.testzip() is None,'CRC');dex.write_bytes(z.read('nicoid/helpers.mpe'))
        run('java','-Xmx240m','-cp',str(cache/'new/*'),'com.android.tools.smali.baksmali.Main','d','-a','28','-j','1','--classes',','.join('Le/e/a/'+n+';' for n in sorted(inventory)),dex,'-o',out)
        folder=out/'e/e/a';need({x.stem for x in folder.glob('*.smali')}==inventory,'extract inventory')
        return folder
    def project(inp,work,new,support=None):
        inventory=set(methods)|({HELPER} if new else set());actual=extract(inp,work/'input',inventory|({'CatalogReorder98$Item'} if support is None else set()))
        support=actual if support is None else support
        reduced=work/'slice/e/e/a';reduced.mkdir(parents=True)
        for name,rows in methods.items():
            s=(actual/(name+'.smali')).read_text();b=selected(s,rows)
            need(all(h(v)==rows[k]['after' if new else 'before'] for k,v in b.items()),'actual leaf pin drift '+name)
            if name=='PlaylistCatalogD2':b.update(selected(s,{'tr(Landroid/content/Context;Ljava/lang/String;Ljava/lang/String;Ljava/lang/String;)Ljava/lang/String;'}))
            head='\n'.join(next(l for l in s.splitlines() if l.startswith(x)) for x in ('.class ','.super '))
            fields=[l for l in s.splitlines() if l.startswith('.field ') and l.split(' = ',1)[0].rsplit(' ',1)[-1].split(':',1)[0] in TARGET_FIELDS[name]]
            need(len(fields)==len(TARGET_FIELDS[name]),'owner field inventory')
            (reduced/(name+'.smali')).write_text(head+'\n\n'+'\n'.join(fields)+'\n\n'+CONSTRUCTORS[name]+'\n\n'+'\n\n'.join(b.values())+'\n')
        item=support/'CatalogReorder98$Item.smali'
        (reduced/item.name).write_bytes(item.read_bytes())
        if new:
            f=actual/(HELPER+'.smali');need(sha(f)==manifest['generated_sha256'],'generated helper pin')
            (reduced/f.name).write_bytes(f.read_bytes())
        dex=work/'slice.dex';run('java','-Xmx200m','-cp',str(cache/'new/*'),'com.android.tools.smali.smali.Main','a','-a','28','-j','1',work/'slice','-o',dex)
        sys.path.insert(0,str(projector));from enjarify.parsedex import DexFile
        from enjarify.jvm import writeclass
        from enjarify.jvm.optimization import options
        jar=work/'projected.jar';classes=set()
        with ZipFile(jar,'w',ZIP_STORED) as z:
            for c in DexFile(dex.read_bytes()).classes:
                n=c.name.decode('ascii');c.parseData();z.writestr(n+'.class',writeclass.toClassFile(c,options.NONE));classes.add(n)
        need(classes=={'e/e/a/'+n for n in inventory|{'CatalogReorder98$Item'}},'projection inventory')
        return jar,sha(item),support
    with tempfile.TemporaryDirectory(prefix='nre-list-layout-') as t:
        root=Path(t);old,oldpin,support=project(base,root/'old',False);new,newpin,_=project(cand,root/'new',True,support if a.probe else None)
        need(oldpin==newpin,'support item changed')
        stub=root/'stubs';classes=root/'classes';classes.mkdir()
        for n,s in STUBS.items():
            path=stub/n;path.parent.mkdir(parents=True,exist_ok=True);path.write_text(s)
        api=cache/'deps/api28.jar'
        run('java','-Xmx200m','-jar',cache/'deps/ecj.jar','-8','-nowarn','-proc:none','-cp',api,'-d',classes,*stub.rglob('*.java'),HERE/'ListLayoutParity.java')
        run('java','-Xmx260m','-cp',os.pathsep.join(map(str,(classes,api))),'ListLayoutParity',old,new)
        print('Exact real DEX list layout oracle',sha(base),sha(cand),'unchanged Item',oldpin,flush=True)
if __name__=='__main__':main()
