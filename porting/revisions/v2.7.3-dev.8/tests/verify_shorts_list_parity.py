"""Compare actual old and new nine Shorts list methods with explicit Android boundary doubles."""
import argparse,hashlib,importlib.util,json,os,sys,tempfile
from pathlib import Path
from zipfile import ZipFile,ZIP_STORED
HERE=Path(__file__).resolve().parent
def need(ok,msg):
    if not ok:raise ValueError(msg)
def sha(p):return hashlib.file_digest(p.open('rb'),'sha256').hexdigest()
def h(s):return hashlib.sha256(s.encode()).hexdigest()
SUPPORT={'ModernShorts$Item','PaidVideos'}
HELPER='ShortsList278'
PINS={'b617940948c72e23ea14cc536ff1400ea914a8967e928397958d550eac236c90','0d214212bd22e1b742f231a51e52c61ccf0f087b45a50a1b83279712db07cddb'}
STUBS={
 'android/content/Context.java':"""package android.content;public class Context {public String saved="";public int mode;public int locale;public static java.util.List<String> events=new java.util.ArrayList<>();public static void ev(String s){events.add(s);} }""",
 'android/content/SharedPreferences.java':'package android.content;public interface SharedPreferences {String getString(String key,String fallback);}',
 'android/preference/PreferenceManager.java':"""package android.preference;import android.content.*;public class PreferenceManager {public static SharedPreferences getDefaultSharedPreferences(Context c){Context.ev("prefs");if(c==null||c.mode==1)throw new IllegalStateException();return (key,fallback)->{Context.ev("getString:"+key+":"+fallback);if(c.mode==2)throw new ClassCastException();return c.saved;};}}""",
 'android/util/Log.java':'package android.util;public class Log {public static int d(String tag,String text){android.content.Context.ev("log:"+tag+":"+text);return 0;}}',
 'android/view/View.java':"""package android.view;import android.content.Context;public class View {public final Context context;public Object tag;public int visibility; public View(Context c){context=c;}public Object getTag(){Context.ev("getTag");return tag;}public void setTag(Object t){Context.ev("setTag:"+t);tag=t;}public Context getContext(){Context.ev("context");return context;}public void setVisibility(int v){Context.ev("visibility:"+v);visibility=v;} }""",
 'android/view/ViewGroup.java':'package android.view;public class ViewGroup extends View {public ViewGroup(android.content.Context c){super(c);}}',
 'android/widget/LinearLayout.java':'package android.widget;public class LinearLayout extends android.view.ViewGroup {public LinearLayout(android.content.Context c){super(c);}}',
 'android/widget/TextView.java':"""package android.widget;import android.content.Context;public class TextView extends android.view.View {public CharSequence text;public float size;public int color;public TextView(Context c){super(c);Context.ev("text-new");if(c==null||c.mode==3)throw new IllegalArgumentException();}public void setText(CharSequence s){Context.ev("text:"+s);text=s;}public void setTextSize(float f){Context.ev("size:"+f);size=f;}public void setTextColor(int c){Context.ev("color:"+c);color=c;} }""",
 'android/widget/ImageView.java':'package android.widget;import android.content.Context;public class ImageView extends android.view.View {public android.graphics.drawable.Drawable drawable;public ImageView(Context c){super(c);}public void setImageDrawable(android.graphics.drawable.Drawable d){Context.ev("drawable:"+d);drawable=d;}}',
 'android/graphics/drawable/Drawable.java':'package android.graphics.drawable;public class Drawable {}',
 'android/graphics/drawable/GradientDrawable.java':'package android.graphics.drawable;import android.content.Context;public class GradientDrawable extends Drawable {public int color;public float radius;public GradientDrawable(){Context.ev("gradient-new");}public void setColor(int c){Context.ev("gradient-color:"+c);color=c;}public void setCornerRadius(float r){Context.ev("radius:"+r);radius=r;} }',
 'e/e/a/PanelUi.java':"""package e.e.a;import android.content.Context;public class PanelUi {public static int dp(Context c,int n){Context.ev("dp:"+n);if(c==null||c.mode==4)throw new IllegalStateException();return n*3;} public static String tr(Context c,String ja,String en,String zh){Context.ev("tr:"+ja+":"+en+":"+zh);if(c==null||c.mode==5)throw new IllegalStateException();return c.locale==0?ja:c.locale==1?en:zh;}}""",
 'e/e/a/ShortsCard274.java':'package e.e.a;public class ShortsCard274 {public static void counts(android.widget.TextView v,int a,int b,int c){android.content.Context.ev("counts:"+a+":"+b+":"+c);if(v==null)throw new IllegalStateException();v.setText(a+"/"+b+"/"+c);}}',
 'e/e/a/ThumbnailCorners.java':'package e.e.a;public class ThumbnailCorners {public static void apply(android.view.View v){android.content.Context.ev("corners");if(v.context.mode==6)throw new IllegalStateException();}}',
 'e/e/a/ShortImages.java':'package e.e.a;public class ShortImages {public static void load(String url,android.widget.ImageView v,android.widget.TextView t){android.content.Context.ev("load:"+url+":"+v.tag);if(v.context.mode==7)throw new IllegalStateException();}}'
}
def main():
    p=argparse.ArgumentParser()
    for name in ('baseline','candidate','cache','repo'):p.add_argument(name,type=Path)
    p.add_argument('--probe',action='store_true')
    p.add_argument('--manifest',type=Path);a=p.parse_args()
    base,cand,cache,repo=(getattr(a,n).resolve() for n in ('baseline','candidate','cache','repo'))
    need(sha(base) in PINS,'unreviewed baseline')
    need(not a.probe or sha(cand)=='968cd171868352b7d9cc44985306ad6666292f69cde211ae19fb9fec459121f6','unreviewed probe DEX')
    spec=importlib.util.spec_from_file_location('old_flow_oracle',repo/'porting/revisions/v2.7.3-dev.3/tests/verify_runtime_logic_parity.py')
    previous=importlib.util.module_from_spec(spec);spec.loader.exec_module(previous)
    selected,class_head,run=previous.selected,previous.class_head,previous.run
    manifest=json.loads((a.manifest or HERE.parent/'shorts-list.json').read_text())
    sys.path.insert(0,str(repo/'porting/tests'))
    from current_runtime_regression import test_inputs,CACHE_MANIFEST
    projector=test_inputs(cache,json.loads(CACHE_MANIFEST.read_text()))
    methods={typ[7:-1]:rows for typ,rows in manifest['methods'].items()}
    def extract(mpp,work,inventory):
        dex=work/'source.dex';out=work/'original';work.mkdir(parents=True)
        if mpp.suffix=='.dex':dex.write_bytes(mpp.read_bytes())
        else:
            with ZipFile(mpp) as z:
                need(z.testzip() is None and len(set(z.namelist()))==len(z.namelist()),'bad archive')
                dex.write_bytes(z.read('nicoid/helpers.mpe'))
        run('java','-Xmx240m','-cp',str(cache/'new/*'),'com.android.tools.smali.baksmali.Main','d','-a','28','-j','1','--classes',','.join('Le/e/a/'+n+';' for n in sorted(inventory)),dex,'-o',out)
        folder=out/'e/e/a';need({x.stem for x in folder.glob('*.smali')}==inventory,'extract inventory drift')
        return folder
    def project(inp,work,new,old_support=None):
        inventory=set(methods)|({HELPER} if new else set())
        actual=extract(inp,work/'raw',inventory|(set() if old_support else SUPPORT))
        support=old_support or actual
        reduced=work/'slice/e/e/a';reduced.mkdir(parents=True)
        oldpins={}
        for name,rows in methods.items():
            s=(actual/(name+'.smali')).read_text();b=selected(s,rows)
            need(all(h(v)==rows[k]['after' if new else 'before'] for k,v in b.items()),'actual leaf method hash drift')
            if name=='ShortsBrowser':
                # Retain actual forwarding/accessor bodies, not the unused UI constructor.
                b.update(selected(s,{'dp(Landroid/content/Context;I)I','label(Landroid/content/Context;Ljava/lang/String;Ljava/lang/String;Ljava/lang/String;)Ljava/lang/String;','prefs(Landroid/content/Context;)Landroid/content/SharedPreferences;',
                                     'access$400(Landroid/widget/TextView;Le/e/a/ModernShorts$Item;)V','access$500(Landroid/widget/ImageView;Le/e/a/ModernShorts$Item;)V'}))
                head=class_head(s,name);fields=[]
            else:
                # Only bind is under test. The real class/field ABI is retained;
                # a fixture-only constructor supplies the controlled View state.
                need(name=='ShortsBrowser$OrderRow','unexpected projection class')
                cl=next(l for l in s.splitlines() if l.startswith('.class '))
                su=next(l for l in s.splitlines() if l.startswith('.super '))
                need(su=='.super Landroid/widget/LinearLayout;','row super ABI drift')
                head=cl+'\n'+su
                fields=[l for l in s.splitlines() if l.startswith('.field ')]
                need(len(fields)==5,'row field ABI drift')
                b['fixture constructor']='.method constructor <init>(Landroid/content/Context;)V\n    .registers 2\n    invoke-direct {p0, p1}, Landroid/widget/LinearLayout;-><init>(Landroid/content/Context;)V\n    return-void\n.end method'
            (reduced/(name+'.smali')).write_text(head+'\n\n'+'\n'.join(fields)+'\n\n'+'\n\n'.join(b.values())+'\n')
        for name in SUPPORT:
            f=support/(name+'.smali');s=f.read_text();oldpins[name]=sha(f)
            if name=='ModernShorts$Item':(reduced/f.name).write_bytes(f.read_bytes());continue
            fields=[l for l in s.splitlines() if l.startswith('.field ')]
            wants={'<clinit>()V','id(Ljava/lang/String;)Ljava/lang/String;','required(Ljava/lang/String;)Z'}
            (reduced/f.name).write_text(class_head(s,name)+'\n'+'\n'.join(fields)+'\n\n'+'\n\n'.join(selected(s,wants).values())+'\n')
        if new:
            f=actual/(HELPER+'.smali');need(sha(f)==manifest['generated_sha256'],'new helper hash');(reduced/f.name).write_bytes(f.read_bytes())
        dex=work/'slice.dex';run('java','-Xmx220m','-cp',str(cache/'new/*'),'com.android.tools.smali.smali.Main','a','-a','26','-j','1',work/'slice','-o',dex)
        sys.path.insert(0,str(projector))
        from enjarify.parsedex import DexFile
        from enjarify.jvm import writeclass
        from enjarify.jvm.optimization import options
        jar=work/'projected.jar';classes=set()
        with ZipFile(jar,'w',ZIP_STORED) as z:
            for c in DexFile(dex.read_bytes()).classes:
                n=c.name.decode('ascii');c.parseData();z.writestr(n+'.class',writeclass.toClassFile(c,options.NONE));classes.add(n)
        need(classes=={'e/e/a/'+n for n in inventory|SUPPORT},'projected inventory')
        return jar,oldpins,support
    with tempfile.TemporaryDirectory(prefix='nre-shorts-flow-') as t:
        root=Path(t);old,op,support=project(base,root/'old',False)
        new,np,_=project(cand,root/'new',True,support if a.probe else None)
        need(op==np,'unchanged support owner drift')
        stub=root/'stubs';classes=root/'classes';classes.mkdir()
        for n,s in STUBS.items():
            path=stub/n;path.parent.mkdir(parents=True,exist_ok=True);path.write_text(s)
        api=cache/'deps/api28.jar'
        run('java','-Xmx190m','-jar',cache/'deps/ecj.jar','-8','-nowarn','-proc:none','-cp',api,'-d',classes,*stub.rglob('*.java'),HERE/'ShortsListParity.java')
        run('java','-Xmx240m','-cp',os.pathsep.join(map(str,(classes,api))),'ShortsListParity',old,new)
        print('Exact old/new real DEX Shorts list oracle',sha(base),sha(cand),'support owners',len(op),flush=True)
if __name__=='__main__':main()
