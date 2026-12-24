package e.e.a.internal.survival;
import java.util.*;import java.lang.management.*;import java.lang.invoke.*;
/** Bounded 60s maximum-pool fixture. Product code remains unchanged.
 * Refill is external to measurement. Reflectively call the real pooled shot constructor, not a fake collider. */
public class PeakGate {
 static void ck(boolean b,String msg){if(!b)throw new AssertionError(msg);}
 static int count(Run.Obj[] a){int n=0;for(Run.Obj o:a)if(o.live)n++;return n;}
 public static void main(String[] args)throws Throwable{
  Run r=new Run(8241,0);Arrays.fill(r.progress.weapons,0);for(int i:new int[]{2,7,8,14,17,29})r.progress.weapons[i]=9;for(int i:new int[]{3,6,15,20,22,24})r.progress.passives[i]=5;
  java.lang.reflect.Method m=Combat.class.getDeclaredMethod("make",int.class,int.class,float.class,float.class,float.class,float.class,int.class,int.class,int.class,int.class);m.setAccessible(true);MethodHandle make=MethodHandles.lookup().unreflect(m).bindTo(r.combat);
  java.lang.management.ThreadMXBean vm=ManagementFactory.getThreadMXBean();com.sun.management.ThreadMXBean tx=(com.sun.management.ThreadMXBean)vm;tx.setThreadAllocatedMemoryEnabled(true);
  int len=3600;long measured=0,bytes=0;long[] timings=new long[len];long warm=1500;
  for(int k=0;k<len+warm;k++){while(r.state==Run.CHEST||r.state==Run.CHOICE)r.progress.choose(0);r.hp=r.maxHp;
   for(int j=0;j<80;j++)if(!r.enemies[j].live){Run.Obj e=r.world.spawnEnemy((j*7)%44,85+j*6);e.hp=e.power=50000;}
   for(int j=0;j<80;j++)if(!r.enemyShots[j].live){Run.Obj e=r.spawn(r.enemyShots,0,270+j*4,160+(j%9)*2);e.vx=-20;e.ttl=20+j;e.r=6;e.power=1;}
   for(int j=0;j<160;j++)if(!r.shots[j].live){int got=(int)make.invokeExact(2,Combat.AREA,(float)(100+j*3),(float)(252+(j%3)*12),37f,5f,31+j%19,0,12,200);ck(got==j,"shot pool");}
   for(int j=0;j<80;j++)if(!r.gems[j].live){Run.Obj g=r.spawn(r.gems,0,405+j*3,200);g.power=1;g.r=6;}
   for(int j=0;j<120;j++)if(!r.fx[j].live){Run.Obj f=r.spawn(r.fx,4,355+j,200);f.r=5;f.ttl=16+j%9;f.mode=Combat.AREA;}
   if(k==warm)ck(count(r.enemies)==80&&count(r.shots)==160&&count(r.enemyShots)==80&&count(r.gems)==80&&count(r.fx)==120,"full initialized");
   long old=tx.getThreadAllocatedBytes(Thread.currentThread().getId()),t=System.nanoTime();r.step();long elapsed=System.nanoTime()-t,delta=tx.getThreadAllocatedBytes(Thread.currentThread().getId())-old;
   if(k>=warm){timings[k-(int)warm]=elapsed;bytes+=delta;measured++;}
  }
  Arrays.sort(timings);ck(r.combat.contacts>0&&r.combat.saturated>0&&r.ticks==len+warm,"real damage and saturation");
  System.out.println("Peak simulation PASS 80 enemies/80 enemy projectiles/160 attack entities/80 pickups/120 effects; 1500 warm + "+measured+" measured ticks; p50="+timings[len/2]/1000+" p95="+timings[len*95/100]/1000+" p99="+timings[len*99/100]/1000+" microseconds; thread allocations="+bytes+" bytes over measured step() calls; contacts="+r.combat.contacts+" saturated spawns="+r.combat.saturated+" (host JVM only; fixture refill/menus/render/device excluded)");
 }
}
