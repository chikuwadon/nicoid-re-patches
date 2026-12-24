package e.e.a.internal.survival;

import e.e.a.internal.survival.Run.Obj;

/** Fixed-step (60 Hz) world in logical screen pixels. Y grows down. All ticking storage is pooled. */
public final class World {
 public static final String[] ENEMY=WorldDefs.ENEMY, AREA=WorldDefs.AREA;
 public final Obj[] terrain=new Obj[16];
 public int weather; public boolean night;
 public static final float RIDER_RADIUS=14f;
 static final int WARN=42, RETREAT=60*24;
 private static final float[] WAVE=new float[512];
 static {for(int i=0;i<WAVE.length;i++)WAVE[i]=(float)Math.sin(i*Math.PI/256.0);}
 private final Run r;
 private float scroll,blend=1,previousFeet;
 private int previousArea,beat;
 private double metres;
 private int lastSector,nextElite=1,spawnWait=1,tileWait=210,boost,slush,poison,jumps,pendingBoss=-1,pendingElite=-1;
 private int attackGate,waveNo,skillTick=-120,cleanPasses;
 private boolean wasFast,manualWheelie;
 private int wheelieBend;
 private int windTicks,dustTicks;
 private static float wave(float a){int n=(int)Math.floor(a);float f=a-n;return WAVE[n&511]+(WAVE[(n+1)&511]-WAVE[n&511])*f;}
 private static float toward(float a,float b,float d){return a+Math.max(-d,Math.min(d,b-a));}
 private static float bounded(float x,float low,float hi){return Math.max(low,Math.min(hi,x));}
 public World(Run run){r=run;for(int i=0;i<terrain.length;i++)terrain[i]=new Obj();r.ry=floor(r.rx)-RIDER_RADIUS;}
 /** UP events are latched into Run's normal input slot; Run.pause clears all three variants. */
 public void releaseJump(boolean high){if(r.state==Run.PLAY&&r.jumpRequest==0){r.held=false;r.jumpRequest=high?2:1;}}
 public void toggleWheelie(){if(r.state==Run.PLAY&&r.grounded&&r.jumpRequest==0)r.jumpRequest=3;}
 public boolean wheelieActive(){return r.grounded&&(manualWheelie||wheelieBend>0);}
 public float groundY(float screenX){return floor(screenX);}
 public float floor(float screenX){
  // Wrap screen travel, never an unbounded float phase. Both harmonics share the wrap.
  float w=scroll+screenX,now=elevation(r.area,w);
  if(blend<1){float old=elevation(previousArea,w);now=old+(now-old)*blend;}
  return 314+now;
 }
 private static float elevation(int area,float w){
  float a=wave(w*.5f),b=wave(w*1.5f),shape;
  switch(area){
   case 2:shape=bounded(a*3,-1,1)+b*.15f;break;       // stepped streets, continuous bevels
   case 4:shape=(1-2*Math.abs(a))*1.6f+b*.22f;break;  // sharper ridgelines
   case 5:shape=a*.99f+wave(w)*.38f;break;             // asymmetric dune faces
   case 7:shape=a*.28f+b*.54f;break;
   case 8:shape=(Math.abs(a)*2-1)*1.22f+b*.22f;break;
   case 9:shape=a*.22f+b*.2f;break;                   // flat shore; wave/jetty parts carry relief
   case 11:shape=bounded(a*1.8f,-.85f,.85f)+b*.48f;break;
   case 12:shape=bounded(b*1.8f,-.7f,.7f)*.44f;break;
   case 15:shape=a+b*.54f;break;
   default:shape=a*.70f+b*.30f;
  }
  return WorldDefs.AREAS[area].amplitude*shape;
 }
 public boolean activeTile(Obj t){return t.live&&Course.on(t);}
 public boolean canPlaceThreat(float x,boolean flying){
  // Velocity varies by AI. Reserve a broad arrival interval, not just identical spawn positions.
  float d=x-r.rx;
  for(Obj t:terrain)if(t.live&&Course.hazard(t.kind)){
   float ahead=t.x-r.rx;if(ahead< -64)continue;
   float soon=Math.max(0,d)*.40f,late=Math.max(0,d)*1.55f;
   // Room to ride under high beams; exclude ground units that could force a jump into them.
   if(flying&&t.kind==Course.BEAM)continue;
   if(ahead+t.r+90>=soon&&ahead-t.r-90<=late)return false;
  }
  return true;
 }
 public boolean warning(Obj e){return e.live&&e.mode==1;}
 public float targetX(Obj e){return e.a;}
 public float targetY(Obj e){return e.b;}
 public boolean safe(){if(r.distance<42)return true;float phase=r.distance%750;return phase<32||phase>712;}
 public boolean canHit(Obj e){
  if(!e.live)return false;
  if(e.kind==3)return e.mode==2||e.aux%165>85;
  if(e.kind==38)return e.aux%142<101;
  return e.kind!=55||e.mode!=0||e.aux%220<155;
 }
 public float damageScale(Obj e,float sx,float sy){
  if(!canHit(e))return 0;
  switch(e.kind){
   case 30:return sx<e.x&&sy>e.y-e.r?.36f:1;
   case 31:return sy<e.y-2?.32f:1;
   case 33:case 46:return .70f;
   case 34:return e.aux%188<63?1.65f:.36f;
   case 35:return e.aux%167<67?.20f:1;
   case 59:return e.mode==2?1.65f:.70f;
   default:return 1;
  }
 }
 /** Package-visible deterministic setup for world tests and scripted encounters. */
 Obj spawnEnemy(int k,float x){
  if(k<0||k>=60)return null;WorldDefs.Enemy d=WorldDefs.ENEMIES[k];
  Obj e=r.spawn(r.enemies,k,x,floor(x)-d.radius-(d.flying?72:0));if(e==null)return null;
  e.r=d.radius;e.hp=e.power=d.hp*(1+Math.min(3,r.distance/10000));e.ttl=35+(k*11)%49;
  r.seenEnemies[k]=true;return e;
 }
 private int countCost(){int n=0;for(Obj e:r.enemies)if(e.live)n+=WorldDefs.ENEMIES[e.kind].cost;return n;}
 private boolean boss(){for(Obj e:r.enemies)if(e.live&&e.kind>=50)return true;return false;}
 private void sector(int s){
  previousArea=r.area;
  int count=0,chosen=r.area;
  for(int i=0;i<16;i++)if(i!=r.area&&WorldDefs.AREAS[i].available<=s&&r.rng.nextInt(++count)==0)chosen=i;
  r.area=chosen;r.seenAreas[chosen]=true;blend=0;lastSector=s;beat=(int)(r.seed>>>8)+s;
  int mask=WorldDefs.AREAS[chosen].weatherMask;weather=0;count=0;
  for(int i=0;i<5;i++)if((mask&(1<<i))!=0&&r.rng.nextInt(++count)==0)weather=i;
  night=(s%4==2||s%4==3)&&chosen!=3&&chosen!=7&&chosen!=12&&chosen!=14;
 }
 private void populate(){
  boolean protectedZone=safe();
  if(pendingBoss>=0&&!protectedZone&&!boss()){if(spawnEnemy(pendingBoss,748)!=null)pendingBoss=-1;}
  else if(pendingElite>=0&&!protectedZone){if(spawnEnemy(pendingElite,750)!=null)pendingElite=-1;}
  if(--spawnWait<=0){
   int tier=r.distance<300?0:r.distance<1000?1:r.distance<2500?2:r.distance<5000?3:4;
   boolean duel=boss(), rest=(int)(r.distance%500)>=410;
   int gap=duel?150:rest?96:Math.max(49,80-tier*7);
   spawnWait=gap*100/(100+8*r.progress.passives[26])+r.rng.nextInt(15);
   if(!protectedZone){
    waveNo++;int members=duel||rest?1:2+tier+(tier>1&&waveNo%4==0?2:0);
    int budget=duel?14:Math.min(63,9+tier*12);
    int[] choices=WorldDefs.AREAS[r.area].roster;
    int leader=choices[r.rng.nextInt(choices.length)];
    if(r.distance<180&&(leader>=22||special(leader)))leader=waveNo%2;
    boolean rearWindow=!duel&&!rest&&r.distance>=175&&waveNo%3==0&&!laneBusy()&&canPlaceThreat(r.rx-64,false);
    if(rearWindow)for(Obj e:r.enemies)if(e.live&&!WorldDefs.ENEMIES[e.kind].flying&&e.x>r.rx-44&&e.x<r.rx+92){rearWindow=false;break;}
    for(int j=rearWindow?1:0;j<members&&countCost()<budget;j++){
     // One low, approachable leader; supporting high/low alternating flight rows.
     // Avoid stacked foot-level contacts and leave space underneath every flight row.
     int k=leader, row=0;
     if(j>0){int start=r.rng.nextInt(choices.length);k=-1;
      for(int n=0;n<choices.length;n++){int c=choices[(start+n)%choices.length];if(c>=12&&c<=21){k=c;break;}}
      if(k<0)k=12;row=(j%2==1?1:2)+(j>=4?2:0);
     }
     boolean air=WorldDefs.ENEMIES[k].flying;
     float x=740+30*j;
     if(j==0&&!air){
      boolean room=canPlaceThreat(x,false);
      for(Obj e:r.enemies)if(e.live&&e.rear==0&&!WorldDefs.ENEMIES[e.kind].flying&&e.x>x-137){room=false;break;}
      if(!room)continue;
     }
     if(air&&!canPlaceThreat(x,true))continue;
     Obj e=spawnEnemy(k,x);
     if(e!=null&&row!=0){e.formation=row;e.y=floor(x)-e.r-72-row*25;}
    }
    // Telegraph a rear runner at the left edge. No teleport, warning persists then it advances.
    if(rearWindow){Obj e=spawnEnemy(waveNo%6==0?0:1,34);if(e!=null)e.rear=1;}
   }
  }
  // Reserve transition space before placing a mandatory hazard; project its arrival into the sector.
  if(--tileWait<=0){
   float arrival=(r.distance+(750-r.rx)/6f)%750;
   if(!protectedZone&&!boss()&&pendingBoss<0&&arrival>55&&arrival<665){
    offerBeat(748);
   }
   tileWait=145+r.rng.nextInt(58);
  }
 }
 Obj offerBeat(float x){
  int index=beat++,k=Course.motif(r.area,index);
  // Keep the signature phrase legible but use the original area's optional kit on the second turnaround.
  if((index&7)==7){
   int mask=WorldDefs.AREAS[r.area].tiles,n=0;
   for(int i=0;i<6;i++)if((mask&(1<<i))!=0&&r.rng.nextInt(++n)==0)k=i;
  }
  // Never force the rider off a spring into a low ceiling, or through two overlapping jump windows.
  // If the combat director already owns this approach, offer an optional upper/reward line instead.
  if(Course.hazard(k)||k==1||k==Course.CEILING){
   for(Obj t:terrain)if(t.live&&Math.abs(t.x-x)<240&&(Course.hazard(t.kind)||t.kind==1||t.kind==Course.CEILING)){k=0;break;}
  }
  if(Course.hazard(k)){
   for(Obj e:r.enemies)if(e.live){
    float travel=WorldDefs.ENEMIES[e.kind].travel;
    float ahead=(e.x-r.rx)*r.speed/Math.max(60,r.speed+travel);
    if(Math.abs(ahead-(x-r.rx))<126||(e.kind>=50&&x>r.rx)){k=0;break;}
   }
   for(Obj v:r.enemyShots)if(v.live&&v.x>r.rx&&Math.abs(v.x-x)<165){k=0;break;}
  }
  return addTile(k,x);
 }
 Obj addTile(int k,float x){
  Obj t=r.spawn(terrain,k,x,0);if(t==null)return null;
  t.ttl=r.area+1; // origin biome, never reread the next sector for an in-flight part
  t.r=k==1?26:k==4?14:k==5?16:k==Course.ROAD?68:k==Course.CEILING?58:k==Course.POOL?19:k==Course.BEAM?42:53;
  t.a=k==0?48:k==2?41:k==3?46:k==5?82:k==Course.CEILING?80:k==Course.BEAM?68:0;
  if(k==0&&r.area==2){t.r=54;t.a=53;}
  if(k==2&&r.area==11){t.r=46;t.a=40;}
  if(k==3&&(r.area==9||r.area==13))t.a=r.area==9?32:51;
  if(k==Course.POOL)t.b=9;
  t.y=floor(x)-t.a-(k==4?17:k==Course.POOL?t.b:0);return t;
 }
 private void tiles(){
  for(Obj t:terrain)if(t.live){
   int area=t.ttl-1;t.age++;t.x-=r.speed/60;float h=floor(t.x)-t.a;
   if(t.kind==3)h+=(area==9?6:area==13?16:11)*wave(t.age*(area==9?2.0f:2.4f));
   if(t.kind==2&&t.mode!=0){t.last++;if(t.last>26)h+=Math.min(160,(t.last-26)*(area==11?3:2.1f));}
   if(t.kind==4){h-=17;if(area==2)t.x-=.7f;}
   if(t.kind==5&&(area==4||area==7||area==14)){
    if(t.x<r.rx+145){t.b=Math.min(66,t.b+1.4f);h+=t.b;}
   }
   if(t.kind==5)h+=17*wave(t.age*2f);
   if(t.kind==Course.POOL){t.b=area==9?8+8*wave(t.age*3f):8+2*wave(t.age*3f);h-=t.b;}
   t.y=h;if(t.x< -90)t.live=false;
  }
 }
 private void player(){
  WorldDefs.Area a=WorldDefs.AREAS[r.area];int[] p=r.progress.passives;
  if(wheelieBend>0)wheelieBend--;
  if(r.jumpRequest==3&&r.grounded){manualWheelie=!manualWheelie;wheelieBend=0;
   if(manualWheelie){r.events|=Run.WHEELIE;boost=36;}
  }
  boolean jumping=(r.jumpRequest==1||r.jumpRequest==2)&&jumps<2;
  previousFeet=r.ry+RIDER_RADIUS;
  if(jumping){
   r.vy=-(jumps==0?310:265)*(r.jumpRequest==2?1.22f:1f)*(manualWheelie?1.06f:1f)*(1+.05f*p[8]);r.grounded=false;jumps++;r.events|=Run.JUMP;
  }
  float slope=floor(r.rx+24)-floor(r.rx-24);
  float grip=a.traction;
  int road=-1;
  if(r.grounded&&!jumping&&Math.abs(previousFeet-floor(r.rx))<7)
   for(Obj t:terrain)if(t.live&&t.kind==Course.ROAD&&Math.abs(t.x-r.rx)<=t.r){road=t.ttl-1;break;}
  if(road>=0)grip+=Course.grip(road,manualWheelie,wave(scroll*.5f));
  if(r.area==13||windTicks>0)grip+=.12f*wave(scroll*.25f);
  if(dustTicks>0){dustTicks--;grip*=.86f;}if(windTicks>0)windTicks--;

  if(slush>0){slush--;grip*=.76f;}
  if(grip<1)grip=1-(1-grip)*(1-.10f*p[9]);
  boolean fast=boost>0||slope>4;
  if(fast&&!wasFast)r.events|=Run.BOOST;wasFast=fast;
  float wanted=(142+Math.min(48,r.distance/170))*grip+(fast?26:0);
  if(boost>0)boost--;r.speed=toward(r.speed,wanted,(wanted>r.speed?1.3f*(1+.05f*p[12]):1.1f*(1+.08f*p[13]))*Course.acceleration(road,road>=0,wanted>r.speed));
  scroll=(scroll+r.speed/60)%8192;
  metres+=r.speed/360.0;r.distance=(float)metres;
  float ground=floor(r.rx),landing=ground;Obj support=null;
  if(!r.grounded){
   float gravity=700*a.gravity;
   if(r.held&&r.vy<0)gravity*=.83f/(1+.08f*p[11]);
   r.vy=Math.min(450,r.vy+gravity/60);r.ry+=r.vy/60;
  }
  for(Obj t:terrain)if(t.live&&Math.abs(t.x-r.rx)<t.r+4){
   if(t.kind==Course.CEILING&&r.ry-RIDER_RADIUS<t.y){
    // The ceiling shortens high jumps without applying damage or pushing the cyclist through the road.
    r.ry=t.y+RIDER_RADIUS;r.vy=Math.max(0,r.vy);
   }
   if(t.kind<=3&&(t.kind!=2||t.last<=26)){
    float top=t.kind==1?ground-(1-bounded((t.x-r.rx+t.r)/(2*t.r),0,1))*14:t.y;
    if(previousFeet<=top+4&&r.vy>=0&&top<=landing){landing=top;support=t;}
   }
  }
  boolean groundedNow=r.ry+RIDER_RADIUS>=landing-1&&r.vy>=0;
  if(groundedNow){
   boolean justLanded=!r.grounded;r.ry=landing-RIDER_RADIUS;r.vy=0;jumps=0;
   if(justLanded){r.events|=Run.LAND;if(r.held&&!manualWheelie){r.events|=Run.WHEELIE;wheelieBend=32;boost=36;}}
   r.grounded=true;
   if(support!=null){
    if(support.kind==2)support.mode=1;
    if(support.kind<=3&&support.kind!=1&&support.hits==0){support.hits=1;gem(r.rx+14,r.ry,3);}
    if(support.kind==1&&support.hits==0&&r.rx>=support.x-8){
     support.hits=1;r.vy=-325;r.grounded=false;jumps=1;boost=60;r.events|=Run.JUMP|Run.BOOST;
    }
   }
  }else if(r.grounded&&previousFeet>=ground-4){r.ry=ground-RIDER_RADIUS;}else{r.grounded=false;if(jumps==0)jumps=1;}
  if(!safe())for(Obj t:terrain)if(t.live&&Course.hazard(t.kind)&&Course.on(t)){
   boolean hit=t.kind==Course.POOL?Math.abs(t.x-r.rx)<t.r+6&&r.ry+9>t.y:
               t.kind==Course.BEAM?Math.abs(t.x-r.rx)<t.r+8&&Math.abs(r.ry-t.y)<RIDER_RADIUS+4:t.kind==4?Math.abs(t.x-r.rx)<t.r+9&&r.ry+10>t.y&&r.ry-10<t.y+17:dist(t.x,t.y,r.rx,r.ry)<(t.r+10)*(t.r+10);
   if(hit)r.hurt(4,true);
  }
  if(poison>0&&--poison==0)r.hurtFrom(1,3);
 }
 private static boolean special(int k){
  return k==3||k==5||k==13||k==17||(k>=22&&k<30)||k==37||k==39||k==40||k==41||k==42||k==43||k==44||k>=47;
 }
 private boolean laneBusy(){
  // Reserve a response window for an already-visible hazard including its approach.
  for(Obj t:terrain)if(t.live&&(t.kind==4||t.kind==5||t.kind==8||t.kind==9)&&Math.abs(t.x-r.rx-75)<130)return true;
  for(Obj s:r.enemyShots)if(s.live&&s.x>r.rx-28&&s.x<r.rx+184)return true;
  return false;
 }
 private void act(Obj e,int type){
  switch(type){
   case 0:case 1:case 2:case 3:case 4:case 5:case 6:shot(e,type);break;
   case 7:spawnMinion(e);break;
   case 8:for(Obj f:r.enemies)if(f.live&&Math.abs(f.x-e.x)<118)f.hp=Math.min(f.power,f.hp+6);break;
   case 9:if(e.kind==55){dustTicks=100;slush=Math.max(slush,65);}else if(e.kind==58){windTicks=120;boost=35;}else if(Math.abs(e.x-r.rx)<190)slush=Math.max(slush,64);break;
   case 10:if(dist(e.x,e.y,r.rx,r.ry)<53*53&&!safe())r.hurt(5,false);e.live=false;break;
   case 11:e.x=e.a;e.y=e.b;break;
   case 12:if(!laneBusy())addTile(4,Math.max(325,e.x-10));break;
   case 13:if(!laneBusy())addTile(5,Math.max(360,e.x+24));break;
   case 14:slush=Math.max(slush,90);break;
   default:break; // Charge/flight/ambush use the active movement phase.
  }
 }
 static float dist(float x,float y,float a,float b){float dx=x-a,dy=y-b;return dx*dx+dy*dy;}
 private void spawnMinion(Obj e){
  if(countCost()>25)return;
  // Never materialise an enemy on top of the rider; spawn in sight, with an approach time.
  spawnEnemy(e.kind==53?19:e.kind==51?11:0,Math.max(r.rx+205,e.x+18));
 }
 /** Attack cycle; bosses retain an identifiable two/three-move sequence. */
 private int pattern(Obj e){
  int n=e.hits;switch(e.kind){
   case 22:case 29:return 0;case 23:case 24:return 1;case 25:return 2;case 26:return 3;
   case 27:return 4;case 28:return 5;case 37:case 48:return 7;case 39:return 8;
   case 40:return 9;case 42:return 10;case 43:return 11;
   case 47:return 1;case 49:return n%3==0?5:n%3==1?4:3;
   case 50:return n%2==0?15:16; // dash, vaulted dash
   case 51:return n%2==0?12:7; // root, summon
   case 52:return n%2==0?1:12;case 53:return n%2==0?2:7;
   case 54:return n%2==0?6:15;case 55:return n%2==0?16:9;
   case 56:return n%2==0?4:14;case 57:return n%2==0?1:5;
   case 58:return n%2==0?16:9;case 59:return n%3==0?2:n%3==1?5:7;
   default:return 15;
  }
 }
 private void shot(Obj e,int type){
  float x=e.x,y=e.y,tx=e.a,ty=e.b;
  if(type==5){x=tx;y=0;}
  else if(type==6){x=tx+46;y=Math.max(14,ty-202);}
  else if(type==2)y=ty;
  Obj s=r.spawn(r.enemyShots,type,x,y);if(s==null)return;
  s.power=type==2||type==5?5:3;s.r=type==5?22:type==6?12:type==2?5:7;
  s.ttl=type==2||type==5?10:260;
  if(type==2||type==5)return;
  float dx=tx-x,dy=ty-y;
  if(type==6){s.vx=-33;s.vy=72;return;}
  if(type==1){float t=bounded(Math.abs(dx)/215,.45f,1.8f);s.vx=dx/t;s.vy=dy/t-128*t;}
  else{float d=Math.max(1,(float)Math.sqrt(dx*dx+dy*dy)),v=e.kind==29?330:type==0?214:166;s.vx=v*dx/d;s.vy=v*dy/d;}
 }
 private void fire(Obj e){
  int t=pattern(e);act(e,t);if(!e.live)return;
  e.mode=2;e.last=t==16?65:t==15?52:32;e.hits++;e.ttl=e.kind>=50?50:e.kind>=44?76:95;
  // A charge goes towards the warned lane rather than tracking the jumping player.
  if(t==16)e.vy=-260;
 }
 private void decide(Obj e,float rate){
  if(!special(e.kind))return;
  if(e.mode==1){if(rate>0&&--e.last<=0)fire(e);return;}
  if(e.mode==2){
   if(rate>0&&--e.last<=0){e.mode=0;e.vy=0;
    // Every second signature move has a non-contact recovery lap, not a global HP nerf.
    if(e.kind>=50){if((e.hits&1)==1)e.opening=197;else if(e.x<r.rx+135)e.opening=70;}
   }
   else if(rate>0&&e.kind==47&&(e.last==24||e.last==14))shot(e,1);
   return;
  }
  if(e.ttl>0&&rate>0){e.ttl--;return;}
  boolean near=e.kind==42||e.kind==41;
  if(rate<=0||attackGate>0||safe()||e.x<r.rx-4||e.x>(near?r.rx+(e.kind==42?59:104):450)||(!near&&laneBusy()))return;
  e.mode=1;e.last=WARN;e.a=r.rx;e.b=r.ry;int t=pattern(e);
  if(t==11){e.a=bounded(e.x+(e.hits%2==0?-78:82),r.rx+120,655);e.b=floor(e.a)-e.r;}
  else if(t==5||t==12)e.b=floor(e.a);
  else if(t==13)e.b=floor(e.a)-80;
  attackGate=WARN+40;
 }
 private void updateEnemy(Obj e){
  WorldDefs.Enemy d=WorldDefs.ENEMIES[e.kind];int k=e.kind;
  e.age++;if(k>=50&&e.age>=RETREAT){e.live=false;return;} // no kill, XP or chest for retreat
  float rate=1-bounded(e.slow,0,k>=50?.38f:1);e.aux+=rate;
  float p=e.aux,lo=floor(e.x)-e.r;
  float travel=d.travel,offset=d.flying?-78:0;
  switch(k){
   case 2:case 45:offset=-Math.max(0,wave(p*(k==45?2.4f:3.4f)))*(k==45?108:54);break;
   case 3:offset=canHit(e)?0:14;break;
   case 4:travel=wave(p*3.2f)>.28f?-22:55;break;
   case 6:offset=2;break;
   case 7:travel+=Math.max(0,(floor(e.x+15)-floor(e.x-15))*12);break;
   case 8:travel+=25*wave(p*5);offset=-7*Math.abs(wave(p*7));break;
   case 10:travel+=p%135<34?131:0;break;
   case 11:offset=-Math.max(0,wave(p*3.1f))*53;travel*=offset<-32?.32f:1;break;
   case 12:offset+=31*wave(p*4.8f);break;
   case 13:if(e.mode==2)offset=-15;else offset=-108;break;
   case 14:case 46:offset=bounded(r.ry-lo,-135,-8);break;
   case 15:offset=-100+Math.min(70,(p%220)*.33f);break;
   case 16:offset=-55+42*wave(p*4.3f);break;
   case 17:offset=e.mode==2?-22:-70;break;
   case 18:offset=-56+15*wave(p*1.8f);break;
   case 19:offset= -78+(310-lo);break;
   case 20:offset= -93+20*wave((r.ticks+e.x/5)*3f);break;
   case 21:offset= -77+31*wave(p*2);travel+=weather==4?39:8;break;
   case 33:offset=-56+7*wave(p*3);break;
   case 38:offset=-16-18*wave(p*2);break;
   case 41:travel=e.mode==2?97:-12;break;
   case 49:offset=-79+28*wave(p*4);break;
   case 55:offset=canHit(e)?0:22;break;
   case 57:offset=-93+30*wave(p*2.2f);break;
   case 58:offset=-88+43*wave(p*3);break;
   case 59:offset=-76+38*wave(p*2.5f);break;
   default:break;
  }
  float dx=-(r.speed+travel)/60;
  if(e.mode==1)dx=k>=50?0:-.25f;
  if(k>=50){
   float target=399+38*wave(p*1.4f);dx=toward(e.x,target,3.6f)-e.x;
   if(e.mode==1)dx=0;
  }
  if(e.mode==2){
   int t=(k>=50)?previousPattern(e):15;
   if(k==5||k==44||k==17||k==13||k==41||(k>=50&&(t==15||t==16))){
    dx=-5.6f;if(k>=50)dx=e.x>r.rx-55?-8.3f:0;
    if(t==16)offset=-96*Math.max(0,wave((65-e.last)*3.94f));
   }
  }
  boolean opening=e.opening>0;
  if(opening){
   // Alternate a close front opening and rear opening; move continuously so ground traps,
   // rear shots, orbit and landing weapons can reach a boss during its real recovery.
   float weakX=r.rx+((e.hits&3)==1?24:-36);
   dx=toward(e.x,e.opening<=70?399:weakX,6.7f)-e.x;offset=e.opening<=70&&d.flying?-76:0;
  }
  if(e.formation>0){offset= -102-24*e.formation+10*wave(p*2+e.formation*60); }
  if(e.rear!=0){dx=e.age<=48?0:2.0f;offset=0;if(e.x>r.rx+45)dx=3.8f;if(e.x>750){e.live=false;return;}}
  float oldX=e.x;e.x+=dx*rate;
  e.y=toward(e.y,floor(e.x)-e.r+offset,(k==14||k==46?1.6f:e.mode==2&&k==13?5:3.8f)*rate);
  if(opening){if(rate>0)e.opening--;}else decide(e,rate);
  if(e.x< -65){e.live=false;return;}
  if(opening||!e.live||safe()||!canHit(e)||(e.rear!=0&&e.age<=48))return;
  if(!r.grounded&&(oldX-r.rx)*(e.x-r.rx)<=0&&oldX!=e.x&&
    !d.flying&&r.ry<e.y-e.r-RIDER_RADIUS&&e.y-r.ry<140)skillPass();
  if(Math.abs(r.rx-e.x)>e.r+RIDER_RADIUS||Math.abs(r.ry-e.y)>e.r+RIDER_RADIUS)return;
  if(dist(e.x,e.y,r.rx,r.ry)>(e.r+RIDER_RADIUS)*(e.r+RIDER_RADIUS))return;
  // Sweep feet relative to the enemy top so lateral contact is not mistaken for a stomp.
  if(!r.grounded&&r.vy>25&&previousFeet<e.y-e.r+7){
   float stomp=32*damageScale(e,r.rx,e.y-e.r-5);r.feedback(20,e.serial,e.x,e.y,Math.min(e.hp,stomp));e.hp-=stomp;r.vy=-226;r.grounded=false;jumps=1;r.events|=Run.STOMP;
   skillPass();if(e.hp<=0)r.defeated(e);return;
  }
  r.hurt(d.damage,false);
 }
 // Reward the actual manoeuvre, not holding jump at a distance. One award per response window.
 private void skillPass(){
  if(r.ticks-skillTick<90||safe())return;
  skillTick=r.ticks;cleanPasses++;gem(r.rx,r.ry,5);
  if(cleanPasses%3==0&&r.hp<r.maxHp){int h=Math.min(2,r.maxHp-r.hp);r.hp+=h;r.feedback(26,0,r.rx,r.ry,h);}
 }
 private int previousPattern(Obj e){e.hits--;int t=pattern(e);e.hits++;return t;}
 private void updateShot(Obj s){
  s.age++;if(s.age>s.ttl){s.live=false;return;}
  if(s.kind!=2&&s.kind!=5){if(s.kind==1||s.kind==6)s.vy+=(s.kind==1?256:320)/60f;s.x+=s.vx/60;s.y+=s.vy/60;}
  if(s.x< -20||s.x>780||s.y>floor(s.x)+20){s.live=false;return;}
  if(r.combat.reflectIncoming(s)){s.live=false;return;}
  if(safe())return;
  boolean contact;
  if(s.kind==2)contact=r.rx<=s.x+6&&Math.abs(s.y-r.ry)<=s.r+RIDER_RADIUS;
  else if(s.kind==5)contact=dist(s.x,floor(s.x),r.rx,r.ry)<(s.r+RIDER_RADIUS)*(s.r+RIDER_RADIUS);
  else contact=dist(s.x,s.y,r.rx,r.ry)<(s.r+RIDER_RADIUS)*(s.r+RIDER_RADIUS);
  if(contact){
   int hp=r.hp;r.hurtFrom((int)s.power,1);if(r.hp<hp){if(s.kind==3)poison=160;if(s.kind==4)slush=96;}
   if(s.kind!=2&&s.kind!=5)s.live=false;
  }
 }
 private void gem(float x,float y,int xp){
  gem(x,y,xp,false);
 }
 private void gem(float x,float y,int xp,boolean drop){
  Obj g=r.spawn(r.gems,drop?2:0,x,y);
  if(g!=null){g.power=xp;g.r=6;return;}
  // No lost reward at the cap: merge into the nearest existing pickup.
  Obj nearest=r.gems[0];float best=Float.MAX_VALUE;
  for(Obj p:r.gems){float d=dist(p.x,p.y,x,y);if(d<best){best=d;nearest=p;}}
  nearest.power=Math.min(1000000,nearest.power+xp);
 }
 public void drop(Obj e){
  int k=e.kind;float x=e.x,y=e.y; // A split may immediately reuse the defeated pool slot.
  if(k==36)for(int i=0;i<2;i++)spawnEnemy(0,Math.max(r.rx+122,x+21+i*28));
  if(k>=50)r.bossKills++;
  if(k>=44&&r.hp<r.maxHp){int h=Math.min(k>=50?5:3,r.maxHp-r.hp);r.hp+=h;r.feedback(26,0,r.rx,r.ry,h);}
  if(k>=44)r.pendingChests=Math.min(32,r.pendingChests+1);
  gem(x,y,WorldDefs.ENEMIES[k].xp,true);
 }
 public void step(){
  if(r.state!=Run.PLAY)return;
  // External replay seeking is accepted only at tick boundaries; the double accumulator avoids float drift.
  if(Math.abs(r.distance-(float)metres)>1)metres=r.distance;
  if(attackGate>0)attackGate--;blend=Math.min(1,blend+.0125f);
  tiles();player();
  int s=(int)(r.distance/750);
  if(s!=lastSector)sector(s);
  int n=(int)(r.distance/500);
  if(n>=nextElite){nextElite=n+1;if(n%3==0)pendingBoss=WorldDefs.AREAS[r.area].boss;else pendingElite=44+r.rng.nextInt(6);}
  if(r.state!=Run.PLAY)return;
  populate();
  for(Obj e:r.enemies)if(e.live&&r.state==Run.PLAY)updateEnemy(e);
  for(Obj b:r.enemyShots)if(b.live&&r.state==Run.PLAY)updateShot(b);
 }
}
