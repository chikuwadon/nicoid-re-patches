package e.e.a.internal.survival;
import e.e.a.internal.survival.Run.Obj;

/** Cross-version same-seed terrain-only comparison; compile separately against each candidate's World.
 * Four deterministic runs per area. Limit the fixture to one sector; no combat, refill HP to count misses. */
public final class CourseComparison {
 public static void main(String[] args)throws Exception{
  int distinct=0,damage=0,parts=0,total=0;
  System.out.println("area\tparts\tkinds\tgroundReliefPx\tcruiseRangePxSec\tnoInputHits");
  for(int area=0;area<16;area++){
   int[] counts=new int[10];int hits=0;float lo=900,hi=0,min=900,max=0;
   for(int repeat=0;repeat<4;repeat++){
    Run r=new Run(901+repeat*97,0);r.area=area;r.distance=101;r.ry=r.world.floor(r.rx)-World.RIDER_RADIUS;
    WorldGate.set(r.world,"spawnWait",9999999);WorldGate.set(r.world,"nextElite",9999999);
    WorldGate.set(r.world,"tileWait",1);int[] serial=new int[r.world.terrain.length];
    for(int tick=0;tick<5100;tick++){
     if(r.distance>650)r.distance=101;
     WorldGate.step(r);if(r.hp<30){hits++;r.hp=30;}
     for(int i=0;i<serial.length;i++){Obj t=r.world.terrain[i];if(t.live&&t.serial!=serial[i]){counts[t.kind]++;serial[i]=t.serial;}}
     if(tick>90){float fy=r.world.floor(r.rx);lo=Math.min(lo,fy);hi=Math.max(hi,fy);min=Math.min(min,r.speed);max=Math.max(max,r.speed);}
    }
   }
   String mask="";int n=0;for(int i=0;i<10;i++)if(counts[i]>0){mask+=i;n+=counts[i];}
   distinct+=mask.length();damage+=hits;parts+=n;total+=4;
   System.out.println((area+1)+"\t"+n+"\t"+mask+"\t"+Math.round(hi-lo)+"\t"+Math.round(max-min)+"\t"+hits);
  }
  System.out.println("runs="+total+" ticks="+(total*5100)+" parts="+parts+" area-kind combinations="+distinct+" noInputHits="+damage+" (no combat; HP refilled; not a difficulty metric)");
 }
}
