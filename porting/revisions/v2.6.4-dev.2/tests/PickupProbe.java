package e.e.a.internal.survival;
/** Per identical isolated track, one 6-XP badge. Does not mix XP from distance, floor or kills. */
public final class PickupProbe {
 public static void main(String[] args) {
  boolean updated=Integer.parseInt(args[0])==2;
  for(int magnet:new int[]{0,5}){
   int full=0,partial=0,miss=0,total=0;
   for(int x:new int[]{42,72,105,128,162,204,270,370,470})for(int height:new int[]{0,20,40,60,80,110,140,175}){
    Run r=new Run(971,0);r.progress.passives[20]=magnet;Run.Obj g=r.spawn(r.gems,updated?2:0,x,r.ry-height);g.power=6;
    for(int t=0;t<450&&g.live;t++)r.progress.step();
    if(g.live)throw new AssertionError("never despawned");
    if(r.xp==6)full++;else if(r.xp==2)partial++;else if(r.xp==0)miss++;else throw new AssertionError(r.xp);
    total+=r.xp;
   }
   System.out.println("version="+args[0]+" magnet="+magnet+" full="+full+" third="+partial+" lost="+miss+" XP="+total+"/432");
  }
 }
}
