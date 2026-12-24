package e.e.a.internal.survival;
import e.e.a.internal.survival.Run.Obj;
/** Smoke check rather than universal proof: identical natural director and standard, unequipped rider. */
public final class GeneratedCourseGate {
 private static final int WARN_LEAD=15;
 static int contacts,shots,terrain,genuine,tries,worst,failed;
 static boolean walk(int ar,int seed,int offset,int second,boolean high,boolean record)throws Exception {
  Run r=new Run(seed,0);r.area=ar;r.distance=1110;r.ry=r.world.floor(r.rx)-World.RIDER_RADIUS;r.speed=154;
  WorldGate.set(r.world,"lastSector",1);WorldGate.set(r.world,"nextElite",100000);
  WorldGate.set(r.world,"beat",seed&3);WorldGate.set(r.world,"tileWait",1);
  int cd=0,airTo=-1;boolean didShoot=false,tile=false,combo=false,body=false;
  for(int tick=0;tick<280;tick++){
   if(r.grounded&&cd<=0&&offset>0){
    boolean risk=false;
    for(Obj e:r.enemies)if(r.world.warning(e)&&e.kind>=22&&e.kind<30&&e.last<=WARN_LEAD&&Math.abs(e.b-r.ry)<32){risk=true;break;}
    for(Obj e:r.enemies)if(e.live&&e.x>r.rx-8&&e.x<r.rx+offset+18&&Math.abs(e.y-r.ry)<e.r+29){risk=true;break;}
    for(Obj s:r.enemyShots)if(s.live&&s.x>r.rx-8&&s.x<r.rx+offset+16&&Math.abs(s.y-r.ry)<s.r+27){risk=true;break;}
    for(Obj t:r.world.terrain)if(t.live&&(t.kind==4||t.kind==8||t.kind==5&&t.y>r.ry-34)&&t.x>r.rx-8&&t.x<r.rx+offset+14){risk=true;break;}
    if(risk){r.world.releaseJump(high);cd=32;airTo=tick+second;}
   }else if(!r.grounded&&second>0&&airTo==tick)r.world.releaseJump(false);
   WorldGate.step(r);cd--;
   boolean any=false,b=false,h=false;
   for(Obj s:r.enemyShots)if(s.live&&s.x>r.rx-50&&s.x<r.rx+340){any=true;break;}
   for(Obj e:r.enemies)if(e.live&&e.x>r.rx-50&&e.x<r.rx+340){b=true;break;}
   for(Obj t:r.world.terrain)if(t.live&&t.x>r.rx-50&&t.x<r.rx+340){h=true;break;}
   didShoot|=any;body|=b;tile|=h;combo|=any&&b&&h;
   if(r.hp!=30&&!record)return false;
  }
  if(record){if(r.hp!=30)contacts++;if(didShoot)shots++;if(body&&tile)terrain++;if(combo)genuine++;}
  return r.hp==30;
 }
 static int replays;
 static int hitAt(int ar,int seed,int[] start,boolean[] high,int n)throws Exception {
  Run r=new Run(seed,0);r.area=ar;r.distance=1110;r.ry=r.world.floor(r.rx)-World.RIDER_RADIUS;r.speed=154;
  WorldGate.set(r.world,"lastSector",1);WorldGate.set(r.world,"nextElite",100000);
  WorldGate.set(r.world,"beat",seed&3);WorldGate.set(r.world,"tileWait",1);replays++;
  int next=0;
  for(int i=0;i<280;i++){if(next<n&&start[next]==i)r.world.releaseJump(high[next++]);WorldGate.step(r);if(r.hp!=30)return i;}
  return 280;
 }
 static boolean schedule(int ar,int seed,int[] starts,boolean[] high,int n,int from,int at)throws Exception{
  if(at>=280){System.out.print("timed-tap witness ticks:");
   for(int i=0;i<n;i++)System.out.print(" "+starts[i]+(high[i]?"H":"S"));System.out.println();return true;}
  if(n==starts.length||replays>=4000)return false;
  for(int early=7;early<=74;early+=4){int t=at-early;if(t<=from+7)continue;
   for(int h=0;h<2;h++){if(h==1&&t-from<12)continue;starts[n]=t;high[n]=h==1;int until=hitAt(ar,seed,starts,high,n+1);
    if(until>at+4&&schedule(ar,seed,starts,high,n+1,t,until))return true;
   }
  }
  return false;
 }
 public static void main(String[] args)throws Exception {
  for(int ar=0;ar<16;ar++)for(int j=0;j<4;j++){int seed=901+j*97;boolean pass=walk(ar,seed,-1,-1,false,true);int n=1;
   for(int d=24;!pass&&d<=114;d+=6)for(int s=-1;!pass&&s<48;s+=12)for(int h=0;!pass&&h<2;h++){pass=walk(ar,seed,d,s,h!=0,false);n++;}

   if(!pass){int[] seq=new int[8];boolean[] high=new boolean[8];replays=0;
    pass=schedule(ar,seed,seq,high,0,-1,hitAt(ar,seed,seq,high,0));n+=replays;
    if(pass)System.out.println("additional timed-tap witness: area="+(ar+1)+" seed="+seed+" schedules searched="+replays);
   }
   if(!pass){failed++;System.out.println("no no-hit route found in finite policy bank area="+ar+" seed="+seed);}
   tries+=n;worst=Math.max(worst,n);
  }
  System.out.println("64 generated terrain/combat encounters; base (no attacks/upgrades/HP refill) "+(64-failed)+" no-hit paths found; passive control hits="+contacts+"; terrain+body in observation window="+terrain+"; all three concurrent="+genuine+" shots seen="+shots+"; "+tries+" policies considered, max "+worst);
  if(failed>0||terrain!=64||genuine==0||contacts==0)throw new AssertionError("no-hit route or generator coverage missing");
 }
}
