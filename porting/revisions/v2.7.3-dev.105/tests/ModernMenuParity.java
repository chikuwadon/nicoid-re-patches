import android.content.Intent;
import test.Boundary;
import java.io.File;
import java.lang.reflect.*;
import java.net.URL;
import java.net.URLClassLoader;
import java.util.*;

public final class ModernMenuParity {
    static final Class<?>[] TYPES={ArrayList.class,boolean.class,String.class,String.class,Intent.class,int.class};
    static Object run(String jar,String fixture,boolean direct,int fault,ArrayList<String> base,
                      boolean nil,boolean category,String title,String summary,Intent intent,int action)throws Exception{
        try(URLClassLoader loader=new URLClassLoader(new URL[]{new File(jar).toURI().toURL(),new File(fixture).toURI().toURL()},
                                                      ModernMenuParity.class.getClassLoader())){
            Class<?> type=Class.forName(direct?"e.e.a.ModernShortsMenu280":"e.e.a.ModernShorts",true,loader);
            Method m=type.getDeclaredMethod("addMenuRow",TYPES);m.setAccessible(true);
            ArrayList<String> rows=new ArrayList<>(base);Boundary.events.clear();Boundary.fault=fault;
            Object outcome="return";
            try{m.invoke(null,nil?null:rows,category,title,summary,intent,action);}
            catch(InvocationTargetException e){outcome=Arrays.asList("exception",e.getCause().getClass().getName());}
            return Arrays.asList(outcome,rows,new ArrayList<>(Boundary.events));
        }
    }
    public static void main(String[] args)throws Exception {
        int comparisons=0;String[] strings={null,"","動画","a\n\t","😀"};int[] actions={0,1,-1,Integer.MIN_VALUE,Integer.MAX_VALUE};
        for(int fixture=2;fixture<args.length;fixture++){
            for(int i=0;i<120;i++){
                String title=strings[i%strings.length],summary=strings[(i/strings.length)%strings.length];
                Intent intent=i%3==0?null:new Intent("intent"+i);
                int fault=i%3;boolean nil=i%7==0,category=i%2==0;int action=actions[(i/3)%actions.length];
                ArrayList<String> base=new ArrayList<>(Arrays.asList("existing",title));
                Object a=run(args[0],args[fixture],false,fault,base,nil,category,title,summary,intent,action);
                Object b=run(args[1],args[fixture],false,fault,base,nil,category,title,summary,intent,action);
                Object c=run(args[1],args[fixture],true,fault,base,nil,category,title,summary,intent,action);
                if(!a.equals(b)||!a.equals(c))throw new AssertionError("fixture "+fixture+" case "+i+" "+a+" != "+b+" != "+c);
                comparisons+=2;
            }
        }
        System.out.println("PASS actual old/bridge/direct reflective menu "+comparisons+" ordered behavior comparisons");
    }
}
