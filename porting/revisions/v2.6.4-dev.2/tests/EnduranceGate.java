package e.e.a.internal.survival;
import java.util.*;
/** JVM experiment only: balanced first-life runs and explicitly assisted endurance runs are separate. */
public final class EnduranceGate {
 static long assertions,steps,metricRuns; static int maxE,maxP,maxS,maxG,maxF; static boolean[] allEnemy=new boolean[60],allArea=new boolean[16];
 static void ck(boolean c,String s){if(!c)throw new AssertionError(s);assertions++;}
 static int live(Run.Obj[] a){int n=0;for(Run.Obj o:a)if(o.live){n++;if(!(Float.isFinite(o.x)&&Float.isFinite(o.y)&&Float.isFinite(o.vx)&&Float.isFinite(o.vy)&&Float.isFinite(o.hp)&&Float.isFinite(o.r)&&o.r>=0))throw new AssertionError("invalid pooled obj "+o.kind);}return n;}
 static long hash(Run r){long s=17;long[] fixed={r.ticks,Float.floatToIntBits(r.distance),r.hp,r.level,r.xp,r.rerolls,r.kills,r.bossKills,Float.floatToIntBits(r.ry),r.area,r.state,Arrays.hashCode(r.progress.weapons),Arrays.hashCode(r.progress.passives),Arrays.hashCode(r.progress.ultimates)};for(long x:fixed)s=s*31+x;
  for(Run.Obj[] arr:new Run.Obj[][]{r.enemies,r.enemyShots,r.shots,r.gems,r.fx})for(Run.Obj o:arr)if(o.live){s=s*31+o.kind;s=s*31+o.age;s=s*31+Float.floatToIntBits(o.x);s=s*31+Float.floatToIntBits(o.y);s=s*31+Float.floatToIntBits(o.hp);}return s;}
 static void consistency(Run r) {
  ck(Float.isFinite(r.distance)&&Float.isFinite(r.ry)&&Float.isFinite(r.vy)&&Float.isFinite(r.speed)&&r.distance>=0&&r.hp<=r.maxHp&&r.hp>=0&&r.area>=0&&r.area<16,"invalid runner");
  maxE=Math.max(maxE,live(r.enemies));maxS=Math.max(maxS,live(r.enemyShots));maxP=Math.max(maxP,live(r.shots));maxG=Math.max(maxG,live(r.gems));maxF=Math.max(maxF,live(r.fx));
  int w=0,p=0;for(int rank:r.progress.weapons){ck(rank>=0&&rank<=9,"weapon level");if(rank>0)w++;}
  for(boolean u:r.progress.ultimates)if(u)w++;
  for(int level:r.progress.passives){ck(level>=0&&level<=5,"passive rank");if(level>0)p++;}
  ck(w>=1&&w<=6&&p<=6,"inventory bounds");
 }
 static void decision(Run r,int seed) {
  int loops=0;
  while(r.state==Run.CHOICE||r.state==Run.CHEST) {
   ck(++loops<256,"unbounded choices");String[] a=r.progress.choices(); int before=r.state;
   ck(a!=null&&a.length>=1&&a.length<=5,"offer size="+(a==null?-1:a.length));
   ck(before!=Run.CHOICE||a.length>=3,"minimum three choices");
   ck(new HashSet<>(Arrays.asList(a)).size()==a.length,"duplicate option");
   for(String label:a)ck(label!=null&&!label.trim().isEmpty(),"empty choice");
   long frozen=hash(r);r.step();r.jump();r.step();ck(hash(r)==frozen,"choice advances simulation");ck(!r.progress.choose(-1)&&!r.progress.choose(a.length+1),"out of bounds index");
   int ix=(int)Math.floorMod((long)seed+r.level*41L+r.kills*17L,a.length);ck(r.progress.choose(ix),"rejected valid choice");
   if(r.state==Run.PLAY)ck(!r.progress.choose(ix),"double-awarded");
  }
 }
 static long drive(int seed,int starter,int n,boolean assisted,boolean perf) {
  Run r=new Run(seed,starter);ck(r.area==0&&r.rerolls==2&&r.progress.weapons[starter]==1,"spawn");
  boolean[] areas=new boolean[16],e=new boolean[60];float old=0;int choiceChecks=0;long[] nanos=new long[perf?n:1];int nTimes=0;
  for(int t=0;t<n;t++){
   if(r.state==Run.OVER)break;
   if(r.state!=Run.PLAY){decision(r,seed);choiceChecks++;}
   if(r.state!=Run.PLAY)throw new AssertionError("state "+r.state);
   if(assisted)r.hp=r.maxHp;
   // No privileged world state: timed jumps and ordinary press/release. Intentionally a simple bot, not human playtesting.
   if(t%121==10||t%163==11)r.jump();r.hold(t%121>=10&&t%121<32);
   if(t%547==4){r.pause();long frozen=hash(r);for(int j=0;j<17;j++){r.jump();r.hold(true);r.step();}ck(hash(r)==frozen&&!r.held,"pause freeze");r.resume();}
   long start=perf?System.nanoTime():0;r.step();if(perf)nanos[nTimes++]=System.nanoTime()-start;steps++;
   ck(r.distance>=old&&r.ticks==t+1,"distance/time backwards "+t);old=r.distance;
   if(t%64==0)consistency(r);
  }
  consistency(r);for(int i=0;i<r.seenEnemies.length;i++)allEnemy[i]|=r.seenEnemies[i];for(int i=0;i<r.seenAreas.length;i++)allArea[i]|=r.seenAreas[i];
  if(assisted)ck(r.ticks==n,"assisted did not run planned time");
  if(perf){Arrays.sort(nanos,0,nTimes);System.out.println("assisted simulation seed="+seed+" ticks="+r.ticks+" simulated seconds="+(r.ticks/60)+" distance="+(int)r.distance+" level="+r.level+" kills="+r.kills+" bosses="+r.bossKills+" tick p95(us)="+nanos[(int)(nTimes*.95)]/1000+" p99(us)="+nanos[(int)(nTimes*.99)]/1000+" (host JVM; excludes render, allocations for harness, menus, OS and input)");}
  if(!assisted&&perf==false&&metricRuns++<30)System.out.println("natural seed="+seed+" starter="+starter+" ticks="+r.ticks+" metres="+(int)r.distance+" level="+r.level+" kills="+r.kills+" boss="+r.bossKills+" state="+r.state);
  return hash(r);
 }
 public static void main(String[]args) {
  Run r=new Run(0,0);ck(r.enemies.length==80&&r.enemyShots.length==80&&r.shots.length==160&&r.gems.length==80&&r.fx.length==120,"pool limits");
  for(int i=0;i<30;i++)drive(9401+i*137,i,36000,false,false);
  for(int seed:new int[]{0,1,42,-11121314}){long h=drive(seed,seed&7,12000,true,false);ck(h==drive(seed,seed&7,12000,true,false),"non-deterministic "+seed);}
  for(int seed:new int[]{170234,321543,881994})drive(seed,seed%30,108000,true,true);
  ck(maxE<=80&&maxS<=80&&maxP<=160&&maxG<=80&&maxF<=120,"pool overflow");
  int ea=0,ee=0;for(boolean a:allArea)if(a)ea++;for(boolean b:allEnemy)if(b)ee++;
  System.out.println("Integrated PASS assertions="+assertions+" ticks="+steps+" seen enemy="+ee+"/60 area="+ea+"/16 observed peaks enemies="+maxE+" enemyShots="+maxS+" playerShots="+maxP+" gems="+maxG+" fx="+maxF);
 }
}
