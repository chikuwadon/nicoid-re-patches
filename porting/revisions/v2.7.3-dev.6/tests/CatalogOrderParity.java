import java.lang.reflect.*;
import java.net.*;
import java.io.*;
import java.util.*;
import org.json.*;

public final class CatalogOrderParity {
    static final class Trace {
        final ArrayList<String> events = new ArrayList<String>();
        final int failAt;
        Trace(int failAt) { this.failAt = failAt; }
        void hit(String event) {
            events.add(event);
            if (failAt > 0 && events.size() == failAt) throw new IllegalStateException("inject:"+event);
        }
    }
    static final class SpyList extends ArrayList<String> {
        final Trace trace; final String tag;
        SpyList(Collection<String> data, Trace trace, String tag) {
            super(data); this.trace=trace; this.tag=tag;
        }
        @Override public int size() { trace.hit(tag+".size"); return super.size(); }
        @Override public String get(int n) { trace.hit(tag+".get:"+n); return super.get(n); }
        @Override public Iterator<String> iterator() {
            trace.hit(tag+".iterator");
            final Iterator<String> it=super.iterator();
            return new Iterator<String>() {
                public boolean hasNext() { trace.hit(tag+".hasNext"); return it.hasNext(); }
                public String next() { trace.hit(tag+".next"); return it.next(); }
                public void remove() { trace.hit(tag+".remove"); it.remove(); }
            };
        }
    }
    static final class SpyObject extends JSONObject {
        final Trace t; final int n;
        SpyObject(Trace t,int n) { this.t=t;this.n=n; }
        @Override public String optString(String key) { t.hit("obj"+n+".opt:"+key);return super.optString(key); }
        @Override public String optString(String key,String fallback) { t.hit("obj"+n+".opt2:"+key);return super.optString(key,fallback); }
    }
    static final class SpyArray extends JSONArray {
        final Trace t;
        SpyArray(Trace t) { this.t=t; }
        @Override public int length() {t.hit("array.length");return super.length();}
        @Override public JSONObject getJSONObject(int i) throws JSONException {t.hit("array.obj:"+i);return super.getJSONObject(i);}
    }
    static final Object MISSING=new Object();
    static final class Row {
        final Object id,group; final Object invalid;
        Row(Object id,Object group) { this(id,group,null); }
        Row(Object id,Object group,Object invalid) { this.id=id;this.group=group;this.invalid=invalid; }
    }
    static final class Trial {
        final List<Row> rows; final List<String> original, reordered; final String group;
        final int inject;
        Trial(List<Row> rows,List<String> original,List<String> reordered,String group,int inject) {
            this.rows=rows;this.original=original;this.reordered=reordered;this.group=group;this.inject=inject;
        }
        Trial injected(int at) {return new Trial(rows,original,reordered,group,at);}
    }
    static final class Result {
        final String outcome;
        final List<String> trace;
        Result(String outcome,List<String> trace){this.outcome=outcome;this.trace=trace;}
        @Override public String toString(){return outcome+" "+trace;}
    }
    static final class Side implements AutoCloseable {
        final URLClassLoader cl;
        final Class<?> owner;
        final Constructor<?> ctor;
        final Method bridgeValidate,bridgeNormal,helperValidate,helperNormal;
        final Field editing,selecting,saving;
        Side(String jar, boolean newSide) throws Exception {
            cl=new URLClassLoader(new URL[]{new File(jar).toURI().toURL()},CatalogOrderParity.class.getClassLoader());
            owner=Class.forName("e.e.a.CatalogReorder98",true,cl);
            Class<?> playlist=Class.forName("e.e.a.PlaylistCatalogD2",true,cl);
            ctor=owner.getDeclaredConstructor();ctor.setAccessible(true);
            editing=f(owner,"editing");selecting=f(owner,"selecting");saving=f(owner,"saving");
            bridgeValidate=m(owner,"validateOrder",JSONArray.class,List.class,List.class,String.class);
            bridgeNormal=m(playlist,"normal",owner);
            Class<?> helper=newSide?Class.forName("e.e.a.CatalogOrder276",true,cl):null;
            helperValidate=newSide?m(helper,"validateOrder",JSONArray.class,List.class,List.class,String.class):null;
            helperNormal=newSide?m(helper,"normal",owner):null;
        }
        static Method m(Class<?> c,String n,Class<?>... p)throws Exception{Method m=c.getDeclaredMethod(n,p);m.setAccessible(true);return m;}
        static Field f(Class<?> c,String n)throws Exception{Field f=c.getDeclaredField(n);f.setAccessible(true);return f;}
        Result validate(Trial s,boolean helper)throws Exception {
            Trace t=new Trace(s.inject);
            JSONArray arr=null;
            if(s.rows!=null) {
                SpyArray a=new SpyArray(t);
                int i=0;
                for(Row r:s.rows) {
                    if(r.invalid!=null) a.put(r.invalid);
                    else {
                        SpyObject obj=new SpyObject(t,i);
                        if(r.id!=MISSING)obj.put("id",r.id);
                        if(r.group!=MISSING)obj.put("group",r.group);
                        a.put(obj);
                    }
                    i++;
                }
                arr=a;
            }
            // JSONArray setup may use length() internally; construction is not under test.
            t.events.clear();
            List<String> orig=s.original==null?null:new SpyList(s.original,t,"original");
            List<String> reorder=s.reordered==null?null:new SpyList(s.reordered,t,"reordered");
            t.events.clear();
            String out;
            try {
                (helper?helperValidate:bridgeValidate).invoke(null,arr,orig,reorder,s.group);
                out="ok";
            } catch(InvocationTargetException ite) {
                Throwable e=ite.getCause();
                // VM-generated null messages are not part of the method's contract.
                out=e.getClass().getName()+(e instanceof NullPointerException?"":":"+e.getMessage());
            }
            return new Result(out,t.events);
        }
        String normal(int bits,boolean helper)throws Exception {
            Object v=null;
            if(bits>=0) {
                v=ctor.newInstance();
                editing.setBoolean(v,(bits&1)!=0);selecting.setBoolean(v,(bits&2)!=0);saving.setBoolean(v,(bits&4)!=0);
            }
            try {return String.valueOf((helper?helperNormal:bridgeNormal).invoke(null,v));}
            catch(InvocationTargetException err){return err.getCause().getClass().getName();}
        }
        public void close()throws IOException {cl.close();}
    }

