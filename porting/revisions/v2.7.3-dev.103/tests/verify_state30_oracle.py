"""Compare old real State30 DEX and actual D8 Java owner through reflection."""
from pathlib import Path
import hashlib,json,subprocess,sys
from collections import Counter
import argparse,tempfile
ap=argparse.ArgumentParser()
for n in ('base','generated','cache','repo'):ap.add_argument(n,type=Path)
a=ap.parse_args();base=a.base.resolve();gen=a.generated.resolve();cache=a.cache.resolve()
sys.path.insert(0,str(a.repo.resolve()/'porting/tests'))
from current_runtime_regression import test_inputs,CACHE_MANIFEST
enjar=test_inputs(cache,json.loads(CACHE_MANIFEST.read_text()))
sys.path.insert(0,str(enjar))
from enjarify.parsedex import DexFile
from enjarify.jvm.writeclass import toClassFile
from enjarify.jvm.optimization import options
with tempfile.TemporaryDirectory(prefix='state30-proof-') as t:
    out=Path(t)
    for name,f in [('old',base),('generated',gen)]:
        dest=out/name/'e/e/a';dest.mkdir(parents=True,exist_ok=True)
        types=[cls for cls in DexFile(f.read_bytes()).classes if cls.name==b'e/e/a/SelectionD4$State30']
        assert len(types)==1
        (dest/'SelectionD4$State30.class').write_bytes(toClassFile(types[0],options.NONE))
    H='''import android.view.View;
    import java.lang.reflect.*;
    public class Harness {
     static Class<?> c;static Method get,set;static Field gf,sf;
     static Object call(Method m,Object... a) {
      try {return m.invoke(null,a);} catch(InvocationTargetException e) {return "THROW:"+e.getCause().getClass().getName();}
      catch(Throwable t) {return "HARNESS:"+t.getClass().getName();}
     }
     static Object state(View v){return v==null?"<NULL>":v.state;}
     static String desc(Object o){return o instanceof Method ? ((Method)o).getName():String.valueOf(o);}
     public static void main(String[] args)throws Exception {
      c=Class.forName("e.e.a.SelectionD4$State30");
      get=c.getDeclaredMethod("get",View.class);set=c.getDeclaredMethod("set",View.class,CharSequence.class);
      gf=c.getDeclaredField("get");sf=c.getDeclaredField("set");get.setAccessible(true);set.setAccessible(true);gf.setAccessible(true);sf.setAccessible(true);
      Object originalGet=gf.get(null),originalSet=sf.get(null);
      System.out.println("init="+desc(originalGet)+"/"+desc(originalSet));
      for(int i=0;i<53;i++) {
       View v=new View();v.state=(i%4==0?null:"init:"+i);v.fail=(i%5==0);
       CharSequence value=(i%3==0?null:(i%3==1?"new:"+i:new StringBuilder("builder:"+i)));
       Object prior=call(get,v);
       Object st=call(set,v,value);
       Object after=call(get,v);
       Object nullGet=call(get,(Object)null);
       Object nullSet=call(set,null,value);
       System.out.println(i+":"+prior+":"+st+":"+after+":"+nullGet+":"+nullSet+":"+state(v)+":"+v.calls);
      }
      // The production fields are written in clinit only. Reflective test
      // injection exercises null/other legal & invalid Method objects as an
      // extra independent edge test, but never races class initialization.
      View v=new View();v.state="x";
      for(String n:new String[]{"readOther","readNumber","throwOther","wrongArg","staticRead"}) {
       gf.set(null,View.class.getMethod(n,n.equals("wrongArg")?new Class[]{String.class}:new Class[0]));
       System.out.println("getter "+n+":"+call(get,v)+":"+call(get,(Object)null));
      }
      for(String n:new String[]{"writeOther","throwWrite","wrongWrite","staticWrite"}) {
       sf.set(null,View.class.getMethod(n,n.equals("wrongWrite")?new Class[]{Integer.class}:new Class[]{CharSequence.class}));
       System.out.println("setter "+n+":"+call(set,v,"x")+":"+call(set,v,null)+":"+call(set,null,"x")+":"+state(v));
      }
      gf.set(null,null);sf.set(null,null);System.out.println("disabled:"+call(get,v)+":"+call(set,v,"x")+":"+state(v));
     }
    }
    '''
    common='''package android.view;
    public class View {
     public CharSequence state="default";public boolean fail;public int calls;
     public CharSequence readOther(){calls++;return state;}
     public Integer readNumber(){calls++;return 42;}
     public CharSequence throwOther(){calls++;throw new IllegalStateException();}
     public String wrongArg(String s){calls++;return s;}
     public static String staticRead(){return "static";}
     public void writeOther(CharSequence s){calls++;state=s;}
     public void throwWrite(CharSequence s){calls++;throw new IllegalStateException();}
     public void wrongWrite(Integer i){calls++;}
     public static void staticWrite(CharSequence s){}
    '''
    getter='public CharSequence getStateDescription(){calls++;if(fail)throw new IllegalStateException();return state;}'
    setter='public void setStateDescription(CharSequence s){calls++;if(fail)throw new IllegalStateException();state=s;}'
    variants={
     'api_pre30': '',
     'api30_both': getter+setter,
     'getter_only':getter,
     'setter_only':setter,
     'wrong_return':'public Integer getStateDescription(){calls++;return 9;}'+setter,
     'private_get':getter.replace('public CharSequence','private CharSequence')+setter,
     'wrong_parameter':getter+setter.replace('CharSequence s','String s'),
     'static':'public static CharSequence getStateDescription(){return "static";}public static void setStateDescription(CharSequence s){}'
    }
    counts={}
    for name,extra in variants.items():
     work=out/name;src=work/'android/view';src.mkdir(parents=True,exist_ok=True)
     (src/'View.java').write_text(common+extra+'\n}\n')
     (work/'Harness.java').write_text(H)
     dest=work/'classes';dest.mkdir(exist_ok=True)
     subprocess.run(['java','-Xmx180m','-jar',str(cache/'deps/ecj.jar'),'-8','-nowarn','-proc:none','-d',str(dest),str(src/'View.java'),str(work/'Harness.java')],check=True,stdout=subprocess.DEVNULL)
     outs=[]
     for impl in ('old','generated'):
      text=subprocess.check_output(['java','-Xmx160m','-Xverify:all','-cp',str(dest)+':'+str(out/impl),'Harness'],text=True)
      outs.append(text);(work/(impl+'.txt')).write_text(text)
     assert outs[0]==outs[1],name
     assert 'HARNESS:' not in outs[0]
     counts[name]=len(outs[0].splitlines())
    result={'old_dex_sha256':hashlib.sha256(base.read_bytes()).hexdigest(),'generated_dex_sha256':hashlib.sha256(gen.read_bytes()).hexdigest(),'variants':counts,'rows':sum(counts.values()),'status':'PASS'}
    (out/'result.json').write_text(json.dumps(result,indent=2)+'\n')
    print('PASS actual old/generated reflection State30',result)
