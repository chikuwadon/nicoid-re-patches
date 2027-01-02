import java.net.*;import java.io.*;import java.lang.reflect.*;import java.util.*;
import android.content.*;import android.view.*;import android.widget.*;import android.app.Activity;

/** Actual leaf DEX old/new direct and ABI bridge against controlled View boundaries. */
public final class SelectionLogicParity {
 static final class Runner {
  final ClassLoader loader; final Class<?> sel,header,anchor,cat,play,helper; final boolean direct;
  Runner(String jar,boolean direct)throws Exception{
   loader=new URLClassLoader(new URL[]{new File(jar).toURI().toURL()},SelectionLogicParity.class.getClassLoader());this.direct=direct;
   sel=type("SelectionD4");header=type("SelectionD4$Header");anchor=type("SelectionD4$Anchor");cat=type("CatalogReorder98");play=type("PlaylistCatalogD2");
   Class<?> h=null;try{h=type("SelectionLogic280");}catch(ClassNotFoundException ignored){}helper=h;
  }
  Class<?> type(String s)throws Exception{return Class.forName("e.e.a."+s,true,loader);}
  Object construct(Class<?> cls,Class<?>[] args,Object... values)throws Exception{Constructor<?> c=cls.getDeclaredConstructor(args);c.setAccessible(true);return c.newInstance(values);}
  Object call(Class<?> cls,Object instance,String name,Class<?>[] types,Object... args)throws Throwable{
   Method m=cls.getDeclaredMethod(name,types);m.setAccessible(true);
   try{return m.invoke(instance,args);}catch(InvocationTargetException e){throw e.getCause();}
  }
  Object stat(Class<?> cls,String name,Class<?>[] types,Object... args)throws Throwable{return call(direct?helper:cls,null,name,types,args);}
  Object inst(Class<?> cls,Object instance,String name,Class<?>[] types,Object... args)throws Throwable{
   if(!direct)return call(cls,instance,name,types,args);
   Class<?>[] t=new Class<?>[types.length+1];t[0]=cls;System.arraycopy(types,0,t,1,types.length);
   Object[] a=new Object[args.length+1];a[0]=instance;System.arraycopy(args,0,a,1,args.length);
   return call(helper,null,name,t,a);
  }
  Field field(Class<?> c,String n)throws Exception{Field f=c.getDeclaredField(n);f.setAccessible(true);return f;}
  void set(Class<?> c,Object z,String n,Object v)throws Exception{field(c,n).set(z,v);}
  Object get(Class<?> c,Object z,String n)throws Exception{return field(c,n).get(z);}
  static String state(View v){return v+":"+v.enabled+":"+Float.floatToIntBits(v.alpha)+":"+v.selected+":"+v.visibility+":"+v.anchor;}
  String run(long seed,int method)throws Throwable{
   Random r=new Random(seed);Context c=new Context();c.mode=r.nextInt(9);
   float[] alphas={1f,.38f,0f,-0f,Float.NaN,Float.POSITIVE_INFINITY,-1f};
   View v=new View(c,"v"),other=new View(c,"other");v.alpha=alphas[r.nextInt(alphas.length)];v.enabled=r.nextBoolean();v.visibility=r.nextInt(3)*4;
   other.visibility=r.nextInt(3)*4;other.enabled=r.nextBoolean();
   TextView all=new TextView(c,"all"),clear=new TextView(c,"clear"),count=new TextView(c,"count"),status=new TextView(c,"status"),out=new TextView(c,"out");
   all.alpha=alphas[r.nextInt(alphas.length)];clear.enabled=r.nextBoolean();status.text=r.nextBoolean()?"text":null;
   Object h=construct(header,new Class[]{Context.class,TextView.class,TextView.class,TextView.class},c,all,clear,count);
   LinearLayout footer=new LinearLayout(c,"footer");FrameLayout frame=new FrameLayout(c,"frame");
   LinkedHashSet<String> chosen=new LinkedHashSet<>();for(int i=0;i<r.nextInt(8);i++)chosen.add("id"+i);
   Object catalog=construct(cat,new Class[]{TextView.class,LinearLayout.class,boolean.class,LinkedHashSet.class},r.nextInt(7)==0?null:status,r.nextInt(4)==0?null:footer,r.nextBoolean(),r.nextInt(7)==0?null:chosen);
   Object playlist=construct(play,new Class[]{cat,TextView.class},r.nextInt(7)==0?null:catalog,r.nextInt(7)==0?null:out);
   if(r.nextBoolean())set(cat,catalog,"d2",playlist);
   Object oldState=r.nextInt(3)==0?null:r.nextBoolean()?v:other;set(header,h,"hidden",oldState);set(header,h,"was",r.nextInt(5)-1);
   CompoundButton check=new CompoundButton(c,"check");check.parent=r.nextInt(4)==0?null:r.nextBoolean()?frame:footer;frame.parent=r.nextBoolean()?footer:null;
   if(r.nextInt(5)==0){check.switchParent=true;check.secondParent=frame;}
   if(r.nextInt(4)==0){frame.switchParent=true;frame.secondParent=footer;}
   Object token=construct(anchor,new Class[0]);set(anchor,token,"fail",r.nextBoolean());v.anchor=r.nextInt(3)==0?null:r.nextBoolean()?token:"wrong";
   Activity activity=new Activity();activity.mode=c.mode;Intent intent=new Intent();intent.value=r.nextBoolean();intent.mode=c.mode;activity.first=r.nextBoolean()?intent:null;activity.second=r.nextInt(3)==0?null:intent;
   for(int i=0;i<r.nextInt(8);i++){View child=r.nextBoolean()?new TextView(c,"child"+i):new View(c,"child"+i);child.tag=r.nextBoolean()?"nicoid_multi_register_action":null;child.alpha=alphas[r.nextInt(alphas.length)];footer.children.add(child);}
   Context.events.clear();
   String result;
   try{
    Object got=null;
    switch(method){
     case 0:stat(sel,"on",new Class[]{View.class,boolean.class},r.nextInt(7)==0?null:v,r.nextBoolean());break;
     case 1: count.parent=r.nextBoolean()?(ViewParent)h:r.nextBoolean()?footer:null;count.switchParent=r.nextBoolean();count.secondParent=r.nextBoolean()?footer:(ViewParent)h;
             got=stat(sel,"head",new Class[]{TextView.class},r.nextInt(7)==0?null:count);break;
     case 2:got=stat(sel,"local",new Class[]{Activity.class},r.nextInt(7)==0?null:activity);break;
     case 3:stat(sel,"catalogChecked",new Class[]{CompoundButton.class,boolean.class},r.nextInt(7)==0?null:check,r.nextBoolean());break;
     case 4:stat(sel,"nativeEnabled",new Class[]{LinearLayout.class,int.class},r.nextInt(7)==0?null:footer,r.nextInt(8)-3);break;
     case 5:stat(sel,"unmark",new Class[]{View.class},r.nextInt(7)==0?null:v);break;
     case 6:inst(header,h,"replace",new Class[]{View.class},r.nextInt(5)==0?null:r.nextBoolean()?v:(View)h);break;
     case 7:inst(header,h,"restore",new Class[0]);break;
     case 8:inst(header,h,"update",new Class[]{int.class,int.class},r.nextInt(8)-3,r.nextInt(8)-3);break;
     case 9:stat(play,"catalogSelection",new Class[]{cat},r.nextInt(7)==0?null:catalog);break;
     case 10:stat(play,"mode",new Class[]{cat},r.nextInt(7)==0?null:catalog);break;
     case 11:inst(play,playlist,"updateSelection",new Class[0]);break;
     default:throw new AssertionError();
    }
    result="ok:"+got;
   }catch(Throwable e){result="exception:"+e.getClass().getName();}
   StringBuilder state=new StringBuilder();
   for(View item:new View[]{v,other,all,clear,count,status,out,footer,frame,check})state.append(state(item)).append('|');
   for(View item:footer.children)state.append(state(item)).append('|');
   state.append(get(header,h,"hidden")).append('|').append(get(header,h,"was")).append('|').append(get(header,h,"capacity")).append('|').append(count.text).append('|').append(out.text).append('|').append(get(anchor,token,"clears"));
   return result+"|"+state+"|"+Context.events;
  }
 }
 public static void main(String[] args)throws Throwable{
  Runner old=new Runner(args[0],false),bridge=new Runner(args[1],false),direct=new Runner(args[1],true);
  Random r=new Random(0x280cafeL);long n=0,exceptions=0;
  for(int m=0;m<12;m++)for(int i=0;i<3000;i++){
   long seed=r.nextLong();String a=old.run(seed,m),b=bridge.run(seed,m),c=direct.run(seed,m);
   if(!a.equals(b)||!a.equals(c))throw new AssertionError("method="+m+" seed="+seed+" old="+a+" bridge="+b+" direct="+c);
   n+=2;if(a.startsWith("exception:"))exceptions+=2;
  }
  System.out.println("PASS actual selection logic 12 leaves "+n+" comparisons; "+exceptions+" expected exception comparisons; exact state and boundary call order");
 }
}
