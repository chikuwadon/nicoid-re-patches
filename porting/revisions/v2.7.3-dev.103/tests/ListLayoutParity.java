import java.net.*;import java.io.*;import java.lang.reflect.*;import java.util.*;
import android.content.Context;import android.view.*;import android.widget.*;import android.os.Build;import android.view.inputmethod.InputMethodManager;
/** Host oracle for actual DEX-projected old/new owners. Android boundaries are explicit doubles. */
public final class ListLayoutParity {
  static final class Runner {
    final ClassLoader loader; final Class<?> cat,play,card,item,helper; final boolean direct;
    Runner(String jar,boolean direct) throws Exception {
      loader=new URLClassLoader(new URL[]{new File(jar).toURI().toURL()},ListLayoutParity.class.getClassLoader());
      cat=type("CatalogReorder98");play=type("PlaylistCatalogD2");card=type("ShortsBrowser$Card");item=type("CatalogReorder98$Item");this.direct=direct;
      Class<?> h=null;try{h=type("ListLayout279");}catch(ClassNotFoundException ignored){}helper=h;
    }
    Class<?> type(String s)throws Exception{return Class.forName("e.e.a."+s,true,loader);}
    Object construct(Class<?> cls,Class<?>[] types,Object... args)throws Exception{Constructor<?> c=cls.getDeclaredConstructor(types);c.setAccessible(true);return c.newInstance(args);}
    Object call(Class<?> cls,Object instance,String name,Class<?>[] types,Object... args)throws Throwable {
      Method m=cls.getDeclaredMethod(name,types);m.setAccessible(true);
      try{return m.invoke(instance,args);}catch(InvocationTargetException e){throw e.getCause();}
    }
    Object staticLeaf(Class<?> cls,String n,Class<?>[] types,Object... a)throws Throwable{
      return call(direct?helper:cls,null,n,types,a);
    }
    Object instanceLeaf(Class<?> cls,Object inst,String n,Class<?>[] types,Object... arg)throws Throwable{
      if(!direct)return call(cls,inst,n,types,arg);
      Class<?>[] t=new Class<?>[types.length+1];t[0]=cls;System.arraycopy(types,0,t,1,types.length);
      Object[] a=new Object[arg.length+1];a[0]=inst;System.arraycopy(arg,0,a,1,arg.length);
      return call(helper,null,n,t,a);
    }
    Object execute(long seed,int which)throws Throwable {
      Random random=new Random(seed);Context c=new Context();c.mode=random.nextInt(7);c.locale=random.nextInt(3);Build.VERSION.SDK_INT=new int[]{26,27,28,37}[random.nextInt(4)];
      LinearLayout rows=new LinearLayout(c,"rows");View heading=new View(c,"heading"), anchor=new View(c,"anchor"), other=new View(c,"other");
      EditText query=new EditText(c);query.focus=random.nextBoolean();
      Object co=construct(cat,new Class[]{LinearLayout.class,View.class},rows,random.nextBoolean()?heading:null);
      Object po=construct(play,new Class[]{Context.class,cat,EditText.class},c,co,query);
      Object it=construct(item,new Class[]{String.class,String.class,int.class},random.nextBoolean()?"id":null,"name",random.nextInt(4));
      if(random.nextBoolean())heading.tag=it;else if(random.nextBoolean()) heading.tag="wrong";
      Context.events.clear();
      switch(which) {
        case 0: { ViewGroup root=new ViewGroup(c,"root");for(int k=0;k<random.nextInt(7);k++){ViewGroup node=new ViewGroup(c,"g"+k);root.adopt(node);if(random.nextBoolean())node.adopt(new ScrollView(c,"s"+k));}
          View v=random.nextInt(4)==0?null:random.nextBoolean()?root:new ScrollView(c,"direct");
          return staticLeaf(cat,"find",new Class[]{View.class},v); }
        case 1: { Object result=staticLeaf(cat,"item",new Class[]{View.class},random.nextInt(5)==0?null:heading);return result==it?"item":result;}
        case 2: { if(random.nextBoolean())rows.adopt(anchor);return staticLeaf(cat,"row",new Class[]{View.class},random.nextInt(4)==0?heading:rows);}
        case 3: { instanceLeaf(cat,co,"clearHover",new Class[0]);Field f=cat.getDeclaredField("hovered");f.setAccessible(true);return f.get(co);}
        case 4: { ArrayList<View> list=new ArrayList<>();for(int i=0;i<random.nextInt(9);i++){View a=new View(c,"v"+i);a.tag=construct(item,new Class[]{String.class,String.class,int.class},random.nextBoolean()?"id"+i:null,"name",random.nextInt(4));list.add(a);}if(random.nextInt(5)==0)list.add(heading);
          return instanceLeaf(cat,co,"ids",new Class[]{List.class,int.class},random.nextInt(7)==0?null:list,random.nextInt(6)-1);}
        case 5: return staticLeaf(play,"breakdown",new Class[]{Context.class,boolean.class,boolean.class,int.class,int.class},random.nextInt(9)==0?null:c,random.nextBoolean(),random.nextBoolean(),random.nextInt(),random.nextInt());
        case 6: {if(random.nextBoolean())rows.adopt(heading);staticLeaf(play,"detach",new Class[]{View.class},random.nextInt(9)==0?null:heading);return heading.parent;}
        case 7: {instanceLeaf(play,po,"hideIme",new Class[0]);return query.focus;}
        case 8: {if(random.nextBoolean())rows.adopt(heading);rows.adopt(other);if(random.nextBoolean()) rows.adopt(anchor);instanceLeaf(play,po,"place",new Class[]{View.class,View.class},heading,anchor);return rows.children.toString();}
        case 9: {return instanceLeaf(play,po,"section",new Class[]{String.class},random.nextBoolean()?"title":null);}
        case 10: {Object view=construct(card,new Class[]{Context.class},c);int width=random.nextInt(),height=random.nextInt();
          if(!direct)call(card,view,"onMeasure",new Class[]{int.class,int.class},width,height);
          else {int spec=(Integer)call(helper,null,"cardHeightSpec",new Class[]{FrameLayout.class,int.class},view,width);((FrameLayout)view).fixtureMeasure(width,spec);}
          return ((FrameLayout)view).measured;}
        default: throw new AssertionError();
      }
    }
    String result(long seed,int which){
      String result;try{Object v=execute(seed,which);result="ok:"+String.valueOf(v);}catch(Throwable e){result="exception:"+e.getClass().getName();}
      return result+"|"+Context.events;
    }
  }
  public static void main(String[] args)throws Exception {
    Runner old=new Runner(args[0],false), bridge=new Runner(args[1],false), direct=new Runner(args[1],true);
    long comparisons=0,exceptions=0;Random r=new Random(0x279cafeL);
    for(int method=0;method<11;method++)for(int i=0;i<3000;i++){
      long seed=r.nextLong();String a=old.result(seed,method),b=bridge.result(seed,method),c=direct.result(seed,method);
      if(!a.equals(b)||!a.equals(c))throw new AssertionError("method="+method+" seed="+seed+" old="+a+" bridge="+b+" direct="+c);
      comparisons+=2;if(a.startsWith("exception:"))exceptions+=2;
    }
    System.out.println("PASS actual old/new eleven list layout leaves "+comparisons+" comparisons; "+exceptions+" expected exception comparisons; exact state and boundary call order");
  }
}
