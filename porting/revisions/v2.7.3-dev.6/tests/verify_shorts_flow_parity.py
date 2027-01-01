"""Compare actual old and new five Shorts methods with explicit Android boundary doubles."""
import argparse,hashlib,importlib.util,json,os,sys,tempfile
from pathlib import Path
from zipfile import ZipFile,ZIP_STORED
HERE=Path(__file__).resolve().parent
def need(ok,msg):
    if not ok:raise ValueError(msg)
def sha(p):return hashlib.file_digest(p.open('rb'),'sha256').hexdigest()
def h(s):return hashlib.sha256(s.encode()).hexdigest()
SUPPORT={'ModernShorts$Item','ModernShorts$Feed','ModernShorts$State','PaidVideos'}
HELPER='ShortsFlow276'
PINS={'b617940948c72e23ea14cc536ff1400ea914a8967e928397958d550eac236c90','eb45129339b9415ae3bc75f149b01e056750645f4dae23b137fbb1d46a4efd37'}
STUBS={
 'android/content/Context.java':'package android.content; public class Context {}',
 'android/util/Log.java':'package android.util; public class Log {public static java.util.ArrayList<String> calls=new java.util.ArrayList<>(); public static void clear(){calls.clear();} public static int d(String t,String m){calls.add(t+":"+m);return 0;}}',
 'android/preference/Preference.java':'package android.preference; public class Preference {public static java.util.ArrayList<String> calls=new java.util.ArrayList<>(); public final String key; public Preference(String key){this.key=key;} public String getKey(){calls.add("key:"+key);return key;}}',
 'android/preference/PreferenceGroup.java':'package android.preference; public class PreferenceGroup extends Preference {public final java.util.ArrayList<Preference> children=new java.util.ArrayList<>(); public PreferenceGroup(String key){super(key);} public int getPreferenceCount(){calls.add("count:"+key);return children.size();} public Preference getPreference(int i){calls.add("child:"+i);return children.get(i);}}',
 'android/view/View.java':'package android.view; public class View { public int height;public float y;public java.util.ArrayList<String> calls=new java.util.ArrayList<>(); public int getHeight(){calls.add("height");return height;}public float getTranslationY(){calls.add("translation:"+Float.floatToIntBits(y));return y;}public void setTranslationY(float f){calls.add("set:"+Float.floatToIntBits(f));y=f;}public ViewPropertyAnimator animate(){calls.add("animate");return new ViewPropertyAnimator(this);} }',
 'android/view/ViewPropertyAnimator.java':'package android.view; public class ViewPropertyAnimator {public View v; public float y;ViewPropertyAnimator(View v){this.v=v;}public ViewPropertyAnimator translationY(float y){this.y=y;v.calls.add("target:"+Float.floatToIntBits(y));return this;}public ViewPropertyAnimator setDuration(long t){v.calls.add("duration:"+t);return this;}public void start(){v.calls.add("start");v.y=y;}}',
 'e/e/a/ContentFilter.java':'package e.e.a; import android.content.Context; public class ContentFilter {public static java.util.ArrayList<String> calls=new java.util.ArrayList<>();static int mode;public static void reset(int m){mode=m;calls.clear();}public static Rules rules(Context c){calls.add("rules");return new Rules();}public static class Rules {public boolean blocked(String t,String c){calls.add("blocked:"+t+":"+c);return mode==1&&t!=null&&t.startsWith("block")||mode==2&&c!=null&&c.startsWith("block");}}}'
}
def main():
    p=argparse.ArgumentParser()
    for name in ('baseline','candidate','cache','repo'):p.add_argument(name,type=Path)
    p.add_argument('--probe',action='store_true')
    p.add_argument('--manifest',type=Path);a=p.parse_args()
    base,cand,cache,repo=(getattr(a,n).resolve() for n in ('baseline','candidate','cache','repo'))
    need(sha(base) in PINS,'unreviewed baseline')
    need(not a.probe or sha(cand)=='082a69d23b210fd9b93d9caeb0efb47ff330930678a774b7bfcfce7f02b8acc4','unreviewed probe DEX')
    spec=importlib.util.spec_from_file_location('old_flow_oracle',repo/'porting/revisions/v2.7.3-dev.3/tests/verify_runtime_logic_parity.py')
    previous=importlib.util.module_from_spec(spec);spec.loader.exec_module(previous)
    selected,class_head,run=previous.selected,previous.class_head,previous.run
    manifest=json.loads((a.manifest or HERE.parent/'shorts-flow.json').read_text())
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
        list_helper='ShortsList278'
        if inp.suffix=='.dex':raw=inp.read_bytes()
        else:
            with ZipFile(inp) as z:raw=z.read('nicoid/helpers.mpe')
        successor=new and b'Le/e/a/ShortsList278;' in raw
        del raw
        if successor:inventory.add(list_helper)
        actual=extract(inp,work/'raw',inventory|(set() if old_support else SUPPORT))
        support=old_support or actual
        reduced=work/'slice/e/e/a';reduced.mkdir(parents=True)
        oldpins={}
        for name,rows in methods.items():
            s=(actual/(name+'.smali')).read_text();b=selected(s,rows)
            need(all(h(v)==rows[k]['after' if new else 'before'] for k,v in b.items()),'actual leaf method hash drift')
            if name=='ShortsBrowser':b.update(selected(s,{'filters(IIII)V'}))
            (reduced/(name+'.smali')).write_text(class_head(s,name)+'\n\n'+'\n\n'.join(b.values())+'\n')
        for name in SUPPORT:
            f=support/(name+'.smali');s=f.read_text();oldpins[name]=sha(f)
            if name in ('ModernShorts$Item','ModernShorts$Feed'):(reduced/f.name).write_bytes(f.read_bytes());continue
            if name=='ModernShorts$State':fields=['.field video:Landroid/view/View;'];wants={'<init>()V'}
            else:
                fields=[l for l in s.splitlines() if l.startswith('.field ')];wants={'<clinit>()V','id(Ljava/lang/String;)Ljava/lang/String;','required(Ljava/lang/String;)Z'}
            need(all(f in s.splitlines() for f in fields),'support field drift')
            (reduced/f.name).write_text(class_head(s,name)+'\n'+'\n'.join(fields)+'\n\n'+'\n\n'.join(selected(s,wants).values())+'\n')
        if new:
            f=actual/(HELPER+'.smali');need(sha(f)==manifest['generated_sha256'],'new helper hash');(reduced/f.name).write_bytes(f.read_bytes())
        if successor:
            spec=json.loads((repo/'porting/revisions/v2.7.3-dev.8/shorts-list.json').read_text())
            f=actual/(list_helper+'.smali');need(sha(f)==spec['generated_sha256'],'successor filters helper hash')
            bs=(actual/'ShortsBrowser.smali').read_text();bridge=selected(bs,{'filters(IIII)V'})['filters(IIII)V']
            need(bridge==spec['methods']['Le/e/a/ShortsBrowser;']['filters(IIII)V']['bridge'],'successor filter bridge')
            s=f.read_text();body=selected(s,{'filters(IIII)V'})['filters(IIII)V']
            (reduced/f.name).write_text(class_head(s,list_helper)+'\n\n'+body+'\n')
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
        run('java','-Xmx190m','-jar',cache/'deps/ecj.jar','-8','-nowarn','-proc:none','-cp',api,'-d',classes,*stub.rglob('*.java'),HERE/'ShortsFlowParity.java')
        run('java','-Xmx240m','-cp',os.pathsep.join(map(str,(classes,api))),'ShortsFlowParity',old,new)
        print('Exact old/new real DEX Shorts flow oracle',sha(base),sha(cand),'support owners',len(op),flush=True)
if __name__=='__main__':main()
