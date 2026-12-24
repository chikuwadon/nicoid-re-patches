package e.e.a.internal.survival;
import java.util.*;
public class FusionRouteGate {
 static int sampled,assisted,qualified,twins;
 static void trial(int seed,int pair,boolean help){
  int a=Progress.ULT_A[pair],b=Progress.ULT_B[pair],p=Progress.PAIR[a],q=Progress.PAIR[b];Run r=new Run(seed,a);int cool=0;int first=-1,second=-1;
  for(int t=0;t<108000&&r.state!=Run.OVER;){
   if(r.state!=Run.PLAY){if(r.state!=Run.CHOICE&&r.state!=Run.CHEST)throw new AssertionError();String[] list=r.progress.choices();int best=-1,score=-100;
    for(int i=0;i<list.length;i++){String s=list[i];int v=0;
     if(s.startsWith("合成　"+Progress.ULTIMATE[pair]+"\n"))v=1000;
     else if(s.startsWith("進化　"+Progress.EVOLUTION[a]+"\n")||s.startsWith("進化　"+Progress.EVOLUTION[b]+"\n"))v=900;
     else if(s.startsWith("新規　"+Progress.WEAPON[b]+"　"))v=600;
     else if(s.contains(Progress.PASSIVE[p]+"　")&&r.progress.passives[p]==0 ||s.contains(Progress.PASSIVE[q]+"　")&&r.progress.passives[q]==0)v=500;
     else if(s.contains(Progress.WEAPON[a]+"　"))v=410;else if(s.contains(Progress.WEAPON[b]+"　"))v=400;
     else if(s.contains("ライフ回復　")||s.contains("アーマー　"))v=240;
     else if(s.contains("経験値増加　"))v=220;
     else if(s.contains("ドローン　")||s.contains("落雷　"))v=190;
     else if(s.contains("攻撃力　")||s.contains("攻撃速度　"))v=170;
     else if(s.startsWith("強化　"))v=55;
     if(v>score){score=v;best=i;}
    }
    if(score<400&&r.rerolls>0&&r.progress.reroll())continue;if(!r.progress.choose(best))throw new AssertionError("selection");
    if(first<0&&(r.progress.seenEvolutions[a]||r.progress.seenEvolutions[b]))first=(int)r.distance;
    if(second<0&&r.progress.seenEvolutions[a]&&r.progress.seenEvolutions[b]){second=(int)r.distance;twins++;}
    if(r.progress.ultimates[pair]){
     if(help)assisted++;else qualified++;
     System.out.println("Fusion via actual growth/chests: seed="+seed+" pair="+pair+" HP_assisted="+help+" simulatedSec="+(r.ticks/60)+" distance="+(int)r.distance+" level="+r.level+" bossKills="+r.bossKills+" firstEvolutionM="+first+" secondEvolutionM="+second);return;
    }continue;
   }
   if(help)r.hp=r.maxHp;boolean jump=false;
   for(Run.Obj e:r.enemies)if(e.live&&e.x>r.rx+4&&e.x<r.rx+88&&Math.abs(e.y-r.ry)<e.r+28)jump=true;
   for(Run.Obj e:r.enemyShots)if(e.live&&e.x>r.rx&&e.x<r.rx+75&&Math.abs(e.y-r.ry)<e.r+28)jump=true;
   for(Run.Obj o:r.world.terrain)if(o.live&&o.kind==4&&o.x>r.rx+8&&o.x<r.rx+72)jump=true;
   if(r.grounded&&cool<=0&&jump){r.world.releaseJump(false);cool=36;}cool--;r.step();t++;
  }
 }
 public static void main(String[]args){
  int i;for(i=0;i<40&&qualified==0;i++){trial(1507+i*433,i%2==0?1:5,false);sampled++;}
  int hs=0;for(i=0;i<12&&assisted==0;i++){trial(271828+i*199,i%2==0?5:1,true);hs++;}
  if(qualified==0 || assisted==0)throw new AssertionError("integrated fusion not reached");
  System.out.println("Normal seeded fusion search "+qualified+"/"+sampled+" (stops at first success); HP-refill seeded search "+assisted+"/"+hs+"; two eligible evolved ingredients encountered="+twins+". Check availability, not a population estimate");
 }
}
