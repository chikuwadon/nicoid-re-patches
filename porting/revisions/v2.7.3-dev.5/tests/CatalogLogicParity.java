import java.io.File;
import java.lang.reflect.Constructor;
import java.lang.reflect.InvocationTargetException;
import java.lang.reflect.Method;
import java.net.URL;
import java.net.URLClassLoader;
import java.util.*;

/** Compare exact old DEX projected methods against new bridge and generated helper.
 * Host-only constructor injects the four actual final fields; the Android UI
 * constructor is never claimed to run on this JVM. */
public final class CatalogLogicParity {
    private static long bridgeChecks, helperChecks, exceptionCases;
    private static final Map<String,Long> counts=new TreeMap<>();
    private static final Random rng=new Random(0x275bf812L);
    private static final String[] LEAVES={"fold","match","normalize","outside","tailPadding","currentGroup","changed"};

    private static final class Result {
        final Object value;
        final String exception;
        Result(Object v,String e){value=v;exception=e;}
        @Override public boolean equals(Object o){
            if(!(o instanceof Result))return false;
            Result r=(Result)o;return Objects.equals(value,r.value)&&Objects.equals(exception,r.exception);
        }
        @Override public String toString(){return exception==null?String.valueOf(value):exception;}
    }

    private static Result call(Method m,Object target,Object...args)throws Exception {
        try{return new Result(m.invoke(target,args),null);}
        catch(InvocationTargetException e){return new Result(null,e.getCause().getClass().getName());}
    }

    private static final class Side implements AutoCloseable {
        final URLClassLoader loader;
        final Map<String,Method> wraps=new HashMap<>(),direct=new HashMap<>();
        final Constructor<?> fields;
        Side(String jar,boolean helper)throws Exception {
            loader=new URLClassLoader(new URL[]{new File(jar).toURI().toURL()},CatalogLogicParity.class.getClassLoader());
            Class<?> p=Class.forName("e.e.a.PlaylistCatalogD2",true,loader);
            Class<?> c=Class.forName("e.e.a.CatalogReorder98",true,loader);
            Class<?> h=helper?Class.forName("e.e.a.CatalogLogic275",true,loader):null;
            fields=c.getDeclaredConstructor(String.class,LinkedHashMap.class,ArrayList.class,ArrayList.class);
            fields.setAccessible(true);
            put("fold",p,h,String.class);put("match",p,h,String.class,String.class);
            put("normalize",p,h,String.class);put("outside",p,h,int.class,int.class);
            put("tailPadding",p,h,int.class,int.class,int.class,int.class,boolean.class);
            wraps.put("currentGroup",method(c,"currentGroup"));
            wraps.put("changed",method(c,"changed"));
            if(helper) {
                direct.put("currentGroup",method(h,"currentGroup",String.class));
                direct.put("changed",method(h,"changed",LinkedHashMap.class,ArrayList.class,ArrayList.class));
            }
            if(wraps.size()!=LEAVES.length||helper&&direct.size()!=LEAVES.length)throw new AssertionError("oracle inventory");
        }
        private Method method(Class<?> cl,String name,Class<?>...types)throws Exception{
            Method m=cl.getDeclaredMethod(name,types);m.setAccessible(true);return m;
        }
        private void put(String n,Class<?> cl,Class<?> h,Class<?>...types)throws Exception{
            wraps.put(n,method(cl,n,types));if(h!=null)direct.put(n,method(h,n,types));
        }
        Result wrap(String name,Object...args)throws Exception {
            if(name.equals("currentGroup")){
                Object c=fields.newInstance(args[0],null,null,null);
                return call(wraps.get(name),c);
            }
            if(name.equals("changed")){
                Object c=fields.newInstance(null,args[0],args[1],args[2]);
                return call(wraps.get(name),c);
            }
            return call(wraps.get(name),null,args);
        }
        Result helper(String name,Object...args)throws Exception{return call(direct.get(name),null,args);}
        public void close()throws Exception{loader.close();}
    }

    private static void check(String name,Result old,Result got,boolean direct,Object...args) {
        if(!old.equals(got))throw new AssertionError(name+" "+Arrays.toString(args)+" old="+old+" new="+got);
        if(direct)helperChecks++;else{
            bridgeChecks++;
            counts.put(name,counts.getOrDefault(name,0L)+1L);
            if(old.exception!=null)exceptionCases++;
        }
    }

    private static void one(Side old,Side n,String name,Object...args)throws Exception {
        Result expected=old.wrap(name,args);
        check(name,expected,n.wrap(name,args),false,args);
        if(!n.direct.isEmpty())check(name,expected,n.helper(name,args),true,args);
    }

    private static String arbitrary(int max){
        int len=rng.nextInt(max+1);StringBuilder s=new StringBuilder(len);
        for(int i=0;i<len;i++)s.append((char)rng.nextInt(65536));return s.toString();
    }

