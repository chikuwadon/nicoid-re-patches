package e.e.a.internal.survival;
import java.util.*;import java.io.*;import java.nio.file.*;
public class SpecGate {
 static int n;
 static void ck(boolean c,String m){if(!c)throw new AssertionError(m);n++;}
 static int find(String[] in,String label){for(int i=0;i<in.length;i++)if(in[i].equals(label))return i;return -1;}
 public static void main(String[]args)throws Exception{
 Set<String> ids=new HashSet<>();int[] counts=new int[5];Set<Integer> roster=new HashSet<>();
 for(String l:Files.readAllLines(Paths.get(args[0]),java.nio.charset.StandardCharsets.UTF_8)){String[] t=l.split("\t",-1);int i=Integer.parseInt(t[1]);
 switch(t[0]){
 case "weapon":counts[0]++;ck(Progress.WEAPON[i].equals(t[3])&&Progress.WEAPON_ID[i].equals(t[2])&&Progress.EVOLUTION[i].equals(t[5])&&Progress.PASSIVE[Progress.PAIR[i]].equals(t[4]),"recipe "+l);ck(ids.add(t[2])&&ids.add(Progress.EVOLUTION_ID[i]),"weapon id");break;
 case "passive":counts[1]++;ck(Progress.PASSIVE[i].equals(t[2])&&ids.add(Progress.PASSIVE_ID[i]),"passive "+l);break;
 case "ultimate":counts[2]++;ck(Progress.ULTIMATE[i].equals(t[2])&&ids.add(Progress.ULTIMATE_ID[i])&&Progress.EVOLUTION[Progress.ULT_A[i]].equals(t[3])&&Progress.EVOLUTION[Progress.ULT_B[i]].equals(t[4]),"fusion "+l); break;
 case "enemy":counts[3]++;ck(World.ENEMY[i].equals(t[3])&&RecordBook.EIDS[i].equals(t[2])&&ids.add(t[2]),"enemy "+l);WorldDefs.Enemy e=WorldDefs.ENEMIES[i];ck(e.hp>0&&e.travel>0&&e.radius>0&&e.xp>0&&e.damage>0,"enemy data");break;
 case "area":counts[4]++;ck(World.AREA[i].equals(t[2])&&ids.add(RecordBook.AIDS[i]),"area "+l);WorldDefs.Area a=WorldDefs.AREAS[i];ck(World.ENEMY[a.boss].equals(t[3].replace("（変種）",""))&&a.weatherMask!=0&&a.tiles!=0&&a.gravity>0&&a.roster.length>0,"area boss/elements "+l);for(int k:a.roster){ck(k>=0&&k<50,"area roster");roster.add(k);}break;
 }}
 ck(Arrays.equals(counts,new int[]{30,30,8,60,16})&&ids.size()==174,"174 definition coverage");for(int i=0;i<44;i++)ck(roster.contains(i),"regular enemy absent "+i);
 for(int q=0;q<30;q++){
  Run r=new Run(1706+q,q);r.progress.weapons[q]=8;r.pendingChests=1;r.progress.step();
  String evo=Progress.EVOLUTION[q];ck(index(r,"進化　"+evo+"\n")==-1,"without passive "+q);r.progress.choose(0);r.progress.passives[Progress.PAIR[q]]=1;r.pendingChests=1;r.progress.step();
  int j=index(r,"進化　"+evo+"\n");ck(j>=0,"recipe absent "+q);int gen=r.progress.generation(), held=r.progress.passives[Progress.PAIR[q]];ck(r.progress.choose(j,gen)&&!r.progress.choose(j,gen)&&r.progress.weapons[q]==9&&r.progress.passives[Progress.PAIR[q]]==held&&r.progress.seenEvolutions[q],"in-place, retained passive, no stale double grant "+q);
 }
 for(int k=0;k<8;k++){
  int a=Progress.ULT_A[k],b=Progress.ULT_B[k];Run r=new Run(2047+k,a);r.progress.weapons[a]=9;r.progress.weapons[b]=9;r.progress.seenWeapons[a]=r.progress.seenWeapons[b]=true;r.pendingChests=1;r.progress.step();
  int ix=index(r,"合成　"+Progress.ULTIMATE[k]+"\n");boolean alt=false;for(String o:r.progress.choices())alt|=!o.startsWith("合成");ck(ix>=0&&alt,"optional fusion "+k);int slots=r.progress.weaponCount();ck(r.progress.choose(ix)&&r.progress.ultimates[k]&&r.progress.weaponCount()==slots-1&&r.progress.weapons[a]==0&&r.progress.weapons[b]==0,"fusion inventory "+k);
 }
 Run r=new Run(77,0);r.progress.addXp(35);r.progress.step();int tok=r.progress.generation();
 ck(r.state==Run.CHOICE&&r.level==2&&r.progress.neededXP()==24,"xp level2");ck(r.progress.reroll(tok)&&!r.progress.choose(0,tok)&&r.rerolls==1,"reroll invalidate");
 tok=r.progress.generation();ck(r.progress.choose(0,tok)&&r.state==Run.CHOICE&&r.level==3&&!r.progress.choose(0,tok),"multi level stale");
 ck(r.progress.choose(0)&&r.state==Run.PLAY&&r.xp==1,"sequential rewards");System.out.println("Definition/reference/qualified chest + fusion PASS "+n+" checks (174 independent spec IDs, 30 recipe positives/negatives, 8 optional fusions)");
 }
 static int index(Run r,String prefix){String[] x=r.progress.choices();for(int i=0;i<x.length;i++)if(x[i].startsWith(prefix))return i;return -1;}
}
