package e.e.a.internal.survival;
import java.util.*;
/** Actual Run input/choice APIs only. This deliberately keeps assist/cheat state out of balance reports. */
public class PlayableGate {
 static int active,seenEvo,wins; static final int[] evoAt={Integer.MAX_VALUE,-1}, firstAt={Integer.MAX_VALUE,-1};
 static void game(long seed,int starter){
  Run r=new Run(seed,starter);String wanted=Progress.WEAPON[starter],pass=Progress.PASSIVE[Progress.PAIR[starter]];
  int evo=-1,first=-1,till=0,cd=0;float lastHp=30;int highestRank=1;
  for(int tick=0;tick<108000&&r.state!=Run.OVER;){
   if(r.state==Run.CHOICE||r.state==Run.CHEST){
    if(first<0)first=(int)r.distance;
    String[] choices=r.progress.choices();int score=-999,index=-1;
    for(int i=0;i<choices.length;i++){String s=choices[i];int v=0;
     if(s.startsWith("進化")||s.startsWith("合成"))v=150;
     else if(s.contains(wanted+"　"))v=100;
     else if(s.contains(pass+"　")&&r.progress.passives[Progress.PAIR[starter]]==0)v=92;
     else if(s.contains("ドローン　")||s.contains("落雷　")||s.contains("誘導ミサイル　"))v=75;
     else if(s.contains("回復")&&r.hp+5<r.maxHp)v=60;
     else if(s.contains("経験値増加")||s.contains("攻撃速度")||s.contains("幸運"))v=42;
     else if(s.startsWith("強化"))v=23;
     if(v>score){score=v;index=i;}
    }
    if(score<90&&r.progress.reroll())continue;
    if(!r.progress.choose(index))throw new AssertionError("offer invalid");continue;
   }
   boolean jump=false;
   for(Run.Obj e:r.enemies)if(e.live&&e.x>r.rx+4&&e.x<r.rx+94&&Math.abs(e.y-r.ry)<e.r+35)jump=true;
   for(Run.Obj b:r.enemyShots)if(b.live&&b.x>r.rx&&b.x<r.rx+80&&Math.abs(b.y-r.ry)<b.r+28)jump=true;
   for(Run.Obj o:r.world.terrain)if(o.live&&o.kind==4&&o.x>r.rx+12&&o.x<r.rx+72)jump=true;
   if(r.grounded&&cd<=0&&jump){r.jump();till=66;cd=42;}r.hold(till-->0);cd--;r.step();if(r.progress.weapons[starter]>highestRank)highestRank=r.progress.weapons[starter];if(evo<0)for(boolean v:r.progress.seenEvolutions)if(v){evo=(int)r.distance;break;}tick++;
  }
  if(evo>=0){seenEvo++;evoAt[0]=Math.min(evoAt[0],evo);evoAt[1]=Math.max(evoAt[1],evo);}if(first!=-1){firstAt[0]=Math.min(firstAt[0],first);firstAt[1]=Math.max(firstAt[1],first);}active++;if(r.bossKills>0)wins++;
  System.out.println("seed="+seed+" starter="+starter+" lifeTicks="+r.ticks+" distance="+(int)r.distance+" level="+r.level+" kills="+r.kills+" bosses="+r.bossKills+" bestStarterRank="+highestRank+" firstChoiceM="+first+" firstEvolutionM="+evo);
 }
 public static void main(String[]a){for(int i=0;i<48;i++)game(1011L+i*317,i%4==1?15:i%4==2?4:i%4==3?29:0);System.out.println("reactive unassisted runs="+active+" anyBoss="+wins+" anyEvolution="+seenEvo+" firstChoiceRangeM="+Arrays.toString(firstAt)+" firstEvolutionRangeM="+Arrays.toString(evoAt));}
}
