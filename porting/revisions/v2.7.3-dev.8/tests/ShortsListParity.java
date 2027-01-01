import java.io.File;
import java.net.URL;
import java.net.URLClassLoader;
import java.lang.reflect.*;
import java.util.*;
import android.content.Context;
import android.widget.*;
import android.graphics.drawable.*;

public final class ShortsListParity {
    static class Side implements AutoCloseable {
        URLClassLoader loader;Class<?> browser,helper,item,row;
        Side(String jar,boolean next)throws Exception{
            loader=new URLClassLoader(new URL[]{new File(jar).toURI().toURL()},ShortsListParity.class.getClassLoader());
            browser=cls("ShortsBrowser");item=cls("ModernShorts$Item");row=cls("ShortsBrowser$OrderRow");
            helper=next?cls("ShortsList278"):null;
        }
        Class<?> cls(String n)throws Exception{return Class.forName("e.e.a."+n,false,loader);}
        Field field(Class<?> cl,String n)throws Exception{Field f=cl.getDeclaredField(n);f.setAccessible(true);return f;}
        Constructor<?> ctor(Class<?> cl,Class<?>...params)throws Exception{Constructor<?> c=cl.getDeclaredConstructor(params);c.setAccessible(true);return c;}
        Object run(boolean direct,String n,Class<?>[] types,Object...args)throws Exception {return call(direct?helper:browser,null,n,types,args);}
        Object call(Class<?> cl,Object receiver,String n,Class<?>[] types,Object...args)throws Exception{
            Method m=cl.getDeclaredMethod(n,types);m.setAccessible(true);
            try{return m.invoke(receiver,args);}catch(InvocationTargetException e){return Arrays.asList("EX",e.getCause().getClass().getName());}
        }
        Object item(String title,String url,int i)throws Exception{
            Object o=ctor(item,String.class,String.class,String.class,String.class).newInstance("sm123",title,url,"channel");
            field(item,"views").setInt(o,i);field(item,"comments").setInt(o,~i);field(item,"likes").setInt(o,i*3);
            field(item,"posted").set(o,i%3==0?null:"date:"+i);
            return o;
        }
        public void close()throws Exception{loader.close();}
    }
    static int comparisons,exceptions;
    static Object record(Object result,Object...state){return Arrays.asList(result,Arrays.asList(state),new ArrayList<>(Context.events));}
    static void same(Object old,Object next,String name){comparisons++;if(!Objects.equals(old,next))throw new AssertionError(name+" old="+old+" next="+next);
        if(old instanceof List && ((List<?>)old).get(0) instanceof List && ((List<?>)((List<?>)old).get(0)).size()==2&&"EX".equals(((List<?>)((List<?>)old).get(0)).get(0)))exceptions++;}
    static Context context(int mode,int locale){Context c=new Context();c.mode=mode;c.locale=locale;return c;}
    static Object logged(Side s,boolean direct,int i,int added,int fault)throws Exception{
        ArrayList<Object> list=new ArrayList<Object>(){int n;public int size(){Context.ev("size:"+(n+1));if(++n==fault)throw new IllegalStateException();return i+n;}};
        Context.events.clear();return record(s.run(direct,"appended",new Class[]{ArrayList.class,int.class},fault==3?null:list,added));
    }
    static Object filter(Side s,boolean direct,int i,int j,int k,int l)throws Exception{
        Context.events.clear();return record(s.run(direct,"filters",new Class[]{int.class,int.class,int.class,int.class},i,j,k,l));
    }
    static String[] ORDERS={"",",","a,b","a,,b,","sm123"," , ","あ,é","null","\u0000,1","a,a,a"};
    static Object order(Side s,boolean direct,String data,int mode)throws Exception{
        Context c=context(mode,0);c.saved=data;Context.events.clear();Object result=s.run(direct,"storedOrder",new Class[]{Context.class},mode==3?null:c);
        return record(result,result==null?null:result.getClass().getName());
    }
    static Object names(Side s,boolean direct,int mode,int locale)throws Exception{
        Context c=context(mode,locale);Context.events.clear();Object result=s.run(direct,"sortNames",new Class[]{Context.class},mode==6?null:c);
        return record(result instanceof String[]?Arrays.asList((String[])result):result);
    }
    static Object round(Side s,boolean direct,int c,int r,int mode)throws Exception{
        Context ctx=context(mode,0);Context.events.clear();Object x=s.run(direct,"round",new Class[]{Context.class,int.class,int.class},mode==5?null:ctx,c,r);
        return x instanceof GradientDrawable?record("drawable",((GradientDrawable)x).color,((GradientDrawable)x).radius):record(x);
    }
    static Object text(Side s,boolean direct,int size,int color,int mode)throws Exception{
        Context ctx=context(mode,0);Context.events.clear();Object x=s.run(direct,"text",new Class[]{Context.class,int.class,int.class},mode==5?null:ctx,size,color);
        return x instanceof TextView?record("text",((TextView)x).size,((TextView)x).color):record(x);
    }
    static Object counts(Side s,boolean direct,int i,int mode)throws Exception{
        Context ctx=context(0,0);TextView v=new TextView(ctx);Object o=s.item("title","url",i);Context.events.clear();
        Object x=s.run(direct,"showCounts",new Class[]{TextView.class,s.item},(mode&1)!=0?null:v,(mode&2)!=0?null:o);
        return record(x,v.text);
    }
    static Object thumbnail(Side s,boolean direct,int mode,String url,int tag)throws Exception{
        Context ctx=context(mode,0);ImageView v=new ImageView(ctx);v.tag=tag==0?url:tag==1?null:"old";Object o=s.item("title",url,1);Context.events.clear();
        Object x=s.run(direct,"bindThumbnail",new Class[]{ImageView.class,s.item},mode==8?null:v,mode==9?null:o);
        return record(x,v.tag,v.drawable==null);
    }
    static Object row(Side s,boolean direct,int i,String title,String url,int mode)throws Exception{
        Context ctx=context(mode,0);Object row=s.ctor(s.row,Context.class).newInstance(ctx);TextView titleV=new TextView(context(0,0)),date=new TextView(context(0,0)),views=new TextView(context(0,0));ImageView image=new ImageView(ctx);
        s.field(s.row,"title").set(row,titleV);s.field(s.row,"date").set(row,date);s.field(s.row,"views").set(row,views);s.field(s.row,"image").set(row,image);
        Object item=s.item(title,url,i);Context.events.clear();
        Object x=direct?s.run(true,"bindOrderRow",new Class[]{s.row,s.item},row,mode==8?null:item):s.call(s.row,row,"bind",new Class[]{s.item},mode==8?null:item);
        return record(x,s.field(s.row,"item").get(row)==item,titleV.text,date.text,date.visibility,views.text,image.tag);
    }
    static void check(Side a,Side b,String kind,Object[] t)throws Exception{
        Object old=apply(a,false,kind,t);same(old,apply(b,false,kind,t),kind+" bridge");same(old,apply(b,true,kind,t),kind+" direct");
    }
    static Object apply(Side s,boolean direct,String k,Object[] t)throws Exception{
        switch(k){
            case "appended":return logged(s,direct,(Integer)t[0],(Integer)t[1],(Integer)t[2]);
            case "filters":return filter(s,direct,(Integer)t[0],(Integer)t[1],(Integer)t[2],(Integer)t[3]);
            case "order":return order(s,direct,(String)t[0],(Integer)t[1]);
            case "names":return names(s,direct,(Integer)t[0],(Integer)t[1]);
            case "round":return round(s,direct,(Integer)t[0],(Integer)t[1],(Integer)t[2]);
            case "text":return text(s,direct,(Integer)t[0],(Integer)t[1],(Integer)t[2]);
            case "counts":return counts(s,direct,(Integer)t[0],(Integer)t[1]);
            case "thumbnail":return thumbnail(s,direct,(Integer)t[0],(String)t[1],(Integer)t[2]);
            case "row":return row(s,direct,(Integer)t[0],(String)t[1],(String)t[2],(Integer)t[3]);
            default:throw new AssertionError(k);
        }
    }
    public static void main(String[] args)throws Exception{
        try(Side a=new Side(args[0],false);Side b=new Side(args[1],true)){
            Random r=new Random(278);String[] labels={null,"","abc","日本語","a,b","https://example.invalid/t"};
            for(int i=0;i<2000;i++){
                int x=r.nextInt(),y=r.nextInt(),mode=i%10;String u=labels[i%labels.length],t=labels[(i/3)%labels.length];
                check(a,b,"appended",new Object[]{x,y,i%4});check(a,b,"filters",new Object[]{x,y,r.nextInt(),r.nextInt()});
                check(a,b,"order",new Object[]{i%13==0?null:ORDERS[i%ORDERS.length],i%4});
                check(a,b,"names",new Object[]{i%7,i%3});check(a,b,"round",new Object[]{x,y,i%6});check(a,b,"text",new Object[]{x,y,i%6});
                check(a,b,"counts",new Object[]{x,i%4});check(a,b,"thumbnail",new Object[]{mode,u,i%3});
                check(a,b,"row",new Object[]{x,t,u,mode});
            }
        }
        System.out.println("PASS actual old/new nine Shorts list leaves "+comparisons+" comparisons; "+exceptions+" expected exception comparisons; exact state and boundary call order");
    }
}
