import e.e.a.ContentFilter;
import java.io.File;
import java.lang.reflect.*;
import java.net.*;
import java.util.*;
import org.json.*;

public final class CatalogDataParity {
 static final Object MISSING=new Object();
 static class Trace {
  final ArrayList<String> events=new ArrayList<>();
  final int fail;boolean active;
  Trace(int fail){this.fail=fail;}
  void hit(String s){if(!active)return;events.add(s);if(fail>0&&events.size()==fail)throw new IllegalStateException("injected:"+s);}
 }
 static class SpyObject extends JSONObject {
  final Trace t;final String n;
  SpyObject(Trace t,String n){this.t=t;this.n=n;}
  public String optString(String k){t.hit(n+".opt1:"+k);return super.optString(k);}
  public String optString(String k,String v){t.hit(n+".opt2:"+k);return super.optString(k,v);}
  public Object opt(String k){t.hit(n+".opt:"+k);return super.opt(k);}
  public JSONObject put(String k,Object v)throws JSONException{t.hit(n+".put:"+k+":"+v);return super.put(k,v);}
 }
 static class SpyArray extends JSONArray {
  final Trace t;final String n;
  SpyArray(Trace t,String n){this.t=t;this.n=n;}
  public int length(){t.hit(n+".length");return super.length();}
  public JSONObject getJSONObject(int i)throws JSONException {t.hit(n+".get:"+i);return super.getJSONObject(i);}
  public JSONObject optJSONObject(int i){t.hit(n+".opt:"+i);return super.optJSONObject(i);}
  public JSONArray put(int i,Object x)throws JSONException{t.hit(n+".put:"+i+":"+String.valueOf(x));return super.put(i,x);}
 }
 static class SpyList extends ArrayList<String>{
  final Trace t;final String n;
  SpyList(List<String> x,Trace t,String n){super(x);this.t=t;this.n=n;}
  public int size(){t.hit(n+".size");return super.size();}
  public boolean equals(Object o){t.hit(n+".equals");return super.equals(o);}
  public boolean contains(Object o){t.hit(n+".contains:"+o);return super.contains(o);}
  public boolean isEmpty(){t.hit(n+".empty");return super.isEmpty();}
  public String get(int i){t.hit(n+".get:"+i);return super.get(i);}
  public Iterator<String> iterator(){t.hit(n+".iterator");Iterator<String> i=super.iterator();return new Iterator<String>(){public boolean hasNext(){t.hit(n+".hasNext");return i.hasNext();}public String next(){t.hit(n+".next");return i.next();}};}
 }
 static class SpyMap extends LinkedHashMap<String,String>{
  final Trace t;
  SpyMap(Map<String,String> m,Trace t){super(m);this.t=t;}
  public Set<String> keySet(){t.hit("moves.keySet");return super.keySet();}
  public Set<Map.Entry<String,String>> entrySet(){t.hit("moves.entrySet");return super.entrySet();}
  public boolean isEmpty(){t.hit("moves.empty");return super.isEmpty();}
  public String get(Object k){t.hit("moves.get:"+k);return super.get(k);}
 }
 static class Spec {
  List<Object> a,b;
  List<String> p,q,r,s;String group;Map<String,String> moves;
  int fail,filter,kind;
 }
 static LinkedHashMap<String,Object> obj(Object... kv){LinkedHashMap<String,Object> m=new LinkedHashMap<>();for(int i=0;i<kv.length;i+=2)if(kv[i+1]!=MISSING)m.put((String)kv[i],kv[i+1]);return m;}
 static JSONArray array(List<Object> vals,Trace t,String name)throws Exception{
  if(vals==null)return null;SpyArray a=new SpyArray(t,name);
  int i=0;for(Object v:vals){
   if(v instanceof Map){SpyObject o=new SpyObject(t,name+i);for(Map.Entry<?,?> e:((Map<?,?>)v).entrySet())o.put((String)e.getKey(),e.getValue());a.put(o);}
   else a.put(v);i++;
  }
  return a;
 }
 static List<String> list(List<String>x,Trace t,String n){return x==null?null:new SpyList(x,t,n);}
 static class Result{
  final String out,state;final List<String> trace;
  Result(String o,String s,List<String>t){out=o;state=s;trace=new ArrayList<>(t);}
  public String toString(){return out+" | "+state+" | "+trace;}
  public boolean equals(Object v){if(!(v instanceof Result))return false;Result r=(Result)v;return out.equals(r.out)&&state.equals(r.state)&&trace.equals(r.trace);}
  public int hashCode(){return Objects.hash(out,state,trace);}
 }
 static Method method(Class<?>c,String n,Class<?>...args)throws Exception{Method m=c.getDeclaredMethod(n,args);m.setAccessible(true);return m;}
 static Object field(Object o,String n)throws Exception{Field f=o.getClass().getDeclaredField(n);f.setAccessible(true);return f.get(o);}
 static class Side implements AutoCloseable{
  URLClassLoader cl;Method[] bridge,helper;
  Side(String jar,boolean newer)throws Exception{
   cl=new URLClassLoader(new URL[]{new File(jar).toURI().toURL()},CatalogDataParity.class.getClassLoader());
   Class<?> c=cl.loadClass("e.e.a.CatalogReorder98"),p=cl.loadClass("e.e.a.PlaylistCatalogD2");
   Class<?>[] reorder={JSONArray.class,List.class,List.class,String.class};
   Class<?>[] commit={JSONArray.class,JSONArray.class,List.class,List.class,List.class,List.class,String.class,Map.class};
   Class<?>[] index={JSONArray.class,ContentFilter.Rules.class};
   bridge=new Method[]{method(c,"reorder",reorder),method(c,"commitCatalog",commit),method(p,"index",index)};
   if(newer){Class<?> h=cl.loadClass("e.e.a.CatalogData281");helper=new Method[]{method(h,"reorder",reorder),method(h,"commitCatalog",commit),method(h,"index",index)};}
  }
  Result run(Spec s,boolean direct)throws Exception{
   Trace t=new Trace(s.fail);JSONArray a=array(s.a,t,"a"),b=array(s.b,t,"b");
   List<String> p=list(s.p,t,"p"),q=list(s.q,t,"q"),r=list(s.r,t,"r"),z=list(s.s,t,"s");
   Map<String,String> moves=s.moves==null?null:new SpyMap(s.moves,t);
   ContentFilter.Rules filters=s.filter==0?null:new ContentFilter.Rules((x,y)->{t.hit("blocked:"+x+":"+y);return s.filter==1?(x.contains("block")||y.contains("block")):s.filter==2;});
   Object[] args=s.kind==0?new Object[]{a,p,q,s.group}:s.kind==1?new Object[]{a,b,p,q,r,z,s.group,moves}:new Object[]{a,filters};
   String result="ok";Object value=null;t.active=true;
   try{value=(direct?helper:bridge)[s.kind].invoke(null,args);}
   catch(InvocationTargetException e){Throwable x=e.getCause();result=x.getClass().getName()+":"+x.getMessage();}
   finally{t.active=false;}
   String state=String.valueOf(a)+" / "+String.valueOf(b);
   if(value instanceof Map){TreeMap<String,String> entries=new TreeMap<>();
    for(Map.Entry<?,?> e:((Map<?,?>)value).entrySet()){Object o=e.getValue();entries.put(String.valueOf(e.getKey()),field(o,"count")+":"+field(o,"playable")+":"+field(o,"cover"));}
    state+=" / "+entries;}
   return new Result(result,state,t.events);
  }
  public void close()throws Exception{cl.close();}
 }
 static <T>T pick(Random r,T[] a){return a[r.nextInt(a.length)];}
 static void change(Random r,List<String> p){switch(r.nextInt(8)){case 0:p.add("missing");break;case 1:if(!p.isEmpty())p.remove(0);break;case 2:if(!p.isEmpty())p.set(0,null);break;case 3:if(!p.isEmpty())p.add(p.get(0));break;default:break;}}
 static Spec trial(Random t,int kind,int n){
  Spec s=new Spec();s.kind=kind;s.a=new ArrayList<>();s.p=new ArrayList<>();s.q=new ArrayList<>();
  s.fail=n%4==0?1+t.nextInt(110):0;s.group=n%7==0?null:n%5==0?"":"g0";
  if(kind==0){
   int size=t.nextInt(12);
   for(int i=0;i<size;i++){
    String id="p"+i;String group=i%3==0?"g0":i%3==1?"":"g1";
    s.a.add(obj("id",id,"group",group,"payload",i));
    if(s.group==null||s.group.equals(group))s.p.add(id);
   }
   s.q.addAll(s.p);Collections.shuffle(s.q,t);
   if(n%5==0)change(t,s.p);if(n%7==0)change(t,s.q);
   if(n%11==0&&!s.a.isEmpty())s.a.set(t.nextInt(s.a.size()),"bad");
   if(n%13==0&&!s.a.isEmpty())s.a.set(t.nextInt(s.a.size()),obj("id","p0","group","g0"));
   if(n%97==0)s.p=null;if(n%101==0)s.q=null;if(n%103==0)s.a=null;
  } else if(kind==1){
   int groups=1+t.nextInt(5);s.b=new ArrayList<>();s.r=new ArrayList<>();s.s=new ArrayList<>();s.moves=new LinkedHashMap<>();
   for(int i=0;i<groups;i++){s.a.add(obj("id","g"+i,"payload",i));s.p.add("g"+i);}
   s.q.addAll(s.p);Collections.shuffle(s.q,t);
   int count=t.nextInt(10);for(int i=0;i<count;i++){String g=i%2==0?"g0":"g1";String id="p"+i;s.b.add(obj("id",id,"group",g));if(s.group==null||s.group.equals(g))s.r.add(id);}
   s.s.addAll(s.r);Collections.shuffle(s.s,t);
   if(n%3!=0&&!s.s.isEmpty()){String id=s.s.remove(0);s.moves.put(id,pick(t,new String[]{"","g0","g1","g2","invalid",null}));}
   if(n%5==0)change(t,s.r);if(n%7==0)change(t,s.s);if(n%11==0)change(t,s.q);
   if(n%23==0&&!s.b.isEmpty())s.b.set(0,JSONObject.NULL);
   if(n%67==0)s.moves=null;if(n%97==0)s.a=null;if(n%103==0)s.b=null;
  }else{
   int count=t.nextInt(16);s.filter=n%3;
   for(int i=0;i<count;i++){
    Object[] values={MISSING,JSONObject.NULL,""," ","http://a","https://b",7,"//c"," ｶﾒﾗ ","x","block"};
    Object folder=pick(t,new Object[]{MISSING,JSONObject.NULL,"","g0","g1","g2",19});
    Map<String,Object> row=obj("folder",folder,"title",pick(t,values),"owner",pick(t,values),"url",pick(t,values),"thumbnail",pick(t,values),"thumbnailUrl",pick(t,values),"thumbnail_url",pick(t,values));
    s.a.add(n%17==0&&i==0?JSONObject.NULL:row);
   }
   if(n%97==0)s.a=null;
  }return s;
 }
 public static void main(String[] argv)throws Exception{
  Random random=new Random(0x281C0FFEL);int[] counts=new int[3];int failures=0;
  try(Side old=new Side(argv[0],false);Side next=new Side(argv[1],true)){
   for(int kind=0;kind<3;kind++)for(int i=0;i<12000;i++){
    Spec s=trial(random,kind,i);Result a=old.run(s,false),b=next.run(s,false),c=next.run(s,true);
    if(!a.equals(b)||!a.equals(c))throw new AssertionError("kind="+kind+" i="+i+"\nold="+a+"\nbridge="+b+"\nhelper="+c);
    counts[kind]+=2;if(!a.out.equals("ok"))failures++;
   }
  }
  System.out.println("PASS actual DEX catalog data parity: reorder="+counts[0]+" commit="+counts[1]+" index="+counts[2]+" total="+(counts[0]+counts[1]+counts[2])+" expected exception trials="+failures+" ordered mutations, boundary calls and exceptions exact");
 }
}
