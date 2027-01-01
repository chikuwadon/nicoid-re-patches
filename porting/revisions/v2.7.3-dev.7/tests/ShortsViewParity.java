import java.io.File;
import java.net.URL;
import java.net.URLClassLoader;
import java.lang.reflect.*;
import java.util.*;
import android.app.Activity;
import android.content.Context;
import android.os.SystemClock;
import android.view.View;
import android.widget.ProgressBar;
import android.graphics.drawable.Drawable;

/** Actual old/new DEX projections; Android boundary calls are deterministic host doubles. */
public final class ShortsViewParity {
    static class Side implements AutoCloseable {
        URLClassLoader loader; Class<?> modern,helper,state,home;
        WeakHashMap map;
        Side(String jar, boolean newSide)throws Exception {
            loader=new URLClassLoader(new URL[]{new File(jar).toURI().toURL()},ShortsViewParity.class.getClassLoader());
            modern=cls("ModernShorts");state=cls("ModernShorts$State");home=cls("ModernShorts$Home");
            helper=newSide?cls("ShortsViewLogic277"):null;
            map=(WeakHashMap)field(modern,"STATES").get(null);
        }
        Class<?> cls(String n)throws Exception{return Class.forName("e.e.a."+n,false,loader);}
        Field field(Class<?> c,String n)throws Exception{Field f=c.getDeclaredField(n);f.setAccessible(true);return f;}
        Object create(Class<?> c)throws Exception{Constructor<?> x=c.getDeclaredConstructor();x.setAccessible(true);return x.newInstance();}
        Object run(boolean direct,String n,Class<?>[] types,Object...args)throws Exception {
            Method m=(direct?helper:modern).getDeclaredMethod(n,types);m.setAccessible(true);
            try {return m.invoke(null,args);}catch(InvocationTargetException e){return Arrays.asList("exception",e.getCause().getClass().getName());}
        }
        public void close()throws Exception{loader.close();}
    }
    static int comparisons,exceptions;
    static Object record(Object result,Object...state){return Arrays.asList(result,Arrays.asList(state),new ArrayList<>(Context.events));}
    static void same(Object x,Object y,String msg){comparisons++;if(!Objects.equals(x,y))throw new AssertionError(msg+" "+x+" != "+y);
        if(x instanceof List && ((List<?>)x).get(0) instanceof List)exceptions++;}
    static Object active(Side s,boolean direct,int mask)throws Exception {
        s.map.clear();Activity host=(mask&16)!=0?null:new Activity();
        Object st=s.create(s.state);s.field(s.state,"dead").set(st,(mask&1)!=0);s.field(s.state,"normalPresentation").set(st,(mask&2)!=0);s.field(s.state,"video").set(st,(mask&4)!=0?new View():null);
        if((mask&8)!=0)s.map.put(host,(mask&32)!=0?"invalid":st);
        Context.events.clear();
        return record(direct?s.run(true,"active",new Class[]{WeakHashMap.class,Activity.class},s.map,host):s.run(false,"active",new Class[]{Activity.class},host),s.map.size());
    }
    static Object cooldown(Side s,boolean direct,long time,boolean nil)throws Exception {
        Object h=s.create(s.home);SystemClock.now=time;Context.events.clear();
        Object r=s.run(direct,direct?"cooldown":"cooldown277",new Class[]{s.home},nil?null:h);
        return record(r,s.field(s.home,"prefetchDeadline").get(h));
    }
    static Object dp(Side s,boolean direct,float den,int n,int fault)throws Exception {
        Context c=new Context();c.resources.metrics.density=den;c.fault=fault==1?1:0;c.resources.fault=fault==2?1:0;Context.events.clear();
        return record(s.run(direct,"dp",new Class[]{Context.class,int.class},fault==3?null:c,n));
    }
    static Context context(int mode,int x,int color){
        Context c=new Context();c.theme.found=(mode&1)!=0;c.theme.resource=(mode&2)!=0?x:0;c.theme.data=x;c.resources.color=color;
        c.theme.fail=(mode&4)!=0;c.fault=(mode&8)!=0?1:(mode&16)!=0?2:0;c.resources.fault=(mode>>5)&7;return c;
    }
    static Object color(Side s,boolean direct,int mode,int x,int fallback,int color)throws Exception{
        Context c=context(mode,x,color);Context.events.clear();
        return record(s.run(direct,"color",new Class[]{Context.class,int.class,int.class},(mode&256)!=0?null:c,x,fallback));
    }
    static Object tint(Side s,boolean direct,int mode,int x,int color,int mode2)throws Exception{
        Context c=context(mode,x,color);ProgressBar bar=new ProgressBar();Drawable d=new Drawable(), d2=new Drawable();
        d.fault=mode2&3;d2.fault=(mode2>>2)&3;d.mutated=(mode2&16)!=0?d2:null;bar.drawable=(mode2&32)!=0?null:d;
        Context.events.clear();Object r=s.run(direct,"tint",new Class[]{Context.class,ProgressBar.class},c,(mode2&64)!=0?null:bar);
        return record(r,d.color,d2.color);
    }
    public static void main(String[] args)throws Exception {
        try(Side a=new Side(args[0],false);Side b=new Side(args[1],true)){
            for(int mask=0;mask<64;mask++){Object x=active(a,false,mask);same(x,active(b,false,mask),"active bridge");same(x,active(b,true,mask),"active direct");}
            Random r=new Random(277);long[] edges={Long.MIN_VALUE,Long.MAX_VALUE,Long.MAX_VALUE-4999,-5000,0,5000};
            for(int i=0;i<1000;i++){long t=i<edges.length?edges[i]:r.nextLong();boolean n=i%13==0;Object x=cooldown(a,false,t,n);same(x,cooldown(b,false,t,n),"clock bridge");same(x,cooldown(b,true,t,n),"clock direct");}
            for(int i=0;i<10000;i++){float f=Float.intBitsToFloat(r.nextInt());int n=r.nextInt(), fault=i%19==0?i%4:0;Object x=dp(a,false,f,n,fault);same(x,dp(b,false,f,n,fault),"dp bridge");same(x,dp(b,true,f,n,fault),"dp direct");}
            for(int i=0;i<4096;i++){int mode=i%512,x=r.nextInt(),fall=r.nextInt(),c=r.nextInt();Object y=color(a,false,mode,x,fall,c);same(y,color(b,false,mode,x,fall,c),"color bridge");same(y,color(b,true,mode,x,fall,c),"color direct");}
            for(int i=0;i<4096;i++){int mode=r.nextInt(256),x=r.nextInt(),c=r.nextInt(),m=r.nextInt(128);Object y=tint(a,false,mode,x,c,m);same(y,tint(b,false,mode,x,c,m),"tint bridge");same(y,tint(b,true,mode,x,c,m),"tint direct");}
        }
        System.out.println("PASS actual old/new Shorts view active/cooldown/density/color/tint bridge and direct "+comparisons+" comparisons, "+exceptions+" expected exception comparisons");
    }
}