    static long comparisons=0, exceptions=0, valid=0, normalCount=0;
    static void eq(Result a,Result b,String where) {
        comparisons++;
        if(!a.outcome.equals(b.outcome)||!a.trace.equals(b.trace))
            throw new AssertionError(where+" old="+a+" new="+b);
    }
    static void check(Side old,Side next,Trial t,String expected,boolean helper)throws Exception {
        Result a=old.validate(t,false),b=next.validate(t,false);
        if(expected!=null&&!a.outcome.equals(expected))throw new AssertionError("old outcome drift, expected "+expected+" actual "+a);
        eq(a,b,"bridge "+comparisons);
        if(helper)eq(a,next.validate(t,true),"direct "+comparisons);
        if(a.outcome.equals("ok"))valid++;else exceptions++;
    }
    static List<String> list(String... s){return Arrays.asList(s);}
    static List<Row> rows(Row... r){return Arrays.asList(r);}
    static final String JSON="org.json.JSONException:";
    static final Object[] IDS={"a","b","",null,JSONObject.NULL,MISSING,123,true,"ガ","ｶﾞ","a\u0000b"};
    static final Object[] GROUPS={"g","h","",null,JSONObject.NULL,MISSING,3,"ガ"};
    static String normalized(Object raw) {
        if(raw==null||raw==MISSING)return "";
        // Android JSONObject.NULL is converted by optString to "null".
        return String.valueOf(raw);
    }
    public static void main(String[] args)throws Exception {
        boolean helper=Boolean.parseBoolean(args[2]);
        try(Side old=new Side(args[0],false);Side next=new Side(args[1],helper)) {
            for(int b=-1;b<8;b++) {
                String expected=b<0?"java.lang.NullPointerException":String.valueOf(b==0);
                String a=old.normal(b,false),x=next.normal(b,false);
                if(!a.equals(expected)||!x.equals(a))throw new AssertionError("normal "+b);
                normalCount++;
                if(helper) {if(!next.normal(b,true).equals(a))throw new AssertionError("normal direct "+b);normalCount++;}
            }
            Trial validTrial=new Trial(rows(new Row("a","g"),new Row("b","g"),new Row("c","h")),list("a","b"),list("b","a"),"g",0);
            check(old,next,validTrial,"ok",helper);
            check(old,next,new Trial(validTrial.rows,list("a","b"),list("b"),"g",0),JSON+"Invalid reorder",helper);
            check(old,next,new Trial(validTrial.rows,list("a","a"),list("a","a"),"g",0),JSON+"Invalid reorder",helper);
            check(old,next,new Trial(rows(new Row("a","g"),new Row("a","h")),list("a"),list("a"),"g",0),JSON+"Duplicate ID",helper);
            check(old,next,new Trial(validTrial.rows,list("b","a"),list("a","b"),"g",0),JSON+"Catalog changed",helper);
            check(old,next,new Trial(null,null,list("a"),null,0),"java.lang.NullPointerException",helper);
            check(old,next,new Trial(null,list(),list(),null,0),"java.lang.NullPointerException",helper);
            check(old,next,new Trial(rows(),list(),list(),"",0),"ok",helper);
            for(int at=1;at<=64;at++)check(old,next,validTrial.injected(at),null,helper);
            Random rnd=new Random(0x276CA7A10L);
            for(int k=0;k<24000;k++) {
                int count=rnd.nextInt(10);
                ArrayList<Row> rs=new ArrayList<Row>();
                String group=(k%4==0)?null:new String[]{"g","h","","3","null","ガ"}[rnd.nextInt(6)];
                ArrayList<String> original=new ArrayList<String>();
                for(int j=0;j<count;j++){
                    Object id=(k%5==0)?("id-"+j):IDS[rnd.nextInt(IDS.length)];
                    Object g=GROUPS[rnd.nextInt(GROUPS.length)];
                    Row r=(k%13==0 && j==count-1)?new Row(MISSING,MISSING,Integer.valueOf(j)):new Row(id,g);
                    rs.add(r);
                    if(group==null||group.equals(normalized(g)))original.add(normalized(id));
                }
                ArrayList<String> reorder=new ArrayList<String>(original);
                Collections.shuffle(reorder,rnd);
                List<String> o=original, n=reorder;
                if(k%9==0&&!reorder.isEmpty())reorder.remove(0);
                if(k%11==0)reorder.add("different");
                if(k%17==0)Collections.reverse(original);
                if(k%101==0)o=null;
                if(k%103==0)n=null;
                List<Row> a=k%107==0?null:rs;
                int inject=k%7==0?rnd.nextInt(45)+1:0;
                check(old,next,new Trial(a,o,n,group,inject),null,helper);
            }
        }
        System.out.println("PASS actual DEX catalog order: validate comparisons="+comparisons+
            " normal comparisons="+normalCount+" valid cases="+valid+" exception cases="+exceptions+
            " ordered list/JSON operations and exception precedence exact");
    }
}
