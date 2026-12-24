package e.e.a.internal.survival;

import java.util.Random;

/** Survival-only run progression. No Android, I/O, clock, global game state or per-tick allocation.
 * Array indices are local to this schema. Only the named IDs are suitable for persistent storage. */
public final class Progress {
    public static final int DEFINITION_VERSION = 1;
    private static String[] words(String s) { return s.split(" "); }
    public static final String[] WEAPON_ID = words("shot rear spread pierce missile blade hammer chain satellite saw trail mine spike poison turret lightning fireball ice tornado plasma land wheelie stomp jump boost laser boomerang blackhole barrier drone");
    public static final String[] WEAPON = words("前方ショット 後方ショット 拡散弾 貫通弾 誘導ミサイル 回転ブレード 回転ハンマー 回転チェーン 衛星ビット 回転ノコギリ 火炎トレイル 地雷 スパイク 毒沼 設置タレット 落雷 火球 氷結弾 竜巻 プラズマ 着地衝撃波 ウィリー衝撃波 踏みつけ爆発 ジャンプ斬撃 加速ソニックブーム レーザー ブーメラン ブラックホール 反射バリア ドローン");
    public static final String[] EVOLUTION_ID = words("ev_shot ev_rear ev_spread ev_pierce ev_missile ev_blade ev_hammer ev_chain ev_satellite ev_saw ev_trail ev_mine ev_spike ev_poison ev_turret ev_lightning ev_fireball ev_ice ev_tornado ev_plasma ev_land ev_wheelie ev_stomp ev_jump ev_boost ev_laser ev_boomerang ev_blackhole ev_barrier ev_drone");
    public static final String[] EVOLUTION = words("ハイパーレーザー リアバラージ メガスプレッド レールガン ミサイルスウォーム サイクロン タイタンハンマー チェーンテンペスト オービタルアレイ デスソー ヘルロード クラスター地雷 スパイクフィールド ヴェノムフィールド フォートレス サンダーストーム メテオ アブソリュートゼロ テンペスト プラズマキャノン アースクエイク ホイールストーム チェインバースト スカイカッター マッハウェーブ プリズムレーザー クロスブーメラン シンギュラリティ ミラーフォート スウォーム");
    public static final String[] PASSIVE_ID = words("p_power p_speed p_area p_count p_pierce p_velocity p_duration p_critical p_frame p_tires p_suspension p_air p_acceleration p_brake p_life p_armor p_regen p_dodge p_invulnerability p_thorns p_magnet p_experience p_luck p_rerolls p_choices p_rare p_density p_boss p_status p_combo");
    public static final String[] PASSIVE = words("攻撃力 攻撃速度 攻撃範囲 発射数 貫通力 弾速 持続時間 クリティカル率 軽量フレーム 高性能タイヤ 強化サスペンション 空中制御 加速性能 ブレーキ性能 最大ライフ アーマー ライフ回復 回避率 無敵時間延長 ダメージ反射 マグネット 経験値増加 幸運 再抽選 強化候補追加 レア報酬率上昇 敵出現数増加 ボス特効 状態異常強化 連続撃破強化");
    public static final String[] ULTIMATE_ID = words("ult_maelstrom ult_overdrive ult_storm_zero ult_inferno ult_cataclysm ult_armada ult_event_horizon ult_iron_citadel");
    public static final String[] ULTIMATE = words("メイルストローム オーバードライブ ストームゼロ インフェルノ カタクリズム アルマダ イベントホライズン アイアンシタデル");
    public static final int[] PAIR = {1,5,3,4,27,3,0,2,1,6,12,2,4,28,6,2,0,6,2,5,10,9,29,8,12,7,5,20,15,7};
    public static final int[] ULT_A = {5,0,15,10,20,29,27,28};
    public static final int[] ULT_B = {9,25,17,16,22,8,18,14};
    /** Design table: unless explicitly allowed here, consumed source weapons cannot return this run. */
    private static final boolean[] ALLOW_REACQUIRE = new boolean[30];
    private static final String[] BASE_DESC = words("前方に連射 後方に射撃 扇状に射撃 敵を貫く弾 敵を追尾 周囲を回転 低速の重打撃 伸縮する回転攻撃 周回しながら射撃 接触で連続攻撃 地上に炎を残す 後方に設置して爆発 地面から突き上げる 地面に毒を残す 設置後に自動射撃 敵に落雷 着弾時に炎上 敵を減速・凍結 前方へ進み巻き込む 低速の多段弾 着地時に衝撃波 ウィリー時に衝撃波 踏みつけ成功時に爆発 ジャンプ時に斬撃 加速時に衝撃波 周期的な直線攻撃 前方に投げて回収 敵を吸引し多段攻撃 敵弾を反射 近傍の敵を自動追撃");
    private static final String[] EVO_DESC = words("前方持続ビーム 後方扇状連射 多方向弾幕 高速長距離貫通 多数追尾弾 多重回転刃 広域打撃 広域連続打撃 多重衛星射撃 高速多段攻撃 長時間炎上路面 連鎖爆発 広域突き上げ 拡散毒 複数砲台 連続落雷 広域爆発 広域凍結 大型竜巻 大型貫通弾 地表広域攻撃 前方連続波 連鎖爆発 空中広域斬撃 長距離衝撃波 分岐ビーム 多重往復 広域吸引 広域反射 複数機追撃");
    private static final String[] ULT_DESC = words("多重回転攻撃 多方向持続ビーム 凍結と連鎖雷撃 炎上領域と爆発 地表に連鎖衝撃波 追撃と周回射撃 吸引と範囲攻撃 反射と自動砲撃");
    public final int[] weapons = new int[30], passives = new int[30];
    public final boolean[] ultimates = new boolean[8], seenWeapons = new boolean[30],
        seenEvolutions = new boolean[30], seenPassives = new boolean[30], seenUltimates = new boolean[8];
    private final Run r;
    private final Random draw, survival;
    private int salvageRemainder;
    private int hundredM, xpRemainder, generation;
    private int threshold = 10;
    // 0..29 weapon, 30..59 passive, 60..89 evolution, 90..97 fusion; remaining codes are consumables.
    private static final int EVO=60, FUSE=90, HEAL=98, XP=99, ROLL=100, SHIELD=101, FEAST=102;
    private final int[] offers=new int[5], prev=new int[5], candidates=new int[110], weights=new int[110];
    private int offerCount, poolCount, prevCount;
    private String[] labels = new String[0];

