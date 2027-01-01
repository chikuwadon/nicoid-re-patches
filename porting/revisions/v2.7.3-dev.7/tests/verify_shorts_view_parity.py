"""Compare actual old and new five Shorts view methods with explicit Android boundary doubles."""
import argparse,hashlib,importlib.util,json,os,sys,tempfile
from pathlib import Path
from zipfile import ZipFile,ZIP_STORED
HERE=Path(__file__).resolve().parent
def need(ok,msg):
    if not ok:raise ValueError(msg)
def sha(p):return hashlib.file_digest(p.open('rb'),'sha256').hexdigest()
def h(s):return hashlib.sha256(s.encode()).hexdigest()
SUPPORT={'ModernShorts$State','ModernShorts$Home'}
HELPER='ShortsViewLogic277'
PINS={'b617940948c72e23ea14cc536ff1400ea914a8967e928397958d550eac236c90','bdad1e6bd745890719d4314d476940040ef2b5c0f35ed1856ac5480205817f9f'}
STUBS={
 'android/content/Context.java':"""package android.content; import android.content.res.Resources;
 public class Context {public Resources resources=new Resources(); public Resources.Theme theme=new Resources.Theme(); public int fault;public static java.util.List<String> events=new java.util.ArrayList<>();
 public Resources getResources(){events.add("resources");if(fault==1)throw new IllegalStateException();return resources;}public Resources.Theme getTheme(){events.add("theme");if(fault==2)throw new IllegalStateException();return theme;} }""",
 'android/app/Activity.java':'package android.app; public class Activity extends android.content.Context {}',
 'android/util/TypedValue.java':'package android.util;public class TypedValue {public int resourceId,data;public TypedValue(){android.content.Context.events.add("value");}}',
 'android/util/DisplayMetrics.java':'package android.util;public class DisplayMetrics {public float density;}',
 'android/content/res/Resources.java':"""package android.content.res;import android.content.Context;import android.util.*;
 public class Resources {public DisplayMetrics metrics=new DisplayMetrics();public int fault,color;public DisplayMetrics getDisplayMetrics(){Context.events.add("metrics");if(fault==1)throw new IllegalStateException();return metrics;}public ColorStateList getColorStateList(int id){Context.events.add("colors:"+id);if(fault==2)throw new IllegalStateException();return fault==3?null:new ColorStateList(color,fault==4);}
 public static class Theme {public int resource,data;public boolean found,fail;public boolean resolveAttribute(int attr,TypedValue v,boolean resolve){Context.events.add("resolve:"+attr+":"+resolve);if(fail)throw new IllegalStateException();v.resourceId=resource;v.data=data;return found;}}}""",
 'android/content/res/ColorStateList.java':'package android.content.res;public class ColorStateList {int c;boolean fail;ColorStateList(int c,boolean f){this.c=c;fail=f;}public int getDefaultColor(){android.content.Context.events.add("default");if(fail)throw new IllegalStateException();return c;}}',
 'android/os/SystemClock.java':'package android.os; public class SystemClock {public static long now;public static long elapsedRealtime(){android.content.Context.events.add("clock");return now;}}',
 'android/os/Looper.java':'package android.os; public class Looper {public static Looper getMainLooper(){return new Looper();}}',
 'android/os/Handler.java':'package android.os; public class Handler {public Handler(Looper l){}}',
 'android/view/View.java':'package android.view; public class View {}',
 'android/graphics/PorterDuff.java':'package android.graphics; public class PorterDuff {public enum Mode {SRC_IN}}',
 'android/graphics/drawable/Drawable.java':"""package android.graphics.drawable;public class Drawable {public int fault,color;public Drawable mutated;
 public Drawable mutate(){android.content.Context.events.add("mutate");if(fault==1)throw new IllegalStateException();return mutated==null?this:mutated;} public void setColorFilter(int color,android.graphics.PorterDuff.Mode mode){android.content.Context.events.add("filter:"+color+":"+mode);if(fault==2)throw new IllegalStateException();this.color=color;}}""",
 'android/widget/ProgressBar.java':'package android.widget;public class ProgressBar {public android.graphics.drawable.Drawable drawable;public android.graphics.drawable.Drawable getIndeterminateDrawable(){android.content.Context.events.add("drawable");return drawable;}}'
}
def main():
    p=argparse.ArgumentParser()
    for name in ('baseline','candidate','cache','repo'):p.add_argument(name,type=Path)
    p.add_argument('--probe',action='store_true')
    p.add_argument('--manifest',type=Path);a=p.parse_args()
    base,cand,cache,repo=(getattr(a,n).resolve() for n in ('baseline','candidate','cache','repo'))
    need(sha(base) in PINS,'unreviewed baseline')
    need(not a.probe or sha(cand)=='2c1dd81c44fc3b4bf20f8c111c830ecfb05472dedd4ab140791ebeb38536f0f6','unreviewed probe DEX')
    spec=importlib.util.spec_from_file_location('old_flow_oracle',repo/'porting/revisions/v2.7.3-dev.3/tests/verify_runtime_logic_parity.py')
    previous=importlib.util.module_from_spec(spec);spec.loader.exec_module(previous)
    selected,class_head,run=previous.selected,previous.class_head,previous.run
    manifest=json.loads((a.manifest or HERE.parent/'shorts-view-logic.json').read_text())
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
            if name=='ModernShorts':b.update(selected(s,{'<clinit>()V'}))
            fields=[l for l in s.splitlines() if l.startswith('.field ')]
            (reduced/(name+'.smali')).write_text(class_head(s,name)+'\n\n'+'\n'.join(fields)+'\n\n'+'\n\n'.join(b.values())+'\n')
        for name in SUPPORT:
            f=support/(name+'.smali');s=f.read_text();oldpins[name]=sha(f)
            fields=['.field video:Landroid/view/View;','.field dead:Z','.field normalPresentation:Z'] if name.endswith('$State') else ['.field prefetchDeadline:J']
            wants={'<init>()V'}
            need(all(f in s.splitlines() for f in fields),'support field drift')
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
        run('java','-Xmx190m','-jar',cache/'deps/ecj.jar','-8','-nowarn','-proc:none','-cp',api,'-d',classes,*stub.rglob('*.java'),HERE/'ShortsViewParity.java')
        run('java','-Xmx240m','-cp',os.pathsep.join(map(str,(classes,api))),'ShortsViewParity',old,new)
        print('Exact old/new real DEX Shorts view oracle',sha(base),sha(cand),'support owners',len(op),flush=True)
if __name__=='__main__':main()
