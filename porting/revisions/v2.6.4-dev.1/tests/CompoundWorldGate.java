package e.e.a.internal.survival;
import e.e.a.internal.survival.Run.Obj;
/** Search action timings against physically concurrent projectile/body/terrain samples, standard unupgraded rider. */
public final class CompoundWorldGate {
 public static void main(String[] args)throws Exception{
  int pass=0,injurable=0,tries=0,total=0;
  for(int a=0;a<16;a++)for(int kind=4;kind<=5;kind++)for(int variant=0;variant<2;variant++){
   boolean viable=false;boolean danger=false;
   for(int j=-1;j<70&&!viable;j+=3)for(int second=-1;second<47&&!viable;second+=12){
    Run r=WorldGate.lane(a);Obj tile=r.world.addTile(kind,260);int enemyKind=variant==0?0:12;
    r.world.spawnEnemy(enemyKind,variant==0?325:280);Obj b=r.spawn(r.enemyShots,0,326,variant==0?238:r.world.floor(r.rx)-13);
    b.vx=-172;b.vy=0;b.r=6;b.power=3;b.ttl=180;int hp=r.hp;
    for(int t=0;t<120;t++){
     if(t==j||(j>=0&&second>=0&&t==j+second))r.world.releaseJump(false);
     WorldGate.step(r);
    }
    if(j<0&&r.hp<hp)danger=true;
    if(r.hp==hp)viable=true;
    tries++;
   }
   total++;if(viable)pass++;else throw new AssertionError("No default escape for area="+a+" terrain="+kind+" fixture="+variant);
   if(danger)injurable++;
  }
  System.out.println("CompoundWorldGate PASS "+pass+"/"+total+" simultaneous terrain+enemy+enemy shot scenarios, "+injurable+" damaged a passive control, "+tries+" timing trials; sampled default-input reachability only");
 }
}