    private static void strings(Side old,Side n)throws Exception{
        String[] seeds={null,""," ","\u0000A\u0000","\tＦＯＯ ｶﾞ\n","ガ","か\u3099","ＡＢＣ123","①","㍿","İIßΣς",
            "😀","\ud800","\udc00","http://","https://","//","http://sample.invalid/path?q=1",
            "  //sample.invalid/a　","http://?","javascript:","data:","HTTP://x","HTTPS://X","ftp://x","http:x","https://x\n","\u00a0http://x","///","\u0000https://x\u0000","@unfiled","@UNFILED"};
        for(String a:seeds){
            one(old,n,"fold",a);one(old,n,"normalize",a);one(old,n,"currentGroup",a);
            for(String b:seeds)one(old,n,"match",a,b);
        }
        // Every UTF-16 unit including unmatched surrogates; varied surrounding
        // context also exercises normalization/trim/prefix boundary handling.
        for(int i=0;i<65536;i++){
            String a=String.valueOf((char)i),s="\t"+a+"Ｆ\u3099 ";
            one(old,n,"fold",s);
            one(old,n,"match",s,a);
            one(old,n,"normalize",((i&3)==0?"http://":(i&3)==1?"//":(i&3)==2?"https://":"")+a+" \t");
        }
        for(int i=0;i<16000;i++){
            String a=arbitrary(20),b=i%11==0?null:i%3==0?"":arbitrary(5);
            one(old,n,"fold",a);one(old,n,"match",a,b);one(old,n,"normalize",a);
            if(i<4000)one(old,n,"currentGroup",a);
        }
    }

    private static void ints(Side old,Side n)throws Exception{
        int[] vals={Integer.MIN_VALUE,Integer.MIN_VALUE+1,-1000,-1,0,1,2,1000,Integer.MAX_VALUE-1,Integer.MAX_VALUE};
        for(int a:vals)for(int b:vals){
            one(old,n,"outside",a,b);
            for(int c:vals)for(int d:vals)for(boolean flag:new boolean[]{false,true})
                one(old,n,"tailPadding",a,b,c,d,flag);
        }
        for(int i=0;i<40000;i++){
            int a=rng.nextInt(),b=rng.nextInt();
            one(old,n,"outside",a,b);
            one(old,n,"tailPadding",a,b,rng.nextInt(),rng.nextInt(),rng.nextBoolean());
        }
    }

    private static final class ProbeMap extends LinkedHashMap<Object,Object> {
        final List<String> log;final int mode;
        ProbeMap(List<String> l,int m){log=l;mode=m;if(m==1)put("x","v");}
        @Override public boolean isEmpty(){log.add("moves.isEmpty");if(mode==2)throw new IllegalStateException("moves");return super.isEmpty();}
    }
    private static final class ProbeList extends ArrayList<Object> {
        final List<String> log;final int mode;
        ProbeList(List<String> l,int m){log=l;mode=m;if(m==1)add("item");}
        @Override public boolean equals(Object o){log.add("shown.equals");if(mode==2)throw new IllegalArgumentException("shown");return super.equals(o);}
    }
    private static final class Sample {
        final List<String> log=new ArrayList<>();
        final Object[] fields;
        Sample(int map,int shown,int original){
            LinkedHashMap<?,?> m=map==3?null:map==4?new LinkedHashMap<Object,Object>():new ProbeMap(log,map);
            ArrayList<?> s=shown==3?null:shown==4?new ArrayList<Object>():new ProbeList(log,shown);
            ArrayList<Object> o=original==3?null:new ArrayList<Object>();
            if(o!=null&&original==1)o.add("item");
            if(o!=null&&original==2)o.add(null);
            fields=new Object[]{m,s,o};
        }
    }
    private static void state(Side old,Side n)throws Exception{
        for(int m=0;m<5;m++)for(int s=0;s<5;s++)for(int o=0;o<4;o++){
            Sample a=new Sample(m,s,o),b=new Sample(m,s,o),c=new Sample(m,s,o);
            Result expect=old.wrap("changed",a.fields);
            check("changed",expect,n.wrap("changed",b.fields),false,m,s,o);
            if(!a.log.equals(b.log))throw new AssertionError("changed bridge call-order "+a.log+" "+b.log);
            if(!n.direct.isEmpty()){
                check("changed",expect,n.helper("changed",c.fields),true,m,s,o);
                if(!a.log.equals(c.log))throw new AssertionError("changed helper call-order "+a.log+" "+c.log);
            }
        }
        for(int i=0;i<12000;i++){
            LinkedHashMap<Object,Object> m=new LinkedHashMap<>();
            ArrayList<Object> a=new ArrayList<>(),b=new ArrayList<>();
            for(int j=0;j<i%7;j++){Object v=(j%3==0?null:Integer.valueOf(rng.nextInt(5)));a.add(v);b.add(v);}
            if(i%3==0)m.put("k",i);
            if(i%5==0)b.add(i);if(i%7==0)Collections.reverse(b);
            one(old,n,"changed",m,a,b);
        }
    }

    public static void main(String[] args)throws Exception {
        if(args.length!=3)throw new IllegalArgumentException("baseline projected jar, candidate projected jar, helper-present true/false");
        try(Side old=new Side(args[0],false);Side n=new Side(args[1],Boolean.parseBoolean(args[2]))){
            strings(old,n);ints(old,n);state(old,n);
        }
        System.out.println("PASS actual DEX catalog logic parity: bridge="+bridgeChecks+" helper="+helperChecks+
            " expected exception cases="+exceptionCases+" methods="+counts+" (changed call/exception order checked)");
    }
}
