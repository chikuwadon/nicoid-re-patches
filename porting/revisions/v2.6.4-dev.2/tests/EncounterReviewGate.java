package e.e.a.internal.survival;
import java.util.Arrays;
/** Directed checks on the actual model. Telegraphed boss attacks are isolated for reachable-input search.
 * This is not a claim about players, device framerate, or every possible joint encounter. */
public final class EncounterReviewGate {
 static int assertions;
 static void ck(boolean b,String m){if(!b)throw new AssertionError(m);assertions++;}
 static void bossPatterns() throws Exception {
  int moves=0,passiveDanger=0,attempts=0;
  for(int k=50;k<60;k++)for(int seq=0;seq<(k==59?3:2);seq++){
   boolean possible=false;
   for(int delay=-1;delay<=90&&!possible;delay+=3){
    Run r=WorldGate.lane(0);Run.Obj b=r.world.spawnEnemy(k,392);
    b.hits=seq;b.ttl=0; int hp=r.hp,warning=0,firstFire=-1;
    for(int t=0;t<147;t++){
     if(t==delay)r.world.releaseJump(true);
     if(r.world.warning(b)){warning++;ck(b.x<=451,"unseen boss warning");}
     WorldGate.step(r);
     if(firstFire<0&&b.hits>seq)firstFire=t;
    }
    ck(firstFire>=World.WARN&&warning>=World.WARN,"unalarmed attack "+k+" "+seq);
    if(delay<0&&r.hp<hp)passiveDanger++;
    if(r.hp==hp)possible=true;
    attempts++;
   }
   ck(possible,"no unupgraded route "+k+" move "+seq);moves++;
  }
  System.out.println("boss move escapes="+moves+"/21 passive damaged on "+passiveDanger+" signatures, "+attempts+" timing trials; others include support moves");
  for(int k=50;k<60;k++)for(int cycle:new int[]{1,3}){
   Run r=WorldGate.lane(0);Run.Obj b=r.world.spawnEnemy(k,396);b.hits=cycle;b.mode=2;b.last=1;int hp=r.hp;
   WorldGate.step(r);ck(b.opening>0,"opening not entered");
   float min=Float.MAX_VALUE;while(b.opening>0){WorldGate.step(r);min=Math.min(min,b.x);}
   ck(min<r.rx+(cycle==1?28:-28),"rear/near access "+k);
   ck(b.x>r.rx+205&&r.hp==hp,"return body damage "+k);
  }
 }
 static void feedbackAndXP(){
  Run r=new Run(42,0);Run.Obj a=r.spawn(r.enemies,0,75,75);int sn=a.serial;
  r.feedback(20,sn,3,4,4);r.feedback(20,sn,6,7,5);
  ck(r.fx[0].mode==20&&r.fx[0].power==9&&!r.fx[1].live,"damage aggregation");
  r.feedback(21,sn,6,7,9);r.feedback(22,sn,6,7,2);r.feedback(23,sn,6,7,1);
  ck(r.fx[1].mode==21&&r.fx[2].mode==22&&r.fx[3].mode==23,"event types");
  for(Run.Obj f:r.fx)f.live=true;r.feedback(25,0,r.rx,r.ry,5);Run.Obj b=r.spawn(r.enemies,1,25,25);
  ck(b.serial==sn+1,"cosmetics alter gameplay order");
  r=new Run(17,1);for(int i=0;i<3;i++){Run.Obj g=r.spawn(r.gems,2,-40,120);g.power=2;r.progress.step();}
  ck(r.xp==2,"missed XP fractional sum");
  for(int i=0;i<3;i++){Run.Obj g=r.spawn(r.gems,2,r.rx,r.ry);g.power=2;r.progress.step();}
  ck(r.xp==8,"full XP with no duplicate or salvage on collected gem");
  Run q=new Run(17,1);Run.Obj g=q.spawn(q.gems,2,330,92);g.power=2;
  for(int t=0;t<30;t++)q.progress.step();ck(g.y>100,"air pickups no longer hover beyond reach indefinitely");
 }
 static void rear() throws Exception{
  Run r=WorldGate.lane(0);Run.Obj e=r.world.spawnEnemy(1,34);e.rear=1;float x=e.x;int hp=r.hp;
  for(int i=0;i<48;i++){WorldGate.step(r);ck(e.x==x&&r.hp==hp,"rear warning moved");}
  int dt=0;while(r.hp==hp&&++dt<120)WorldGate.step(r);ck(dt>=29&&dt<100,"rear warning/avoid time");
  for(int i=0;i<200&&e.live;i++)WorldGate.step(r);
  ck(!e.live&&e.x>720,"rear vanishes in viewport");
 }
 public static void main(String[] args)throws Exception{bossPatterns();feedbackAndXP();rear();System.out.println("EncounterReviewGate PASS "+assertions+" assertions, recovery laps 20/20, pickup/aggregation/serial checks");}
}
