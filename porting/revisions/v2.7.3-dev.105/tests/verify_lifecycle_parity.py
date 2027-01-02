"""Independent JVM execution of real lifecycle DEX, with explicit boundary doubles."""
import argparse,hashlib,json,subprocess,sys,tempfile
from pathlib import Path
from zipfile import ZipFile,ZIP_STORED
T='Le/e/a/ModernShorts$2;'
def need(ok,msg):
    if not ok:raise ValueError(msg)
def sha(p):return hashlib.file_digest(p.open('rb'),'sha256').hexdigest()
def run(*x):subprocess.run(list(map(str,x)),check=True)
STUBS={
'test/Boundary.java':'''package test;import java.util.*;public class Boundary {
 public static int fault;public static List<Object> events=new ArrayList<>();public static void reset(int f){fault=f;events.clear();}
 public static void record(Object... x){events.add(Arrays.asList(x));}public static void fail(int code){if(fault==code)throw new IllegalStateException("fault");}}''',
'android/content/Context.java':'package android.content;public class Context {}',
'android/content/SharedPreferences.java':'package android.content;public interface SharedPreferences {boolean getBoolean(String k,boolean def);}',
'android/content/Intent.java':'''package android.content;import test.Boundary;public class Intent {
 public Intent putExtra(String k,String v){Boundary.record("extraS",k,v);return this;}
 public Intent putExtra(String k,boolean v){Boundary.record("extraZ",k,v);return this;}
 public Intent putExtra(String k,int v){Boundary.record("extraI",k,v);return this;}
 public Intent putExtra(String k,long v){Boundary.record("extraJ",k,v);return this;}}''',
'android/os/Bundle.java':'package android.os;public class Bundle {}',
'android/app/Application.java':'''package android.app;import android.os.Bundle;public class Application {
 public interface ActivityLifecycleCallbacks {void onActivityCreated(Activity a,Bundle b);void onActivityStarted(Activity a);
 void onActivityResumed(Activity a);void onActivityPaused(Activity a);void onActivityStopped(Activity a);
 void onActivitySaveInstanceState(Activity a,Bundle b);void onActivityDestroyed(Activity a);}}''',
'android/app/Activity.java':'''package android.app;import android.content.*;import android.view.*;import test.Boundary;
 public class Activity extends Context {public View content;public View findViewById(int id){Boundary.record("findContent",id);return content;}
 public void startActivity(Intent i){Boundary.record("start");Boundary.fail(3);}public void finish(){Boundary.record("finish");}
 public void overridePendingTransition(int a,int b){Boundary.record("transition",a,b);}}''',
'android/view/View.java':'''package android.view;import test.Boundary;public class View {
 public ViewTreeObserver observer=new ViewTreeObserver();public int visibility;
 public ViewTreeObserver getViewTreeObserver(){Boundary.record("observer");return observer;}
 public void setVisibility(int v){Boundary.record("visibility",v);visibility=v;}}''',
'android/view/ViewTreeObserver.java':'''package android.view;import test.Boundary;public class ViewTreeObserver {
 public interface OnGlobalLayoutListener{}public interface OnPreDrawListener{}public boolean alive;
 public boolean isAlive(){Boundary.record("alive",alive);return alive;}
 public void removeOnGlobalLayoutListener(OnGlobalLayoutListener x){Boundary.record("removeLayout");Boundary.fail(7);}
 public void removeOnPreDrawListener(OnPreDrawListener x){Boundary.record("removeDraw");}}''',
'android/widget/ListView.java':'package android.widget;public class ListView extends android.view.View {}',
'android/widget/ProgressBar.java':'package android.widget;public class ProgressBar extends android.view.View {}',
'e/e/a/ModernShorts.java':'''package e.e.a;import android.app.*;import android.content.*;import android.widget.*;import android.view.*;import java.util.*;import test.Boundary;
 public class ModernShorts {
 public static WeakHashMap<Activity,State> states=new WeakHashMap<>();
 public static WeakHashMap<Activity,Integer> generations=new WeakHashMap<>();
 public static WeakHashMap<Activity,Boolean> prior=new WeakHashMap<>();
 public static boolean preference;public static View menu;
 public static void reset(){states.clear();generations.clear();prior.clear();}
 public static class Item {public String id,title;public Item(String i,String t){id=i;title=t;}}
 public static class Feed {public String key;public ArrayList<Item> items=new ArrayList<>();}
 public static class State {public boolean home,dead,returnFromNormal,launching,homeVisible,busy;public Feed feed;
 public int index;public long returnPosition;public Runnable redraw,resumeRequest;public ProgressBar progress;
 public ViewTreeObserver.OnGlobalLayoutListener listener;public ViewTreeObserver.OnPreDrawListener controlsListener;}
 public static WeakHashMap access$1(){Boundary.record("states");return states;}
 public static void access$2(Feed f){Boundary.record("remember",f==null?null:f.key);Boundary.fail(2);}
 public static Intent access$3(Context c,String id){Boundary.record("player",id);return new Intent();}
 public static WeakHashMap access$4(){Boundary.record("generations");return generations;}
 public static void access$5(Activity a,int n){Boundary.record("monitor",n);Boundary.fail(4);}
 public static WeakHashMap access$6(){Boundary.record("prior");return prior;}
 public static SharedPreferences access$7(Context c){Boundary.record("prefs");return (k,d)->{Boundary.record("getBoolean",k,d);return preference;};}
 public static View access$8(Activity a,String name){Boundary.record("find",name);return menu;}
 public static void access$9(Exception e){Boundary.record("log",e.getClass().getName());}
 public static void access$10(State s){Boundary.record("cancelRequest");s.busy=false;Boundary.fail(6);}
 public static void cancelPrefetch277(State s){Boundary.record("cancelPrefetch");Boundary.fail(5);}
 }''',
'e/e/a/NicoliveEntry.java':'package e.e.a;public class NicoliveEntry {public static void refreshMenu(android.app.Activity a){test.Boundary.record("nicoMenu");test.Boundary.fail(1);}}',
'e/e/a/ShortImages.java':'package e.e.a;public class ShortImages {public static void resume(android.app.Activity a){test.Boundary.record("imagesResume");}public static void cancel(android.app.Activity a){test.Boundary.record("imagesCancel");}}',
'com/sauzask/nicoid/NicoidTopActivity.java':'package com.sauzask.nicoid;public class NicoidTopActivity {public static void a(android.content.Context c,android.widget.ListView v){test.Boundary.record("stockMenu");test.Boundary.fail(5);}}',
}
def main():
    p=argparse.ArgumentParser()
    for k in ('baseline','generated','cache','repo'):p.add_argument(k,type=Path)
    p.add_argument('--manifest',type=Path,default=Path(__file__).resolve().parent.parent/'modern-lifecycle.json');a=p.parse_args()
    cache=a.cache.resolve();repo=a.repo.resolve();manifest=json.loads(a.manifest.read_text())
    row=manifest['definitions'][T]
    need(sha(a.baseline)==manifest['public_parent']['sha256'],'baseline public parent only')
    need(sha(a.generated)==row['generated_sha256'],'actual generated lifecycle SHA required')
    sys.path.insert(0,str(repo/'porting/tests'))
    from current_runtime_regression import test_inputs,CACHE_MANIFEST
    projector=test_inputs(cache,json.loads(CACHE_MANIFEST.read_text()))
    sys.path.insert(0,str(projector))
    from enjarify.parsedex import DexFile
    from enjarify.jvm import writeclass
    from enjarify.jvm.optimization import options
    cp=str(cache/'new/*');api=cache/'deps/api28.jar'
    with tempfile.TemporaryDirectory(prefix='nre-lifecycle-parity-') as t:
        root=Path(t);raw=root/'base.dex'
        with ZipFile(a.baseline) as z:need(z.testzip() is None,'bad MPP');raw.write_bytes(z.read('nicoid/helpers.mpe'))
        oldroot=root/'old'
        run('java','-Xmx200m','-cp',cp,'com.android.tools.smali.baksmali.Main','d','-a','26','-j','1','--classes',T,raw,'-o',oldroot)
        old=oldroot/'e/e/a/ModernShorts$2.smali';need(sha(old)==row['sha256'],'actual original lifecycle drift')
        def project(smali,name):
            d=root/name;d.mkdir();f=d/'ModernShorts$2.smali';f.write_bytes(smali.read_bytes())
            dex=root/(name+'.dex');run('java','-Xmx220m','-cp',cp,'com.android.tools.smali.smali.Main','a','-a','26','-j','1',d,'-o',dex)
            jar=root/(name+'.jar');classes=set()
            with ZipFile(jar,'w',ZIP_STORED) as z:
                for c in DexFile(dex.read_bytes()).classes:
                    n=c.name.decode('ascii');c.parseData();z.writestr(n+'.class',writeclass.toClassFile(c,options.NONE));classes.add(n)
            need(classes=={'e/e/a/ModernShorts$2'},'unexpected lifecycle projection inventory')
            return jar
        jars=[project(old,'oldslice'),project(a.generated,'newslice')]
        classes=root/'classes';classes.mkdir();stub=root/'stubs'
        for n,s in STUBS.items():
            f=stub/n;f.parent.mkdir(parents=True,exist_ok=True);f.write_text(s)
        run('java','-Xmx190m','-jar',cache/'deps/ecj.jar','-8','-nowarn','-proc:none','-cp',api,'-d',classes,*stub.rglob('*.java'),Path(__file__).with_name('LifecycleParity.java'))
        run('java','-Xmx240m','-cp',classes,'LifecycleParity',*jars)
    print('Actual lifecycle DEX projections; simulated Android/app boundary, not device',flush=True)
if __name__=='__main__':main()
