package e.e.a.internal.survival;
import e.e.a.internal.survival.Run.Obj;
import java.util.HashSet;

/** Tests use the production input classification/physics/collision, not a parabola approximation.
 * Standard rider, no immunity, no shots from the player's weapon, no HP refill in passage trials. */
public final class CourseGate {
 static int checks,trials,damagingControls;
 static void ok(boolean b,String msg){if(!b)throw new AssertionError(msg);checks++;}
 static Run fixture(int area,int speed)throws Exception{
  Run r=WorldGate.lane(area);r.distance=speed==0?145:speed==1?1960:10600;
  WorldGate.set(r.world,"lastSector",(int)(r.distance/750));r.speed=speed==0?120:speed==1?175:220;return r;
 }
 static Run setup(int area,int beat,int speed,int mixed)throws Exception{
  Run r=fixture(area,speed);WorldGate.set(r.world,"beat",beat);Obj tile=r.world.offerBeat(252);
  if(mixed==3){ // negative control: synthetic solid wall exceeding every standard jump by construction
   tile.live=false;for(int a=0;a<=260;a+=20){Obj wall=r.world.addTile(Course.BEAM,238);wall.r=58;wall.a=a;}
  }else if(mixed>0){
   boolean air=mixed==1;int kind=air?12:0;r.world.spawnEnemy(kind,air?275:308);
   Obj shot=r.spawn(r.enemyShots,0,330,air?r.world.floor(r.rx)-14:r.world.floor(r.rx)-92);
   shot.r=6;shot.power=3;shot.vx=-170;shot.ttl=180;
  }
  return r;
 }
 // Strict no-damage passage is distinct from progression with a tank build.
 static boolean pass(int ar,int beat,int speed,int mixed,int at,int second,boolean high)throws Exception{
  Run r=setup(ar,beat,speed,mixed);int hp=r.hp;
  for(int i=0;i<144;i++){
   if(i==at||(at>=0&&second>0&&i==at+second))r.world.releaseJump(high);
   WorldGate.step(r);if(r.hp!=hp)return false;
  }
  return true;
 }
 static boolean solve(int ar,int beat,int speed,int mixed)throws Exception{
  trials++;if(pass(ar,beat,speed,mixed,-1,-1,false))return true;
  if(mixed!=3)damagingControls++;
  for(int delay=0;delay<=72;delay+=2)for(int second=-1;second<=45;second+=15)for(int k=0;k<2;k++){
   trials++;if(pass(ar,beat,speed,mixed,delay,second,k!=0))return true;
  }
  return false;
 }
 static void routes()throws Exception{
  HashSet<String> signatures=new HashSet<String>();int single=0,compound=0;
  for(int a=0;a<16;a++){String phrase="";for(int b=0;b<4;b++){int k=Course.motif(a,b);
    phrase+=k;for(int v=0;v<3;v++){ok(solve(a,b,v,0),"unreachable "+a+"/"+b+"/"+v);single++;}
    for(int c=1;c<=2;c++){ok(solve(a,b,1,c),"blocked compound "+a+"/"+b+"/"+c);compound++;}
   }ok(signatures.add(phrase),"repeated course phrase "+a);
  }
  ok(!solve(0,0,0,3),"impossible wall falsely accepted");
  System.out.println("CourseGate unupgraded: "+single+" terrain routes, "+compound+" terrain+body+projectile routes, "+damagingControls+" damaged no-input controls; "+trials+" input schedules; impossible wall rejected");
 }
 static void behaviors()throws Exception{
  Run d=fixture(12,0);Obj beam=d.world.addTile(Course.BEAM,d.rx);
  d.grounded=false;d.ry=beam.y;WorldGate.step(d);ok(d.hp==26,"energized beam did not hit");
  d=fixture(12,0);beam=d.world.addTile(Course.BEAM,d.rx);beam.age=124;d.grounded=false;d.ry=beam.y;
  WorldGate.step(d);ok(!d.world.activeTile(beam)&&d.hp==30,"disarmed beam has collision");
  d=fixture(7,0);Run free=fixture(7,0);d.world.addTile(Course.CEILING,d.rx+24);d.world.releaseJump(true);free.world.releaseJump(true);
  float headroom=0,clear=0;for(int i=0;i<42;i++){WorldGate.step(d);WorldGate.step(free);headroom=Math.max(headroom,d.world.floor(d.rx)-d.ry);clear=Math.max(clear,free.world.floor(free.rx)-free.ry);}
  ok(headroom+12<clear&&d.hp==30,"ceiling has no usable clearance");
  for(int ar:new int[]{3,5,6,10}){
   Run road=fixture(ar,0),plain=fixture(ar,0);road.speed=plain.speed=ar==6?220:140;road.world.addTile(Course.ROAD,road.rx+26);
   for(int t=0;t<28;t++){WorldGate.step(road);WorldGate.step(plain);}
   ok(Math.abs(road.speed-plain.speed)>4,"surface does not affect motion "+ar);
   if(ar==5||ar==10){Run wheel=fixture(ar,0);wheel.speed=140;wheel.world.addTile(Course.ROAD,wheel.rx+26);wheel.world.toggleWheelie();
    for(int t=0;t<28;t++)WorldGate.step(wheel);ok(wheel.world.wheelieActive()&&wheel.speed>road.speed+4,"front wheel unloads "+ar);}
  }
  Run r=fixture(8,0);WorldGate.set(r.world,"beat",0);Obj lava=r.world.offerBeat(490);
  ok(lava.kind==Course.POOL&&!r.world.canPlaceThreat(535,false)&&!r.world.canPlaceThreat(535,true),"terrain reservation");
  WorldGate.set(r.world,"beat",0);Obj other=r.world.offerBeat(590);
  ok(other.kind==0,"two unavoidable jump windows");r.area=9;WorldGate.step(r);
  ok(lava.ttl==9&&lava.b>5&&lava.b<11,"area change relabels in-flight lava");
  Run blocked=fixture(8,0);WorldGate.set(blocked.world,"beat",0);blocked.world.spawnEnemy(0,554);
  ok(blocked.world.offerBeat(470).kind==0,"existing threat doesn't protect escape lane");
  Run no=fixture(8,0);WorldGate.set(no.world,"beat",0);Obj shot=no.spawn(no.enemyShots,0,520,270);shot.vx=-120;
  ok(no.world.offerBeat(470).kind==0,"existing shot doesn't protect escape lane");
 }
 public static void main(String[] args)throws Exception{routes();behaviors();System.out.println("CourseGate PASS "+checks+" checks; fixture route tests are not human/device play or exhaustive enemy-combination proof");}
}
