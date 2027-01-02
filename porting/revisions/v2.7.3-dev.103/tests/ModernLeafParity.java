import android.app.Activity;
import android.content.Context;
import android.content.SharedPreferences;
import android.preference.PreferenceManager;
import android.util.Log;
import android.view.View;
import java.io.File;
import java.lang.reflect.*;
import java.net.URL;
import java.net.URLClassLoader;
import java.util.*;

public final class ModernLeafParity {
    static final List<String> TITLES=Arrays.asList("アプリを再起動","デバッグログを共有","その他","ショート","残す","",null);
    static int comparisons;
    static class BaseRow {private final String inherited; BaseRow(String s){inherited=s;}}
    static class Row extends BaseRow {private final String name; Row(String a,String b){super(a);name=b;} }
    static class FaultMap extends HashMap<String,Object> {public Object get(Object k){throw new IllegalStateException("map fault");}}
    public static class Refresh extends View {
        boolean value; int mode;
        public boolean isRefreshing(){Context.events.add("getter");if(mode==1)throw new IllegalStateException();return value;}
        public void setRefreshing(boolean v){Context.events.add("setter:"+v);if(mode==2)throw new IllegalStateException();value=v;}
    }
    public static class ObjectRefresh extends View {public Object isRefreshing(){Context.events.add("objectGetter");return "wrong";}}
    public static class NullRefresh extends View {public Boolean isRefreshing(){Context.events.add("nullGetter");return null;}}
    public static class WrongSetter extends View {public void setRefreshing(Boolean v){Context.events.add("wrongSetter");}}
    static class Side implements AutoCloseable {
        URLClassLoader loader;Class<?> type,helper;
        Side(String p,boolean newSide)throws Exception{
            loader=new URLClassLoader(new URL[]{new File(p).toURI().toURL()}, ModernLeafParity.class.getClassLoader());
            type=Class.forName("e.e.a.ModernShorts",true,loader);
            helper=newSide?Class.forName("e.e.a.ModernShortsLogic279",true,loader):null;
        }
        Object call(boolean direct,String method,Class<?>[] args,Object... values)throws Exception{
            Method m=(direct?helper:type).getDeclaredMethod(method,args);m.setAccessible(true);
            try{return m.invoke(null,values);}
            catch(InvocationTargetException e){return Arrays.asList("exception",e.getCause().getClass().getName());}
        }
        public void close()throws Exception{loader.close();}
    }
    interface Case {Object run(Side s,boolean direct)throws Exception;}
    static void check(Side old,Side next,Case c,String label)throws Exception{
        Object a=c.run(old,false),b=c.run(next,false),d=c.run(next,true);
        if(!Objects.equals(a,b)||!Objects.equals(a,d))throw new AssertionError(label+": "+a+" != "+b+" != "+d);
        comparisons+=2;
    }
    static HashMap<String,Object> map(String s){HashMap<String,Object> m=new HashMap<>();m.put("title",s);return m;}
    static Object row(int i){
        String s=TITLES.get(i%TITLES.size());
        switch((i/TITLES.size())%6){
            case 0:return map(s);case 1:return new Row(s,"unrelated");case 2:return new Row("unrelated",s);
            case 3:return new HashMap<>();case 4:return new FaultMap();default:return null;
        }
    }
    static Object result(Object x,Object... extra){return Arrays.asList(x,new ArrayList<>(Context.events),Arrays.asList(extra));}
    public static void main(String[]args)throws Exception{
        try(Side old=new Side(args[0],false);Side next=new Side(args[1],true)){
            Class<?>[] objStr={Object.class,String.class};
            for(int i=0;i<42;i++)for(String title:TITLES){
                final int r=i;check(old,next,(s,d)->s.call(d,"hasTitle",objStr,row(r),title),"hasTitle");
            }
            Random random=new Random(279);
            for(int i=0;i<2000;i++){
                int[] ids=new int[random.nextInt(24)];
                for(int k=0;k<ids.length;k++)ids[k]=random.nextInt(42);
                check(old,next,(s,d)->{
                    ArrayList<Object> values=new ArrayList<>(),original=new ArrayList<>();
                    for(int id:ids)values.add(row(id));original.addAll(values);
                    Object ret=s.call(d,"removeMovedMenuRows",new Class<?>[]{ArrayList.class},values);
                    List<Integer> remaining=new ArrayList<>();
                    for(Object v:values){int index=-1;for(int j=0;j<original.size();j++)if(v==original.get(j)){index=j;break;}remaining.add(index);}
                    return Arrays.asList(ret,remaining);
                },"menu filter including partial mutation");
            }
            for(int mode=0;mode<8;mode++)for(boolean value:new boolean[]{false,true}){
                final int m=mode;check(old,next,(s,d)->{
                    View v;Refresh r=new Refresh();r.value=value;r.mode=m;
                    switch(m){case 3:v=null;break;case 4:v=new View();break;case 5:v=new ObjectRefresh();break;case 6:v=new NullRefresh();break;case 7:v=new WrongSetter();break;default:v=r;}
                    Context.events.clear();
                    Object a=s.call(d,"isRefreshing",new Class<?>[]{View.class},v);
                    Object b=s.call(d,"setRefreshing",new Class<?>[]{View.class,boolean.class},v,!value);
                    Object c=s.call(d,"isRefreshing",new Class<?>[]{View.class},v);
                    return result(a,b,c,r.value);
                },"refresh reflection");
            }
            for(int mode=0;mode<8;mode++)for(String name:new String[]{"id-name","other",null}){
                final int m=mode;check(old,next,(s,d)->{
                    Activity a=new Activity();a.mode=m;Context.events.clear();
                    Object ret=s.call(d,"find",new Class<?>[]{Activity.class,String.class},m==7?null:a,name);
                    return result(ret==a.result?"same-view":ret);
                },"resource lookup");
            }
            for(boolean nil:new boolean[]{true,false})check(old,next,(s,d)->{
                Context.events.clear();Object ret=s.call(d,"prefs",new Class<?>[]{Context.class},nil?null:new Context());
                return result(ret==PreferenceManager.value?"same-prefs":ret);
            },"prefs");
            for(Exception e:new Exception[]{null,new IllegalArgumentException(),new Exception(),new RuntimeException()})
                check(old,next,(s,d)->{Context.events.clear();return result(s.call(d,"log",new Class<?>[]{Exception.class},e));},"log");
        }
        System.out.println("PASS actual old/bridge/direct JVM projection: "+comparisons+" ordered behavior comparisons");
    }
}
