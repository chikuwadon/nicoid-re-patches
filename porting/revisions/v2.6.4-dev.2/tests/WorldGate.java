package e.e.a.internal.survival;
import e.e.a.internal.survival.Run.Obj;
import java.lang.reflect.Field;
import java.util.HashSet;

/** Independent, deterministic finite scenarios. Only the directors are muted in focused fixture runs. */
public final class WorldGate {
 static int checks,routes,enemies,results;
 static void ok(boolean b,String label){if(!b)throw new AssertionError(label);checks++;}
 static void set(Object o,String key,int value)throws Exception{Field f=o.getClass().getDeclaredField(key);f.setAccessible(true);f.setInt(o,value);}
 static int live(Obj[] group){int n=0;for(Obj e:group)if(e.live)n++;return n;}
 static Obj first(Obj[] group){for(Obj e:group)if(e.live)return e;return null;}
 static Run lane(int area)throws Exception{Run r=new Run(780011+area,0);r.area=area;r.distance=100;r.ry=r.world.floor(r.rx)-World.RIDER_RADIUS;
  set(r.world,"spawnWait",1000000);set(r.world,"tileWait",1000000);set(r.world,"nextElite",1000000);return r;}
 static void step(Run r){r.ticks++;r.events=0;if(r.invuln>0)r.invuln--;r.world.step();r.jumpRequest=0;}
 static void catalogue()throws Exception{
  ok(World.ENEMY.length==60&&World.AREA.length==16,"catalogue");
  HashSet<String> ids=new HashSet<String>();boolean[] local=new boolean[60],boss=new boolean[60];int mask=0;
  for(String s:World.ENEMY)ok(ids.add(s),"enemy ID/label collision");
  for(int a=0;a<16;a++){WorldDefs.Area d=WorldDefs.AREAS[a];ok(d.boss>=50&&d.boss<60&&d.available>=0&&d.available<=4,"boss/unlock");
   boss[d.boss]=true;mask|=d.tiles;for(int k:d.roster){ok(k>=0&&k<50,"roster");local[k]=true;}}
  for(int k=0;k<50;k++)ok(local[k],"unreachable enemy E"+(k+1));
  for(int k=50;k<60;k++)ok(boss[k],"unreachable boss E"+(k+1));
  ok(mask==63,"component reachability");
 }
 static void actors()throws Exception{
  for(int k=0;k<60;k++){Run r=lane(0);Obj e=r.world.spawnEnemy(k,k>=50?480:625);int serial=e.serial;
   ok(e.hp>0&&e.r>0&&r.seenEnemies[k],"spawn");float x=e.x,minY=e.y,maxY=e.y;int lived=0,warningTicks=0;
   for(int t=0;t<(k>=50?1445:340);t++){
    r.invuln=999;step(r);if(e.serial!=serial||!e.live)break;
    if(r.world.warning(e))warningTicks++;
    ok(Float.isFinite(e.y)&&Float.isFinite(e.x)&&e.r>0,"finite");lived++;minY=Math.min(minY,e.y);maxY=Math.max(maxY,e.y);
   }
   ok(lived>20&&Math.abs(e.x-x)>1,"travel "+k);
   if(k>=50){ok(!e.live&&lived==World.RETREAT-1&&r.bossKills==0&&r.kills==0&&r.pendingChests==0,"retreat "+k);
    ok(warningTicks>=World.WARN&&e.hits>=2,"boss cycle "+k);}
   if(k==2||k==11||k==12||k==15||k==16||k==45)ok(maxY-minY>24,"vertical motion "+k);
   enemies++;
  }
  int[] type={0,1,1,2,3,4,5,0};
  for(int i=0;i<8;i++){Run r=lane(0);Obj e=r.world.spawnEnemy(22+i,520);e.ttl=0;int warned=0;Obj s=null;
   for(int t=0;t<80;t++){step(r);if(r.world.warning(e))warned++;s=first(r.enemyShots);if(s!=null)break;}
   ok(s!=null&&s.kind==type[i]&&warned>=30,"telegraph before ranged "+i);
  }
  Run r=lane(0);Obj e=r.world.spawnEnemy(38,400);e.aux=120;ok(!r.world.canHit(e),"ghost phase");e.aux=35;ok(r.world.canHit(e),"ghost visible");
  e.kind=30;ok(r.world.damageScale(e,e.x-10,e.y)<r.world.damageScale(e,e.x+10,e.y),"directional shield");
  e.kind=31;ok(r.world.damageScale(e,e.x,e.y-10)<r.world.damageScale(e,e.x,e.y+10),"top armor");
  e.kind=34;e.aux=25;float open=r.world.damageScale(e,0,0);e.aux=90;ok(open>r.world.damageScale(e,0,0),"weakness");
  e.kind=35;e.aux=30;float shield=r.world.damageScale(e,0,0);e.aux=120;ok(shield<r.world.damageScale(e,0,0),"barrier");
  e.kind=0;e.slow=1;float x=e.x,y=e.y;step(r);ok(x==e.x&&y==e.y,"freeze");
  e.kind=50;step(r);ok(e.x!=x,"boss freeze cap");
  r=lane(0);Obj boom=r.world.spawnEnemy(42,r.rx+52);boom.ttl=0;int hp=r.hp;
  for(int i=0;i<50;i++)step(r);ok(!boom.live&&r.hp<hp&&r.kills==0,"threatening self destruct");
 }
 static void rewards()throws Exception{
  Run r=lane(0);Obj b=r.world.spawnEnemy(54,450);
  r.defeated(b);ok(r.pendingChests==1&&r.bossKills==1&&r.kills==1&&live(r.gems)==1,"kill reward");
  r.defeated(b);ok(r.pendingChests==1&&r.kills==1&&live(r.gems)==1,"idempotent kill");
  Run s=lane(0);Obj e=s.world.spawnEnemy(36,513);float x=e.x,y=e.y;int seq=e.serial;
  s.defeated(e);Obj g=first(s.gems);ok(live(s.enemies)==2&&g.x==x&&g.y==y&&g.power==WorldDefs.ENEMIES[36].xp&&e.serial!=seq,"split reused slot/XP");
  int power=0;for(int i=0;i<84;i++){Obj f=s.world.spawnEnemy(1,300+i);s.defeated(f);power+=WorldDefs.ENEMIES[1].xp;}
  float total=0;for(Obj f:s.gems)if(f.live)total+=f.power;
  ok(live(s.gems)==80&&total==power+WorldDefs.ENEMIES[36].xp,"pool-cap merge");
 }
 static void routes()throws Exception{
  for(int a=0;a<16;a++)for(int k=0;k<6;k++){
   boolean pass=false,onTop=false;int lastDelay=-1;
   for(int delay=-1;delay<=72;delay+=2){Run r=lane(a);Obj t=r.world.addTile(k,255);int hp=r.hp;
    for(int tick=0;tick<111;tick++){
     if(tick==delay)r.jump();r.hold(false);step(r);
     if(k<=3&&(t.hits!=0||t.mode!=0))onTop=true;
     ok(Float.isFinite(r.ry)&&r.ry<=r.world.floor(r.rx)+2,"path");
    }
    if(r.hp==hp){pass=true;lastDelay=delay;}if(pass&&(k>=4||onTop))break;
   }
   ok(pass,"unavoidable tile "+a+"/"+k);if(k<=3)ok(onTop,"upper/default jump not reachable "+a+"/"+k+" delay="+lastDelay);routes++;
  }
 }
 static void transitions()throws Exception{
  boolean[] visited=new boolean[16];for(int seed=0;seed<12;seed++){Run r=new Run(seed*9997,0);visited[0]=true;
   for(int s=1;s<100;s++){int old=r.area;r.distance=s*750+1;step(r);visited[r.area]=true;WorldDefs.Area a=WorldDefs.AREAS[r.area];
    ok(old!=r.area&&r.seenAreas[r.area]&&a.available<=s&&r.world.safe()&&(a.weatherMask&(1<<r.world.weather))!=0,"transition");
   }
  }for(boolean b:visited)ok(b,"area coverage");
  Run r=lane(0);set(r.world,"nextElite",1);r.distance=499.99f;step(r);Obj e=first(r.enemies);
  ok(e!=null&&e.kind>=44&&e.kind<50,"500m elite");
  r=lane(0);set(r.world,"nextElite",1);r.distance=1500;step(r);ok(live(r.enemies)==0,"safe transition");
  r.distance=1534;step(r);e=first(r.enemies);ok(e!=null&&e.kind==WorldDefs.AREAS[r.area].boss,"1500m deferred boss");
 }
 static void gestures()throws Exception{
  Run r=lane(0);r.world.toggleWheelie();step(r);
  ok(r.grounded&&r.world.wheelieActive()&&(r.events&Run.WHEELIE)!=0&&(r.events&Run.JUMP)==0,"ground swipe on without jump");
  step(r);ok(r.world.wheelieActive()&&(r.events&Run.WHEELIE)==0,"no held wheelie attack repeat");
  r.world.toggleWheelie();step(r);ok(r.grounded&&!r.world.wheelieActive()&&(r.events&Run.WHEELIE)==0,"ground swipe off");
  Run h=lane(0),l=lane(0);h.world.releaseJump(true);l.world.releaseJump(false);step(h);step(l);
  ok(!h.grounded&&!l.grounded&&h.vy<l.vy-40,"release classified high/short jump");
  l.world.toggleWheelie();step(l);ok(!l.world.wheelieActive()&&(l.events&Run.WHEELIE)==0,"air swipe ignored");
  Run p=lane(0);p.world.toggleWheelie();p.pause();p.resume();step(p);ok(!p.world.wheelieActive(),"pause clears pending swipe");
  p.pause();p.world.releaseJump(true);p.world.toggleWheelie();p.resume();step(p);ok(p.grounded&&!p.world.wheelieActive(),"paused inputs ignored");
  Run ah=lane(0);ah.jump();ah.hold(true);int w=0;for(int t=0;t<140;t++){step(ah);if((ah.events&Run.WHEELIE)!=0)w++;}ok(w==1,"held landing compatibility");
 }
 public static void main(String[] args)throws Exception{catalogue();actors();rewards();routes();transitions();gestures();
  System.out.println("WorldGate PASS checks="+checks+" enemy profiles="+enemies+" single-jump tile-area routes="+routes+" seeded transition checks=1188 (simulation only)");}
}
