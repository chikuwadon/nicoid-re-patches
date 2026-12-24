package e.e.a.internal.survival;
import android.content.*;import java.util.*;
public class ClockStorageGate {
 static int n;
 static void must(boolean c,String k){if(!c)throw new AssertionError(k);n++;}
 static int loops(int hz,int seconds){GameClock g=new GameClock();int ticks=0;for(long i=0;i<=(long)hz*seconds;i++)ticks+=g.steps(i*1000000000L/hz);return ticks;}
 static class Box implements SharedPreferences {
  final Map<String,Object> value=new HashMap<>();int applied,edits;
  public Map<String,?> getAll(){return new HashMap<>(value);}
  public Editor edit(){edits++;return new Editor(){
   final Map<String,Object> v=new HashMap<>();
   public Editor putInt(String k,int d){v.put(k,d);return this;}public Editor putLong(String k,long d){v.put(k,d);return this;}
   public Editor putString(String k,String d){v.put(k,d);return this;}public Editor putStringSet(String k,Set<String> d){v.put(k,new HashSet<>(d));return this;}
   public void apply(){applied++;value.putAll(v);}
  };}
 }
 static class Store extends Context {
  final Box b=new Box(); public SharedPreferences getSharedPreferences(String name,int mode){must(name.equals("bike_survival_records_v1")&&mode==0,"touched classic or public file");return b;}
 }
 public static void main(String[]a){
  for(int hz:new int[]{30,60,72,90,120,144,240})must(loops(hz,1800)==108000,"clock="+hz);
  GameClock g=new GameClock();must(g.steps(0)==0&&g.steps(130000000000L)<=6,"long gap");g.clear();must(g.steps(300000000000L)==0&&g.steps(300000000000L)==0,"resume");must(g.steps(1)==0&&g.steps(16666668)==1,"backwards");
  Store s=new Store();RecordBook b=new RecordBook(s);must(b.starterIndex()==0&&b.runs==0&&b.best==0,"new");
  s.b.value.put("best",-8);s.b.value.put("runs","12");s.b.value.put("discovered",new HashSet<>(Arrays.asList("w:shot",33)));s.b.value.put("starter","!bad-id");
  b=new RecordBook(s);must(b.seen("w:shot")&&b.starterIndex()==0&&b.best==0&&b.runs==0,"invalid types and starter");
  Run r=new Run(9,0);r.distance=155f;r.level=7;r.kills=5;r.bossKills=1;r.area=3;r.seenAreas[3]=true;r.seenEnemies[59]=true;b.finish(r);
  must(s.b.edits==1&&s.b.applied==1,"atomic batch");RecordBook c=new RecordBook(s);
  must(c.best==155&&c.runs==1&&c.totalKills==5&&c.totalBoss==1&&c.totalMetres==155&&c.maxLevel==7,"roundtrip stats");must(c.seen("E60")&&c.seen("A04")&&c.seen("w:shot")&&c.bestEquipment.contains("w:shot")&&c.bestArea.equals("A04"),"stable id join");
  r.distance=38;r.level=2;c.finish(r);c=new RecordBook(s);must(c.runs==2&&c.best==155&&c.maxLevel==7&&c.totalMetres==193,"best not overwritten");
  c.starter(29);must(new RecordBook(s).starterIndex()==29,"nondefault starter");
  s.b.value.put("schema",999L);Map<String,Object> old=new HashMap<>(s.b.value);RecordBook future=new RecordBook(s);future.starter(2);future.finish(r);must(old.equals(s.b.value),"did not downgrade");
  s.b.value.put("schema",1);s.b.value.put("runs",Integer.MAX_VALUE);s.b.value.put("metres",Long.MAX_VALUE-1);c=new RecordBook(s);c.finish(r);c=new RecordBook(s);must(c.totalMetres==Long.MAX_VALUE&&c.runs==Integer.MAX_VALUE,"saturation");
  System.out.println("Clock and storage PASS ("+n+" assertions; seven refresh rates x 30 simulated min; in-memory SharedPreferences contract, no device I/O)");
 }
}
