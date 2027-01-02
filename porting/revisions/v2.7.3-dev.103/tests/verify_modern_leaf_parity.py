"""Run exact DEX methods, projected to JVM bytecode, against Android boundary doubles."""
import argparse,hashlib,json,os,re,subprocess,sys,tempfile
from pathlib import Path
from zipfile import ZipFile,ZIP_STORED
def need(ok,msg):
    if not ok:raise ValueError(msg)
def sha(p):return hashlib.file_digest(p.open('rb'),'sha256').hexdigest()
def h(s):return hashlib.sha256(s.encode()).hexdigest()
M=re.compile(r'(?ms)^\.method [^\n]+\n.*?^\.end method$')
OWNER='ModernShorts';HELPER='ModernShortsLogic279'
T='Le/e/a/ModernShorts;'
STUBS={
 'android/content/Context.java':'''package android.content;public class Context {public static final java.util.List<String> events=new java.util.ArrayList<>();}''',
 'android/content/SharedPreferences.java':'''package android.content;public interface SharedPreferences {}''',
 'android/content/res/Resources.java':'''package android.content.res;import android.content.Context;public class Resources {public int mode;
 public int getIdentifier(String name,String type,String pkg){Context.events.add("id:"+name+":"+type+":"+pkg);if(mode==3)throw new IllegalStateException();return name==null?0:name.hashCode();}}''',
 'android/view/View.java':'''package android.view;public class View {public View(){}}''',
 'android/app/Activity.java':'''package android.app;import android.content.Context;import android.content.res.Resources;import android.view.View;
 public class Activity extends Context {public int mode;public final View result=new View();Resources resources=new Resources();
 public Resources getResources(){events.add("resources");if(mode==1)throw new IllegalStateException();if(mode==5)return null;resources.mode=mode;return resources;}
 public String getPackageName(){events.add("package");if(mode==2)throw new IllegalStateException();return "test";}
 public View findViewById(int id){events.add("view:"+id);if(mode==4)throw new IllegalStateException();return mode==6?null:result;}}''',
 'android/preference/PreferenceManager.java':'''package android.preference;import android.content.*;public class PreferenceManager {
 public static final SharedPreferences value=new SharedPreferences(){};public static SharedPreferences getDefaultSharedPreferences(Context c){Context.events.add("prefs:"+(c==null));return value;}}''',
 'android/util/Log.java':'''package android.util;public class Log {public static int w(String t,String m){android.content.Context.events.add("log:"+t+":"+m);return 3;}}''',
}
def run(*x):subprocess.run(list(map(str,x)),check=True)
def main():
    ap=argparse.ArgumentParser()
    ap.add_argument('baseline',type=Path);ap.add_argument('candidate',type=Path);ap.add_argument('cache',type=Path);ap.add_argument('repo',type=Path)
    ap.add_argument('--manifest',type=Path,default=Path(__file__).resolve().parent.parent/'modern-logic.json');ap.add_argument('--probe',action='store_true')
    a=ap.parse_args();cache=a.cache.resolve();repo=a.repo.resolve();manifest=json.loads(a.manifest.read_text())
    sys.path.insert(0,str(repo/'porting/tests'))
    from current_runtime_regression import test_inputs,CACHE_MANIFEST
    projector=test_inputs(cache,json.loads(CACHE_MANIFEST.read_text()))
    sys.path.insert(0,str(projector))
    from enjarify.parsedex import DexFile
    from enjarify.jvm import writeclass
    from enjarify.jvm.optimization import options
    need(sha(a.baseline) in (manifest['accepted_candidate'],manifest['public_parent']['sha256']),'unreviewed real baseline MPP')
    cp=str(cache/'new/*')
    def extract(mpp,d,types):
        d.mkdir();raw=d/'helper.dex'
        with ZipFile(mpp) as z:
            need(z.testzip() is None and len(set(z.namelist()))==len(z.namelist()),'invalid MPP')
            raw.write_bytes(z.read('nicoid/helpers.mpe'))
        run('java','-Xmx220m','-cp',cp,'com.android.tools.smali.baksmali.Main','d','-a','26','-j','1','--classes',','.join('Le/e/a/'+n+';' for n in types),raw,'-o',d/'decoded')
        return d/'decoded/e/e/a'
    def project(inp,work,new):
        inventory=[OWNER,HELPER] if new else [OWNER];work.mkdir()
        actual=inp if a.probe and new else extract(inp,work/'raw',inventory)
        old=actual/(OWNER+'.smali');text=old.read_text()
        blocks={m.splitlines()[0].split()[-1]:m for m in M.findall(text)}
        chosen=[];rows=manifest['methods'][T]
        for sig,row in rows.items():
            body=blocks[sig];need(h(body)==row['after' if new else 'before'],'live method hash drift '+sig);chosen.append(body)
        reduced=work/'slice/e/e/a';reduced.mkdir(parents=True)
        head=[l for l in text.splitlines() if l.startswith(('.class ','.super '))]
        need(len(head)==2 and head[0].endswith(' '+T) and head[1]=='.super Ljava/lang/Object;','class boundary')
        (reduced/old.name).write_text('\n'.join(head)+'\n\n'+'\n\n'.join(chosen)+'\n')
        if new:
            f=actual/(HELPER+'.smali');need(sha(f)==manifest['generated_sha256'],'generated leaf hash drift')
            (reduced/f.name).write_bytes(f.read_bytes())
        dex=work/'slice.dex';run('java','-Xmx220m','-cp',cp,'com.android.tools.smali.smali.Main','a','-a','26','-j','1',work/'slice','-o',dex)
        jar=work/'projected.jar';classes=set()
        with ZipFile(jar,'w',ZIP_STORED) as z:
            for c in DexFile(dex.read_bytes()).classes:
                name=c.name.decode('ascii');c.parseData();z.writestr(name+'.class',writeclass.toClassFile(c,options.NONE));classes.add(name)
        need(classes=={'e/e/a/'+n for n in inventory},'projection inventory drift')
        return jar
    with tempfile.TemporaryDirectory(prefix='nre-modern-leaves-') as t:
        root=Path(t);old=project(a.baseline,root/'old',False);new=project(a.candidate,root/'new',True)
        stub=root/'stubs';classes=root/'classes';classes.mkdir()
        for n,s in STUBS.items():
            p=stub/n;p.parent.mkdir(parents=True,exist_ok=True);p.write_text(s)
        api=cache/'deps/api28.jar';source=Path(__file__).with_name('ModernLeafParity.java')
        run('java','-Xmx190m','-jar',cache/'deps/ecj.jar','-8','-nowarn','-proc:none','-cp',api,'-d',classes,*stub.rglob('*.java'),source)
        run('java','-Xmx240m','-cp',os.pathsep.join(map(str,(classes,api))),'ModernLeafParity',old,new)
    print('Oracle: exact original leaf method bodies and exact generated DEX helper + bridges; JVM boundary doubles, not physical Android',flush=True)
if __name__=='__main__':main()
