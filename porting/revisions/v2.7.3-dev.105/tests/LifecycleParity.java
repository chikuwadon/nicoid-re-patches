import android.app.Activity;
import android.os.Bundle;
import android.view.*;
import android.widget.*;
import e.e.a.ModernShorts;
import test.Boundary;
import java.io.File;
import java.net.*;
import java.lang.reflect.*;
import java.util.*;

public final class LifecycleParity {
    static class Side implements AutoCloseable {
        URLClassLoader loader;Class<?> type;
        Side(String path)throws Exception{
            loader=new URLClassLoader(new URL[]{new File(path).toURI().toURL()},LifecycleParity.class.getClassLoader());
            type=Class.forName("e.e.a.ModernShorts$2",true,loader);
        }
        Object call(String method, Activity a)throws Exception{
            Constructor<?> c=type.getDeclaredConstructor();c.setAccessible(true);Object receiver=c.newInstance();
            boolean bundle=method.equals("onActivityCreated")||method.equals("onActivitySaveInstanceState");
            Method m=type.getDeclaredMethod(method,bundle?new Class[]{Activity.class,Bundle.class}:new Class[]{Activity.class});
            m.setAccessible(true);
            try{if(bundle)m.invoke(receiver,a,new Bundle());else m.invoke(receiver,a);return "return";}
            catch(InvocationTargetException e){return e.getCause().getClass().getName();}
        }
        public void close()throws Exception{loader.close();}
    }
    static Object exercise(Side side,String method,int mask,int index,int gen,long resume,int fault)throws Exception {
        Boundary.reset(fault);ModernShorts.reset();
        Activity a=new Activity();ModernShorts.State st=new ModernShorts.State();
        st.home=(mask&1)!=0;st.dead=(mask&2)!=0;st.returnFromNormal=(mask&4)!=0;
        st.launching=(mask&8)!=0;st.homeVisible=(mask&16)!=0;st.busy=(mask&32)!=0;
        if((mask&64)!=0)st.redraw=()->Boundary.record("redraw");
        if((mask&128)!=0)st.resumeRequest=()->Boundary.record("resumeRequest");
        st.progress=(mask&256)!=0?new ProgressBar():null;
        st.listener=(mask&512)!=0?new ViewTreeObserver.OnGlobalLayoutListener(){}:null;
        st.controlsListener=(mask&1024)!=0?new ViewTreeObserver.OnPreDrawListener(){}:null;
        st.feed=(mask&2048)!=0?null:new ModernShorts.Feed();
        if(st.feed!=null){st.feed.key="key";st.feed.items.add(new ModernShorts.Item("ss1","one"));st.feed.items.add(new ModernShorts.Item("ss2",null));}
        st.index=index;st.returnPosition=resume;
        a.content=(mask&4096)!=0?null:new View();if(a.content!=null)a.content.observer.alive=(mask&8192)!=0;
        ModernShorts.menu=(mask&16384)!=0?new ListView():new View();
        if((mask&32768)!=0)ModernShorts.states.put(a,st);
        if((mask&65536)!=0)ModernShorts.generations.put(a,gen);
        if((mask&131072)!=0)ModernShorts.prior.put(a,(mask&262144)!=0);
        ModernShorts.preference=(mask&524288)!=0;
        Object status=side.call(method,a);
        return Arrays.asList(status,new ArrayList<>(Boundary.events),
            ModernShorts.states.containsKey(a),ModernShorts.generations.containsKey(a),ModernShorts.generations.get(a),
            ModernShorts.prior.containsKey(a),ModernShorts.prior.get(a),
            st.home,st.dead,st.returnFromNormal,st.launching,st.homeVisible,st.busy,
            st.redraw!=null,st.resumeRequest!=null,st.progress==null?null:st.progress.visibility);
    }
    public static void main(String[] args)throws Exception{
        String[] methods={"onActivityCreated","onActivityStarted","onActivityResumed","onActivityPaused",
                          "onActivityStopped","onActivitySaveInstanceState","onActivityDestroyed"};
        Random r=new Random(280);int comparisons=0;
        try(Side old=new Side(args[0]);Side generated=new Side(args[1])){
            for(String method:methods)for(int i=0;i<1500;i++){
                int mask=r.nextInt(1<<20),index=r.nextInt(4)-1,gen=i%7==0?Integer.MAX_VALUE:r.nextInt(),fault=r.nextInt(8);
                long resume=r.nextLong();
                Object x=exercise(old,method,mask,index,gen,resume,fault),y=exercise(generated,method,mask,index,gen,resume,fault);
                if(!x.equals(y))throw new AssertionError(method+" case "+i+" "+x+" != "+y);
                comparisons++;
            }
        }
        System.out.println("PASS actual old/generated lifecycle paired call/mutation/exception comparisons: "+comparisons);
    }
}
