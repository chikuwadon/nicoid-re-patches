package e.e.a.internal.survival;

/** Fixed catalogue: numbers are the external E01..E60 / A01..A16 IDs, not shuffled row positions. */
final class WorldDefs {
 static final String[] ENEMY=("スライム ランナー ホッパー モグラ カニ イノシシ クローラー ローラー スネーク ゴーレム幼体 スプリンター スパイダー "
  +"コウモリ カラス ハチ フクロウ トンボ ワスプ クラゲ 飛行ドローン 編隊鳥 グライダー "
  +"アーチャー 砲台 ボマー レーザー機 毒吐き 氷術師 雷術師 スナイパー "
  +"シールド兵 タートル 重戦車 装甲鳥 岩石獣 バリア機 "
  +"分裂スライム 召喚師 ゴースト ヒーラー 吸引機 ミミック 自爆機 ワープ獣 "
  +"赤いランナー 巨大ホッパー 装甲ワスプ 重砲機 大召喚師 嵐の精霊 "
  +"草原の巨獣 森の守護者 都市の重機 工場の巨兵 山岳の岩竜 砂漠の巨虫 氷の巨人 火山竜 天空の王 異次元の核").split(" ");
 static final String[] AREA="草原 森林 市街地 工業地帯 山岳 砂漠 雪原 洞窟 火山 海岸 湿地 廃墟 地下研究所 天空 宇宙 異次元".split(" ");
 // Terrain components: fork, spring, crumble, lift, ground obstacle, overhead hazard.
 static final class Area {
  final int available,boss,weatherMask,tiles,amplitude; final float traction,gravity;
  final int[] roster;
  Area(int unlock,int boss,int weather,int tiles,int amp,float grip,float g,int... ids){
   this.available=unlock;this.boss=boss-1;weatherMask=weather;this.tiles=tiles;amplitude=amp;traction=grip;gravity=g;
   roster=ids;for(int i=0;i<ids.length;i++)roster[i]--;
  }
 }
 // Unlock in 750-m sectors; themed locals plus area-specific supporting groups.
 static final Area[] AREAS={
  new Area(0,51,19,19,8,1,1,1,2,3,7,13,23,31,37),
  new Area(1,52,19,55,12,.98f,1,12,15,3,6,14,32,38,40),
  new Area(1,53,3,27,6,1,1,8,24,2,11,20,23,30,33),
  new Area(2,54,1,59,7,1.06f,1,20,26,18,24,33,36,41,43),
  new Area(2,55,21,54,23,.95f,1,35,14,8,10,22,31,42),
  new Area(2,56,25,23,18,.84f,1,4,9,6,15,25,29,42),
  new Area(2,57,21,31,13,.89f,1,28,16,5,17,32,34,35),
  new Area(1,55,1,53,10,.96f,1,13,10,4,12,19,35,39),
  new Area(3,58,9,54,18,.94f,1,25,43,8,10,29,33,37),
  new Area(1,51,19,15,11,.97f,1,5,22,9,16,19,21,32),
  new Area(1,52,3,29,9,.78f,1,27,37,1,3,15,19,38,40),
  new Area(2,53,19,55,14,.92f,1,39,31,32,33,34,35,42),
  new Area(3,54,1,59,5,1.02f,1,36,44,20,26,30,40,41),
  new Area(3,59,17,47,15,1,.9f,21,34,13,14,16,17,18,22),
  new Area(4,60,1,43,12,1.02f,.65f,20,19,26,29,36,41,44),
  new Area(4,60,25,63,20,.94f,.88f,37,38,39,40,41,42,43,44,45,46,47,48,49,50)
 };
 static final class Enemy {
  final int hp,travel,radius,xp,damage,cost; final boolean flying;
  Enemy(int h,int s,int r,int x,int d,int c,boolean fly){hp=h;travel=s;radius=r;xp=x;damage=d;cost=c;flying=fly;}
 }
 static final Enemy[] ENEMIES=new Enemy[60];
 static {
  int[] speeds={26,95,50,42,35,35,61,48,47,15,65,43,58,70,63,38,57,50,25,39,54,56,17,4,20,7,25,21,12,18,36,28,16,46,26,20,37,17,45,27,25,22,78,54,52,62,73,16,23,53,36,22,15,20,40,46,22,41,55,24};
  int[] radii={12,12,13,12,11,16,8,13,9,17,12,11,10,12,9,13,9,10,13,11,10,12,12,15,12,14,12,13,13,12,15,14,20,14,17,15,15,14,14,12,15,12,12,14,17,20,17,21,19,18,29,29,30,31,29,28,30,28,25,29};
  for(int k=0;k<60;k++){
   int hp=k>=50?440+44*(k-50):k>=44?84+12*(k-44):k>=30&&k<36?44+6*(k-30):k==9?45:16+4*(k%4);
   ENEMIES[k]=new Enemy(hp,speeds[k],radii[k],k>=50?25:k>=44?10+2*(k-44):1+k%5,k>=50?7:k>=44?5:3,k>=50?7:k>=44?4:k>=22?2:1,(k>=12&&k<=21)||k==33||k==46||k==49||k==57||k==58||k==59);
  }
 }
 private WorldDefs(){}
}
