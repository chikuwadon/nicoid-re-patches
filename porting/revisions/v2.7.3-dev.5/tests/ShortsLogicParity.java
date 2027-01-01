import java.io.File;
import java.lang.reflect.*;
import java.net.URLClassLoader;
import java.util.*;
import org.json.JSONObject;

public final class ShortsLogicParity {
    static final String P="e.e.a.";
    static final class Side implements AutoCloseable {
        final URLClassLoader loader;
        final Class<?> item,home,state,feed;
        final Constructor<?> ci,ch,cs,cf;
        final Field anchors, stateFeed, items;
        final Method anchor,thumb,helperAnchor,helperThumb;
        Side(String path,boolean helper)throws Exception {
            loader=new URLClassLoader(new java.net.URL[]{new File(path).toURI().toURL()},ShortsLogicParity.class.getClassLoader());
            item=cls("ModernShorts$Item");home=cls("ModernShorts$Home");state=cls("ModernShorts$State");feed=cls("ModernShorts$Feed");
            ci=ctor(item,String.class,String.class);ch=ctor(home);cs=ctor(state);cf=ctor(feed);
            anchors=field(home,"anchors");stateFeed=field(state,"feed");items=field(feed,"items");
            anchor=method("ShortsBrowser","nextAnchor",state,home);
            thumb=method("ModernShorts","thumbnail",JSONObject.class,JSONObject.class);
            helperAnchor=helper?method("ShortsLogic275","nextAnchor",state,home):null;
            helperThumb=helper?method("ShortsLogic275","thumbnail",JSONObject.class,JSONObject.class):null;
        }
        Class<?> cls(String n)throws Exception {Class<?> c=Class.forName(P+n,false,loader);if(c.getClassLoader()!=loader)throw new AssertionError(n);return c;}
        Constructor<?> ctor(Class<?> c,Class<?>... a)throws Exception{Constructor<?> x=c.getDeclaredConstructor(a);x.setAccessible(true);return x;}
        Field field(Class<?> c,String n)throws Exception {Field f=c.getDeclaredField(n);f.setAccessible(true);return f;}
        Method method(String c,String n,Class<?>... a)throws Exception{Method m=cls(c).getDeclaredMethod(n,a);m.setAccessible(true);if(!Modifier.isStatic(m.getModifiers()))throw new AssertionError("not static "+m);return m;}
        Object[] state(int size,int mode,int initially,int error)throws Exception{
            Object h=error==1?null:ch.newInstance(),s=error==2?null:cs.newInstance(),f=error==3?null:cf.newInstance();
            if(s!=null)stateFeed.set(s,f);
            if(h!=null&&initially>=0){LinkedHashSet<String> used=new LinkedHashSet<>();for(int i=0;i<initially;i++)used.add(id(i,mode));anchors.set(h,used);}
            if(f!=null){
                @SuppressWarnings("unchecked") ArrayList<Object> rows=(ArrayList<Object>)items.get(f);
                for(int i=0;i<size;i++){
                    if(error==4&&i==0)rows.add(null);
                    else if(error==5&&i==0)rows.add("not item");
                    else rows.add(ci.newInstance(id(i,mode),"v"+i));
                }
            }
            return new Object[]{s,h};
        }
        Object snapshot(Object h)throws Exception{
            if(h==null)return "null-home";
            Object a=anchors.get(h);
            return a==null?null:new ArrayList<>((Set<?>)a);
        }
        public void close()throws Exception{loader.close();}
    }
    static String id(int i,int mode){return mode==0?"sm"+i:mode==1?"sm"+(i%3):mode==2?"":mode==3?(i%5==0?null:"sm"+i):"so"+(i%29);}
    static Object result(Method m,Object...args)throws Exception {
        try{return m.invoke(null,args);}catch(InvocationTargetException x){return Arrays.asList("EX",x.getCause().getClass().getName());}
    }
    static int compare=0,exceptions=0;
    static void eq(Object a,Object b,String label){
        compare++;if(!Objects.equals(a,b))throw new AssertionError(label+" old="+a+" new="+b);
        if(a instanceof List&&((List<?>)a).size()==2&&"EX".equals(((List<?>)a).get(0)))exceptions++;
    }
    static void anchors(Side old,Side next)throws Exception{
        for(int size=0;size<=205;size++)for(int mode=0;mode<5;mode++)for(int initial:new int[]{-1,0,1,8,90,205}){
            Object[] a=old.state(size,mode,initial,0),b=next.state(size,mode,initial,0),c=next.state(size,mode,initial,0);
            for(int step=0;step<6;step++){
                Object x=result(old.anchor,a),y=result(next.anchor,b),z=result(next.helperAnchor,c);
                eq(x,y,"anchor bridge");eq(x,z,"anchor direct");
                eq(old.snapshot(a[1]),next.snapshot(b[1]),"anchor side effect bridge");
                eq(old.snapshot(a[1]),next.snapshot(c[1]),"anchor side effect direct");
            }
        }
        for(int error=1;error<=5;error++)for(int mode=0;mode<5;mode++){
            Object[] a=old.state(12,mode,-1,error),b=next.state(12,mode,-1,error),c=next.state(12,mode,-1,error);
            Object x=result(old.anchor,a),y=result(next.anchor,b),z=result(next.helperAnchor,c);
            eq(x,y,"anchor exception bridge");eq(x,z,"anchor exception direct");
            eq(old.snapshot(a[1]),next.snapshot(b[1]),"exception mutation bridge");
            eq(old.snapshot(a[1]),next.snapshot(c[1]),"exception mutation direct");
        }
    }
    static final String[] KEYS={"shortUrl","largeUrl","middleUrl","url","listingUrl"};
    static final Object[] VALS={null,JSONObject.NULL,"","https://","https://example.invalid/thumb","http://invalid","//not-https","HTTPS://bad",0,true,"https://例.invalid/😀"};
    static JSONObject object(Random r)throws Exception{
        if(r.nextInt(9)==0)return null;
        JSONObject src=new JSONObject();
        if(r.nextBoolean()){
            JSONObject nested=new JSONObject();
            for(String k:KEYS)if(r.nextBoolean())nested.put(k,VALS[r.nextInt(VALS.length)]);
            src.put("thumbnail",nested);
        }else if(r.nextBoolean())src.put("thumbnail",VALS[r.nextInt(VALS.length)]);
        if(r.nextBoolean())src.put("thumbnailUrl",VALS[r.nextInt(VALS.length)]);
        return src;
    }
    static void thumbs(Side old,Side next)throws Exception{
        Random r=new Random(275L);
        for(int i=0;i<40000;i++){
            JSONObject root=object(r),video=i%23==0?root:object(r);
            Object a=result(old.thumb,root,video);
            eq(a,result(next.thumb,root,video),"thumbnail bridge");eq(a,result(next.helperThumb,root,video),"thumbnail direct");
        }
    }
    public static void main(String[]args)throws Exception{
        try(Side a=new Side(args[0],false);Side b=new Side(args[1],true)){
            anchors(a,b);int anchors=compare;thumbs(a,b);
            System.out.println("PASS actual DEX Shorts logic: anchor result/state comparisons="+anchors+" thumbnail comparisons="+(compare-anchors)+" total="+compare+" expected exception comparisons="+exceptions);
        }
    }
}
