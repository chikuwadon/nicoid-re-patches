import android.util.Log;
import java.io.File;
import java.io.IOException;
import java.lang.reflect.*;
import java.net.*;
import java.util.*;
import org.json.*;

public final class ShortsMetadataParity {
    static int fail, calls;
    static final List<Object> events=Log.events;
    static void mark(String group,String method,Object key,Object fallback){
        events.add(Arrays.asList(group,method,key,fallback));
        if(++calls==fail)throw new IllegalStateException("fixture");
    }
    public static class Observed extends JSONObject {
        final String label;Observed(String n){label=n;}
        @Override public JSONObject optJSONObject(String key){mark(label,"object",key,null);return super.optJSONObject(key);}
        @Override public int optInt(String key,int defaultValue){mark(label,"int",key,defaultValue);return super.optInt(key,defaultValue);}
        @Override public String optString(String key,String defaultValue){mark(label,"string",key,defaultValue);return super.optString(key,defaultValue);}
    }
    static class Side implements AutoCloseable {
        URLClassLoader loader;Class<?> browser,item;
        Side(String path)throws Exception{
            loader=new URLClassLoader(new URL[]{new File(path).toURI().toURL()},ShortsMetadataParity.class.getClassLoader());
            browser=Class.forName("e.e.a.ShortsBrowser",true,loader);
            item=Class.forName("e.e.a.ModernShorts$Item",true,loader);
        }
        Object newItem()throws Exception{Constructor<?> c=item.getDeclaredConstructor(String.class,String.class);c.setAccessible(true);return c.newInstance("ss1","video");}
        Field field(String n)throws Exception{Field f=item.getDeclaredField(n);f.setAccessible(true);return f;}
        Object call(String name,Class<?>[] types,Object... values)throws Exception{
            Method m=browser.getDeclaredMethod(name,types);m.setAccessible(true);
            try{return m.invoke(null,values);}
            catch(InvocationTargetException e){return Arrays.asList("exception",e.getCause().getClass().getName());}
        }
        public void close()throws Exception{loader.close();}
    }
    static Object value(int i){
        Object[] options={JSONObject.NULL,-1,0,1,99,Integer.MIN_VALUE,Integer.MAX_VALUE,"42","invalid",3.5};
        return options[Math.floorMod(i,options.length)];
    }
    static String posted(int i){
        String[] v={"2026-12-31T01:02:03+09:00","2026-12-31T01:02:03Z","2026-12-31T01:02:03","invalid","","2026/12/31 01:02:03",null};
        return v[Math.floorMod(i,v.length)];
    }
    static Observed json(String label,int mask,int seed)throws Exception {
        Observed root=new Observed(label);
        if((mask&1)!=0){
            Observed count=new Observed(label+".count");if((mask&2)!=0)count.put("comment",value(seed));if((mask&4)!=0)count.put("like",value(seed>>>4));root.put("count",count);
        }else if((mask&8)!=0)root.put("count",value(seed));
        if((mask&16)!=0)root.put("commentCount",value(seed>>>5));
        if((mask&32)!=0)root.put("likeCount",value(seed>>>8));
        if((mask&64)!=0)root.put("registeredAt",posted(seed>>>10));
        if((mask&128)!=0)root.put("firstRegisteredAt",posted(seed>>>14));
        return root;
    }
    static Object date(Side side,int aMask,int bMask,int seed,int mode,int fault)throws Exception{
        Object item=side.newItem();side.field("likes").setInt(item,seed);side.field("comments").setInt(item,~seed);
        side.field("posted").set(item,posted(seed));
        JSONObject a=(mode&1)!=0?null:json("a",aMask,seed);
        JSONObject b=(mode&2)!=0?null:(mode&4)!=0?a:json("b",bMask,~seed);
        events.clear();calls=0;fail=fault;
        Object result=side.call("date",new Class[]{side.item,JSONObject.class,JSONObject.class},item,a,b);
        return Arrays.asList(result,side.field("likes").getInt(item),side.field("comments").getInt(item),side.field("posted").get(item),new ArrayList<>(events));
    }
    static class FakeConnection extends HttpURLConnection {
        final int result,mode;
        FakeConnection(int result,int mode)throws Exception{super(new URL("http://example.invalid/"));this.result=result;this.mode=mode;}
        public void connect(){throw new AssertionError("no actual connection");}public void disconnect(){}public boolean usingProxy(){return false;}
        @Override public int getResponseCode()throws IOException{
            mark("connection","status",null,null);
            if(mode==1)throw new IOException("fixture");if(mode==2)throw new IllegalStateException("runtime");if(mode==3)throw new AssertionError("error");return result;
        }
    }
    static class FakeArray extends JSONArray {
        int first,second,n;FakeArray(int a,int b){first=a;second=b;}
        @Override public int length(){mark("array","length",null,null);return n++==0?first:second;}
    }
    static class FakeList extends ArrayList<Object>{
        int size;FakeList(int s){size=s;}@Override public int size(){mark("list","size",null,null);return size;}
    }
    static Object response(Side side,int mode,int first,int second,int size,int status,int fault)throws Exception{
        events.clear();calls=0;fail=fault;
        Object result=side.call("response",new Class[]{JSONArray.class,ArrayList.class,HttpURLConnection.class},
            (mode&1)!=0?null:new FakeArray(first,second),(mode&2)!=0?null:new FakeList(size),
            (mode&4)!=0?null:new FakeConnection(status,(mode>>3)&3));
        return Arrays.asList(result,new ArrayList<>(events));
    }
    static void same(Object a,Object b,Object c,String label){if(!Objects.equals(a,b)||!Objects.equals(a,c))throw new AssertionError(label+": "+a+" != "+b+" != "+c);}
    public static void main(String[]args)throws Exception{
        Random r=new Random(281);int n=0;
        try(Side parent=new Side(args[0]);Side accepted=new Side(args[1]);Side generated=new Side(args[2])){
            for(int i=0;i<6000;i++){
                int a=r.nextInt(256),b=r.nextInt(256),seed=r.nextInt(),mode=r.nextInt(16),fault=i%4==0?1+r.nextInt(16):0;
                same(date(parent,a,b,seed,mode,fault),date(accepted,a,b,seed,mode,fault),date(generated,a,b,seed,mode,fault),"date case "+i);n+=2;
            }
            for(int i=0;i<1800;i++){
                int mode=i%32,a=r.nextInt(),b=r.nextInt(),size=r.nextInt(),status=r.nextInt(),fault=i%4==0?1+r.nextInt(4):0;
                same(response(parent,mode,a,b,size,status,fault),response(accepted,mode,a,b,size,status,fault),response(generated,mode,a,b,size,status,fault),"response case "+i);n+=2;
            }
        }
        System.out.println("PASS actual public/approved/generated metadata & diagnostics "+n+" ordered behavior comparisons");
    }
}
