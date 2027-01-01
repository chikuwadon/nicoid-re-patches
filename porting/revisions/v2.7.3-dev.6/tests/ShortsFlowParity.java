import java.io.File;
import java.net.URL;
import java.net.URLClassLoader;
import java.lang.reflect.*;
import java.util.*;
import android.content.Context;
import android.preference.*;
import android.view.View;
import android.util.Log;
import e.e.a.ContentFilter;

/** Real DEX method projections; Android calls are deterministic boundary doubles. */
public final class ShortsFlowParity {
    static final class Side implements AutoCloseable {
        final URLClassLoader loader;
        final Class<?> modern, browser, flow, item, feed, state;
        final Constructor<?> ci,cf,cs;
        final Field items,id,title,channel,video;
        Side(String jar,boolean next) throws Exception {
            loader=new URLClassLoader(new URL[]{new File(jar).toURI().toURL()}, ShortsFlowParity.class.getClassLoader());
            modern=cls("ModernShorts");browser=cls("ShortsBrowser");flow=next?cls("ShortsFlow276"):null;
            item=cls("ModernShorts$Item");feed=cls("ModernShorts$Feed");state=cls("ModernShorts$State");
            ci=item.getDeclaredConstructor(String.class,String.class,String.class,String.class);ci.setAccessible(true);
            cf=feed.getDeclaredConstructor();cf.setAccessible(true);cs=state.getDeclaredConstructor();cs.setAccessible(true);
            items=field(feed,"items");id=field(item,"id");title=field(item,"title");channel=field(item,"channel");video=field(state,"video");
        }
        Class<?> cls(String n)throws Exception{return Class.forName("e.e.a."+n,false,loader);}
        Field field(Class<?> c,String n)throws Exception{Field f=c.getDeclaredField(n);f.setAccessible(true);return f;}
        Method method(Class<?> c,String n,Class<?>...t)throws Exception{Method m=c.getDeclaredMethod(n,t);m.setAccessible(true);return m;}
        Object item(String id,String title,String channel)throws Exception{return ci.newInstance(id,title,"",channel);}
        Object feed()throws Exception{return cf.newInstance();}
        @SuppressWarnings("rawtypes") ArrayList rows(Object f)throws Exception{return (ArrayList)items.get(f);}
        List<Object> snapshot(Object f)throws Exception {
            List<Object> res=new ArrayList<>();
            if(f==null)return res;
            for(Object row:rows(f))res.add(row==null?null:item.isInstance(row)?Arrays.asList(id.get(row),title.get(row),channel.get(row)):row.toString());
            return res;
        }
        Object state(View v)throws Exception{Object s=cs.newInstance();video.set(s,v);return s;}
        public void close()throws Exception{loader.close();}
    }
    static int comparisons,exceptions,append,rank,preference,preview;
    static Object result(Method m,Object...args)throws Exception {
        try{return m.invoke(null,args);}catch(InvocationTargetException e){return Arrays.asList("EX",e.getCause().getClass().getName());}
    }
    static void eq(Object a,Object b,String label) {
        comparisons++;
        if(!Objects.equals(a,b))throw new AssertionError(label+" old="+a+" new="+b);
        if(a instanceof List&&((List<?>)a).size()==2&&"EX".equals(((List<?>)a).get(0)))exceptions++;
    }
    static final String[] IDS={"sm1","sm2","so3","sm4","sm4","",null,"nm88","sm9"};
    static final String[] TEXT={"ok","block","blocked","a","b","",null,"ブロック","other"};
    static String str(Random r,String[] options){return options[r.nextInt(options.length)];}
    @SuppressWarnings({"unchecked","rawtypes"}) static Object appendCase(Side side,boolean direct,long seed,int count,int incoming,int mode)throws Exception{
        Random r=new Random(seed);Object f=side.feed();ArrayList rows=side.rows(f),in=new ArrayList();
        for(int i=0;i<count;i++)rows.add(side.item(mode==0?"sm"+i:str(r,IDS),str(r,TEXT),str(r,TEXT)));
        for(int i=0;i<incoming;i++)in.add(side.item(str(r,IDS),str(r,TEXT),str(r,TEXT)));
        if(mode==3&&incoming>0)in.set(incoming/2,null);
        if(mode==4&&incoming>0)in.set(incoming/2,"wrong");
        if(mode==5&&count>0)rows.set(count/2,null);
        ContentFilter.reset(mode%3);Log.clear();
        Object value=result(side.method(direct?side.flow:side.modern,"append",Context.class,side.feed,ArrayList.class),
                new Context(),mode==6?null:f,mode==7?null:in);
        return Arrays.asList(value,side.snapshot(f),new ArrayList<>(ContentFilter.calls),new ArrayList<>(Log.calls));
    }
    static void append(Side a,Side b)throws Exception {
        int start=comparisons;
        for(int count:new int[]{0,1,3,19,100,198,199,200,201,250})for(int incoming:new int[]{0,1,5,19,100,201})for(int mode=0;mode<8;mode++){
            long seed=count*100000L+incoming*100L+mode;
            Object old=appendCase(a,false,seed,count,incoming,mode);
            eq(old,appendCase(b,false,seed,count,incoming,mode),"append bridge");
            eq(old,appendCase(b,true,seed,count,incoming,mode),"append direct");
        }
        append=comparisons-start;
    }
    @SuppressWarnings({"rawtypes","unchecked"}) static void rank(Side a,Side b)throws Exception{
        int start=comparisons;Random r=new Random(276);
        Method old=a.method(a.browser,"lambda$applyOrder$11",HashMap.class,a.item),
               bridge=b.method(b.browser,"lambda$applyOrder$11",HashMap.class,b.item),
               direct=b.method(b.flow,"savedRank",HashMap.class,b.item);
        for(int i=0;i<10000;i++){
            HashMap map=new HashMap();
            for(String k:IDS)if(r.nextBoolean())map.put(k,r.nextInt(5)==0?null:r.nextInt(5)==0?"x":r.nextInt());
            String key=str(r,IDS);Object x=a.item(key,"",""),y=b.item(key,"","");
            if(i%13==0)map=null;
            Object v=result(old,map,i%17==0?null:x);
            eq(v,result(bridge,map,i%17==0?null:y),"rank bridge");
            eq(v,result(direct,map,i%17==0?null:y),"rank direct");
        }rank=comparisons-start;
    }
    static Preference tree(Random r,int depth){
        if(depth==0||r.nextInt(3)==0)return new Preference(str(r,TEXT));
        PreferenceGroup g=new PreferenceGroup(str(r,TEXT));
        for(int i=r.nextInt(5);i>0;i--)g.children.add(r.nextInt(13)==0?null:tree(r,depth-1));
        return g;
    }
    static Object pref(Method m,Preference p,String key)throws Exception {
        Preference.calls.clear();Object v=result(m,p,key);return Arrays.asList(v,new ArrayList<>(Preference.calls));
    }
    static void preferences(Side a,Side b)throws Exception {
        int start=comparisons;Random r=new Random(443);
        Method x=a.method(a.modern,"containsPreferenceKey",Preference.class,String.class),
               y=b.method(b.modern,"containsPreferenceKey",Preference.class,String.class),
               z=b.method(b.flow,"containsPreferenceKey",Preference.class,String.class);
        for(int i=0;i<3000;i++){
            Preference p=i%31==0?null:tree(r,5);String key=str(r,TEXT);
            Object o=pref(x,p,key);eq(o,pref(y,p,key),"preference bridge");eq(o,pref(z,p,key),"preference direct");
        }preference=comparisons-start;
    }
    static Object motion(Side s,boolean direct,boolean reset,int height,float dist,boolean nullView)throws Exception{
        View v=new View();v.height=height;v.y=dist;Object state=s.state(nullView?null:v);
        Method m=reset?s.method(direct?s.flow:s.modern,"resetShortPreview",s.state):
                       s.method(direct?s.flow:s.modern,"moveShortPreview",s.state,float.class);
        Object value=reset?result(m,state):result(m,state,dist);
        return Arrays.asList(value,Float.floatToIntBits(v.y),new ArrayList<>(v.calls));
    }
    static void preview(Side a,Side b)throws Exception{
        int start=comparisons;
        int[] heights={Integer.MIN_VALUE,-900,-1,0,1,320,1080,2560,Integer.MAX_VALUE};
        int[] bits={0,0x80000000,1,0x80000001,0x3f800000,0xbf800000,0x7f800000,0xff800000,0x7fc00001,0x7fa00001,0x7f7fffff,0xff7fffff};
        Random r=new Random(894);
        for(int i=0;i<2048;i++){
            int h=i<heights.length*bits.length?heights[i/bits.length]:r.nextInt();
            float f=Float.intBitsToFloat(i<heights.length*bits.length?bits[i%bits.length]:r.nextInt());
            for(boolean reset:new boolean[]{false,true}){
                boolean nv=i%31==0;
                Object o=motion(a,false,reset,h,f,nv);
                eq(o,motion(b,false,reset,h,f,nv),"preview bridge");
                eq(o,motion(b,true,reset,h,f,nv),"preview direct");
            }
        }preview=comparisons-start;
    }
    public static void main(String[]args)throws Exception{
        try(Side a=new Side(args[0],false);Side b=new Side(args[1],true)){
            append(a,b);rank(a,b);preferences(a,b);preview(a,b);
            System.out.println("PASS actual DEX Shorts flow: append="+append+" savedRank="+rank+" preference="+preference+" preview="+preview+" total="+comparisons+" expected exception comparisons="+exceptions);
        }
    }
}
