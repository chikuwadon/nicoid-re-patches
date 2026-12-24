package e.e.a.internal.survival;
import java.util.*;
public class CurveProbe {
 static final int[] bounds={300,1000,2500,5000,7000},starters={0,1,5,10,15,20,23,25,28,29};
 static int deathKind(Run r){try{return r.getClass().getField("lastDamageKind").getInt(r);}catch(Exception ignored){return -1;}}
 static boolean skilled;
 static String build(Run r){
  StringBuilder s=new StringBuilder();
  for(int i=0;i<30;i++)if(r.progress.weapons[i]>0)s.append(Progress.WEAPON_ID[i]).append(':').append(r.progress.weapons[i]).append(';');
  for(int i=0;i<8;i++)if(r.progress.ultimates[i])s.append(Progress.ULTIMATE_ID[i]).append(';');
  for(int i=0;i<30;i++)if(r.progress.passives[i]>0)s.append(Progress.PASSIVE_ID[i]).append(':').append(r.progress.passives[i]).append(';');return s.toString();
 }
 static boolean answer(Run r,int starter){
  String[] choices=r.progress.choices();int at=0,best=-1;
  for(int i=0;i<choices.length;i++){
   String s=choices[i];int v=0;
   if(s.startsWith("進化")||s.startsWith("合成"))v=100;else if(skilled&&r.progress.weaponCount()==1&&r.level<=4&&s.startsWith("新規　")&&(s.contains("弾　")||s.contains("シールド　")||s.contains("誘導ミサイル　")||s.contains("回転チェーン　")||s.contains("落雷　")||s.contains("レーザー　")||s.contains("スパイク　")||s.contains("設置タレット　")||s.contains("回転ブレード　")||s.contains("ドローン　")))v=93;
   else if(s.contains(Progress.WEAPON[starter]+"　"))v=90;
   else if(s.contains(Progress.PASSIVE[Progress.PAIR[starter]]+"　")&&r.progress.passives[Progress.PAIR[starter]]==0)v=85;
   else if(s.contains("ライフ回復　")||s.contains("アーマー　"))v=46;
   else if(s.contains("誘導ミサイル　")||s.contains("回転チェーン　")||s.contains("着地衝撃波　")||s.contains("落雷　")||s.contains("ドローン　"))v=36;
   else if(s.startsWith("強化"))v=23;
   if(v>best){best=v;at=i;}
  }return r.progress.choose(at);
 }
 static void run(int which,int seed,int starter,boolean play){
  Run r=new Run(seed,starter);int band=0,first=-1,ev=-1,td=0,cd=0,h=0,kl=0,ct=0,sum=0,peak=0,k0=0,minhp=30;
  while(r.state!=Run.OVER&&r.distance<7000){
   if(r.state!=Run.PLAY){if(!answer(r,starter))throw new AssertionError();continue;}
   int hp=r.hp; boolean danger=false;
   if(play){
    for(Run.Obj e:r.enemies)if(e.live&&Math.abs(e.x-r.rx-37)<53&&Math.abs(e.y-r.ry)<e.r+30)danger=true;
    for(Run.Obj b:r.enemyShots)if(b.live&&Math.abs(b.x-r.rx-32)<53&&Math.abs(b.y-r.ry)<b.r+30)danger=true;
    for(Run.Obj o:r.world.terrain)if(o.live&&(o.kind==4||o.kind==8||o.kind==9)&&o.x>r.rx+6&&o.x<r.rx+60)danger=true;
    boolean hard=false;
    if(skilled){
     for(Run.Obj e:r.enemies)if(e.live){
      if(r.world.warning(e)&&e.last<=16&&Math.abs(r.world.targetY(e)-r.ry)<55){danger=true;hard=true;}
      if(e.x<r.rx&&r.rx-e.x<68&&e.age>44&&Math.abs(r.ry-e.y)<28){danger=true;}
     }
     if(cd<=0&&!r.grounded&&r.vy>40&&danger){r.world.releaseJump(false);cd=24;}
    }
    if(cd<=0&&r.grounded&&danger){r.world.releaseJump(hard);td=40;cd=36;}
    if(r.grounded&&r.ticks%240==100)r.world.toggleWheelie();
    r.hold(false);cd--; // Touch adapter commits short/high jump on release; no synthetic held-state lift.
   }
   r.step();
   if(r.hp<hp){h++;if(first<0)first=(int)r.distance;}
   if(ev<0)for(boolean k:r.progress.seenEvolutions)if(k){ev=(int)r.distance;break;}
   if(r.ticks%15==0){int n=0;for(Run.Obj o:r.enemies)if(o.live&&o.x>=0&&o.x<=500)n++;ct++;sum+=n;peak=Math.max(peak,n);}
   minhp=Math.min(minhp,r.hp);
   if(r.distance>=bounds[band]||r.state==Run.OVER){
   System.out.println(which+","+seed+","+starter+","+play+","+band+","+ct+","+sum+","+peak+","+h+","+(r.kills-k0)+","+(int)r.distance+","+r.level+","+r.bossKills+","+first+","+ev+","+(r.state==Run.OVER)+","+minhp+","+r.ticks+","+((r.state==Run.OVER)?deathKind(r):-1)+","+build(r));
   band++;k0=r.kills;ct=sum=peak=h=0;minhp=r.hp;
   }
  }
 }
 public static void main(String[] args){
 System.out.println("build,seed,starter,reactive,band,samples,visSum,visPeak,hits,kills,metres,level,bosses,firstHitM,evolutionM,dead,minHP,tick,deathCause,buildIds");
 skilled=args.length>1;
 for(int i=0;i<6;i++)for(int st:starters)for(int p=skilled?1:0;p<2;p++)run(Integer.parseInt(args[0]),317+1507*i,st,p==1);
 }
}