    public static String weaponEffect(int i){return BASE_DESC[i];}
    public static String evolutionEffect(int i){return EVO_DESC[i];}
    public static String ultimateEffect(int i){return ULT_DESC[i];}
    public Progress(Run owner,int starter) {
        r=owner;
        draw=new Random(r.seed ^ 0x7358abcca19d0001L);
        survival=new Random(r.seed ^ 0x5111358ab0171ea7L);
        if(starter<0||starter>=weapons.length)starter=0;
        weapons[starter]=1; seenWeapons[starter]=true;
    }
    public int generation(){return generation;}
    public int neededXP(){return threshold;}
    public String[] choices(){return labels.clone();}
    /** Opaque stable code for the current reward only; choosing still validates generation. */
    int offerCode(int i){return i>=0 && i<offerCount?offers[i]:-1;}
    public int weaponCount(){int n=0; for(int lv:weapons)if(lv>0)n++;for(boolean on:ultimates)if(on)n++;return n;}
    public int passiveCount(){int n=0;for(int lv:passives)if(lv>0)n++;return n;}
    /** Nearest whole damage, never turns a non-dodged hit into invulnerability. */
    public int damage(int raw, boolean terrain) {
        if(raw<=0)return 0;
        if(!terrain && passives[17]>0 && survival.nextInt(100)<3*passives[17])return 0;
        if(!terrain && passives[19]>0)r.combat.thorns();
        return (int)Math.max(1L,((long)raw*(100-6*passives[15])+50)/100);
    }
    public int invulnerability(){return 60 + 6*passives[18];}
    public void addXp(int base) {
        if(base<=0||r.state==Run.OVER)return;
        long units=(long)base*(100+8*passives[21])+xpRemainder;
        xpRemainder=(int)(units%100);credit(units/100);
    }
    private void credit(long xp){r.xp=(int)Math.min(Integer.MAX_VALUE,(long)r.xp+xp);}
    public void step(){
        if(r.state!=Run.PLAY)return;
        float range=54f*(1f+.15f*passives[20]), range2=range*range;
        for(Run.Obj g:r.gems)if(g.live){
            // Fallen high pickups drift down after a short hover; the magnet collects them sooner.
            if(g.kind==2&&g.mode!=1&&++g.age>14)g.y=Math.min(r.world.groundY(g.x)-8,g.y+1.15f);
            g.x-=r.speed/60f;
            float dx=r.rx-g.x,dy=r.ry-g.y,d2=dx*dx+dy*dy;
            if(d2<=range2||g.mode==1){
                g.mode=1;
                float travel=5f+r.speed/60f;
                if(d2<=(travel+12)*(travel+12)){
                    int value=Math.max(1,g.power>0?(int)g.power:g.kind);
                    g.live=false;r.feedback(25,0,r.rx,r.ry,value);addXp(value);continue;
                }
                float k=travel/(float)Math.sqrt(d2);
                g.x+=dx*k;g.y+=dy*k;
            }
            if(g.x < -32 || g.y>460){
                // Kill drops only: bank one third of genuinely missed XP (fraction retained).
                // Full pickup remains three times more valuable, also works on recovering the rear.
                if(g.kind==2){salvageRemainder+=(int)g.power;addXp(salvageRemainder/3);salvageRemainder%=3;}
                g.live=false;
            }
        }
        int hundred=(int)(r.distance/100f);
        if(hundred>hundredM){
            int early=Math.max(0,Math.min(hundred,15)-Math.min(hundredM,15));
            int later=hundred-hundredM-early;
            addXp((int)Math.min(Integer.MAX_VALUE,5L*early+3L*later));
            int checks=hundred/5-hundredM/5;
            // In normal play only one boundary can be crossed in a tick. Bound corrupted-jump recovery.
            for(int i=0;i<Math.min(checks,32)&&passives[16]>0&&r.hp<r.maxHp;i++)
                if(survival.nextInt(100)<15*passives[16])r.hp++;
            hundredM=hundred;
        }
        advance();
    }
    /** A single transaction advances at most one reward screen; no unbounded XP processing in a tick. */
    private void advance(){
        if(r.state!=Run.PLAY)return;
        if(r.pendingChests>0){
            r.pendingChests--; begin(Run.CHEST); return;
        }
        if(r.xp>=threshold && r.level<Integer.MAX_VALUE){
            r.xp-=threshold;r.level++;
            threshold=(int)Math.min(Integer.MAX_VALUE,Math.ceil(10.0*Math.pow(r.level,1.25)));
            begin(Run.CHOICE);
        }
    }
    private void begin(int state){
        r.state=state;r.held=false;r.jumpRequest=0;prevCount=0;fill();
    }
    private boolean canEvolve(int i){return weapons[i]==8&&passives[PAIR[i]]>0;}
    private boolean canFuse(int i){return !ultimates[i]&&weapons[ULT_A[i]]==9&&weapons[ULT_B[i]]==9;}
    private int validWeight(int code,boolean chest){
        int luck=passives[22], rare=passives[25];
        if(code<30){
            int lv=weapons[code];
            if(lv>=8 || (lv==0 && (weaponCount()>=6 || (seenWeapons[code]&&!ALLOW_REACQUIRE[code]))))return 0;
            // Existing items are more likely, but every legal item can be drawn.
            return lv==0 ? 65 : 115 + (lv>=5?(115*luck)/10:0) + (chest?(115*rare)/10:0);
        }
        if(code<60){
            int i=code-30,lv=passives[i];if(lv>=5||(lv==0&&passiveCount()>=6))return 0;
            boolean partner=false;for(int w=0;w<weapons.length;w++)if(weapons[w]>0&&weapons[w]<=8&&PAIR[w]==i){partner=true;break;}
            int base=(lv==0?55:85)+(partner?45:0);
            return partner?base+(base*luck)/10:base;
        }
        if(code<FUSE)return chest&&canEvolve(code-EVO)?100:0;
        if(code<HEAL)return chest&&canFuse(code-FUSE)?120:0;
        return code<=FEAST?100:0;
    }
    private boolean contains(int[] a,int n,int code){for(int i=0;i<n;i++)if(a[i]==code)return true;return false;}
    private void add(int code,int weight){
        if(weight<=0||contains(offers,offerCount,code))return;
        candidates[poolCount]=code;weights[poolCount++]=weight;
    }
    private int drawOne(){
        int total=0;for(int i=0;i<poolCount;i++)total+=weights[i];
        int x=draw.nextInt(total),i=0;
        while((x-=weights[i])>=0)i++;
        int chosen=candidates[i];candidates[i]=candidates[--poolCount];weights[i]=weights[poolCount];return chosen;
    }
    private void prioritiseBuild(){
        int focus=-1, bestRank=0, ties=0;
        for(int w=0;w<weapons.length;w++){
            int rank=weapons[w];
            if(rank==0||rank==9||(rank==8&&passives[PAIR[w]]>0))continue;
            if(rank==8&&passiveCount()>=6)continue;
            if(rank>bestRank){focus=w;bestRank=rank;ties=1;}
            else if(rank==bestRank&&draw.nextInt(++ties)==0)focus=w;
        }
        if(focus<0)return;
        int partner=PAIR[focus]+30;
        if(bestRank>=5&&passives[PAIR[focus]]==0&&validWeight(partner,false)>0&&
            (bestRank==8||draw.nextInt(100)<40))offers[offerCount++]=partner;
        else if(bestRank<8)offers[offerCount++]=focus;
    }
    private static boolean reachRole(int w){return w==0||(w>=2&&w<=4)||w==8||w==14||w==15||w==16||w==17||w==19||(w>=25&&w<=27)||w==29;}
    private void fill(){
        int wanted=3+(passives[24]>=3?1:0)+(passives[24]>=5?1:0);
        boolean chest=r.state==Run.CHEST;offerCount=0;poolCount=0;
        if(chest){
            for(int c=EVO;c<HEAL;c++)add(c,validWeight(c,true));
            // Always leave a non-transform option, even when all available recipes are fusions.
            while(poolCount>0&&offerCount<wanted-1)offers[offerCount++]=drawOne();
        }
        // Build direction: reserve only one of the normal offer slots for a current weapon or
        // its missing recipe ingredient. A reroll always returns to the broad candidate pool.
        // This keeps the other choices unrestricted; the player can decline the recipe.
        if(!chest&&prevCount==0){
            prioritiseBuild();
            // Early complementary weapon is still optional: one focus, one contrasting weapon,
            // one unrestricted card. Reroll or skip it; all normal offers return thereafter.
            if(r.level<=4&&weaponCount()==1&&offerCount==1&&offers[0]<30){
                int w=offers[0], other=-1,n=0;
                for(int j=0;j<30;j++)if(j!=w&&weapons[j]==0&&validWeight(j,false)>0&&reachRole(w)!=reachRole(j)&&draw.nextInt(++n)==0)other=j;
                if(other>=0)offers[offerCount++]=other;
            }
        }
        // Prefer unseen choices after a reroll, then backfill if the loadout limits the pool.
        // A chest without a recipe is still valuable; chance of a combined recovery/roll reward
        // scales with rare-reward level but never replaces a recipe.
        if(chest&&draw.nextInt(1000)<200+20*passives[25]+20*passives[22])offers[offerCount++]=FEAST;
        for(int pass=0;pass<2&&offerCount<wanted;pass++){
            poolCount=0;
            for(int c=0;c<EVO;c++){
                if((pass==0)==contains(prev,prevCount,c))continue;
                add(c,validWeight(c,chest));
            }
            while(poolCount>0&&offerCount<wanted)offers[offerCount++]=drawOne();
        }
        // Reroll at exhausted equipment must still offer meaningful, distinct one-use bonuses.
        if(offerCount<wanted){
            poolCount=0;
            for(int c=HEAL;c<=FEAST;c++)add(c,100);
            while(offerCount<wanted)offers[offerCount++]=drawOne();
        }
        generation++; labels=new String[offerCount];
        for(int i=0;i<offerCount;i++)labels[i]=describe(offers[i]);
    }
    public boolean reroll(){return reroll(generation);}
    public boolean reroll(int token){
        if(token!=generation||r.state!=Run.CHOICE||r.rerolls<=0)return false;
        r.rerolls--; prevCount=offerCount;System.arraycopy(offers,0,prev,0,offerCount);fill();return true;
    }
    public boolean choose(int index){return choose(index,generation);}
    public boolean choose(int index,int token){
        if(token!=generation || (r.state!=Run.CHOICE&&r.state!=Run.CHEST) || index<0||index>=offerCount)return false;
        int c=offers[index];
        if(validWeight(c,r.state==Run.CHEST)==0)return false;
        generation++;offerCount=prevCount=0;labels=EMPTY;r.state=Run.PLAY;
        if(c<30){weapons[c]++;seenWeapons[c]=true;}
        else if(c<60){
            int i=c-30,lv=++passives[i];seenPassives[i]=true;
            if(i==14&&(lv==2||lv==4)){r.maxHp++;r.hp++;}
            if(i==23)r.rerolls++;
        }else if(c<FUSE){int i=c-EVO;weapons[i]=9;seenEvolutions[i]=true;}
        else if(c<HEAL){int i=c-FUSE;weapons[ULT_A[i]]=weapons[ULT_B[i]]=0;ultimates[i]=seenUltimates[i]=true;}
        else if(c==HEAL)r.hp=Math.min(r.maxHp,r.hp+5);
        else if(c==XP)credit(Math.max(2,threshold/8));
        else if(c==ROLL)r.rerolls++;
        else if(c==SHIELD)r.invuln=Math.max(r.invuln,120);
        else{r.hp=Math.min(r.maxHp,r.hp+3);r.rerolls++;}
        advance();return true;
    }
    private static final String[] EMPTY = new String[0];
    private String describe(int c){
        if(c<30){
            int lv=weapons[c];
            return lv==0 ? "新規　"+WEAPON[c]+"　Lv.1\n"+BASE_DESC[c] :
                "強化　"+WEAPON[c]+"　Lv."+lv+" → "+(lv+1)+"\n基礎威力 "+(100+18*(lv-1))+"% → "+(100+18*lv)+"%・間隔短縮"+(Combat.widthPercent(lv+1)!=Combat.widthPercent(lv)?"・判定幅 "+Combat.widthPercent(lv)+"% → "+Combat.widthPercent(lv+1)+"%":"");
        }
        if(c<60){
            int i=c-30,lv=passives[i];
            return (lv==0?"新規　":"強化　")+PASSIVE[i]+"　"+(lv==0?"Lv.1":"Lv."+lv+" → "+(lv+1))+"\n"+passiveEffect(i,lv,lv+1);
        }
        if(c<FUSE){int i=c-EVO;return "進化　"+EVOLUTION[i]+"\n"+WEAPON[i]+" Lv.8 → "+EVO_DESC[i];}
        if(c<HEAL){int i=c-FUSE;return "合成　"+ULTIMATE[i]+"\n"+EVOLUTION[ULT_A[i]]+"＋"+EVOLUTION[ULT_B[i]]+" → "+ULT_DESC[i]+"・装備1枠解放（素材2種は再取得不可）";}
        switch(c){case HEAL:return "補給　応急修理\nライフを5回復";case XP:return "補給　経験値\n経験値＋"+Math.max(2,threshold/8);case ROLL:return "補給　予備チケット\n再抽選＋1回";case SHIELD:return "補給　一時保護\n2秒間無敵";default:return "レア補給　整備キット\nライフを3回復・再抽選＋1回";}
    }
    private static final String[] EFFECT_NAME=words("威力 攻撃間隔 範囲 発射数 貫通 弾速 持続時間 クリティカル率 ジャンプ力 路面減速軽減 着地攻撃範囲 空中操作応答 加速率 自動減速の応答 最大ライフ 被ダメージ 500mごとに1回復 回避率 無敵時間 反射威力 回収半径 取得経験値 レア候補の重み 再抽選 候補数 レア報酬の重み 敵出現率 ボスへの威力 状態効果 5秒以内の連続撃破");
    private static final int[] EFFECT_STEP={10,-6,10,0,0,10,10,4,5,10,10,8,5,8,0,-6,15,3,10,20,15,8,10,0,0,10,8,10,8,6};
    private static String tenth(int n){return n%10==0?Integer.toString(n/10):n/10+"."+n%10;}
    public static String passiveEffect(int i,int old,int next){
        if(i==3||i==4||i==14)return EFFECT_NAME[i]+" ＋"+(old/2)+" → ＋"+(next/2)+"（Lv.2/4で＋1）";
        if(i==23)return "取得時に再抽選＋1回";
        if(i==24)return "候補 "+(3+(old>=3?1:0)+(old>=5?1:0))+" → "+(3+(next>=3?1:0)+(next>=5?1:0))+"（Lv.3/5で＋1）";
        if(i==29)return "連続撃破1体あたり "+tenth(12*old)+"% → "+tenth(12*next)+"%（5秒以内・最大30%）";
        return EFFECT_NAME[i]+" "+(old*EFFECT_STEP[i])+"% → "+(next*EFFECT_STEP[i])+"%";
    }
}
