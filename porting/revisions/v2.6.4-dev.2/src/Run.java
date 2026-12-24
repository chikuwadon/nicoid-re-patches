package e.e.a.internal.survival;

import java.util.Random;

/** Single owner of fixed-step play time, not referenced by the app until a session opens.
 * Coordinates: visible 720 x 400, positive Y down, rider origin at center. Distance is metres.
 * World owns movement and encounter drops, Combat owns attack contacts, Progress owns choices.
 */
public final class Run {
    public static final int PLAY=0, CHOICE=1, PAUSE=2, OVER=3, CHEST=4;
    public static final int JUMP=1, LAND=2, WHEELIE=4, STOMP=8, BOOST=16;

    public final long seed;
    public final Random rng;
    public final World world;
    public final Progress progress;
    public final Combat combat;
    public int state=PLAY, ticks, events, kills, bossKills, area, hp=30, maxHp=30;
    public int level=1, xp, rerolls=2, invuln, combo, comboTick;
    public float distance, rx=120, ry=290, vy, speed=120;
    public boolean grounded=true, held;
    public int lastDamageKind=-1; // 0 body, 1 shot, 2 terrain, 3 delayed status
    public int jumpRequest, pendingChests;
    public final Obj[] enemies=pool(80), enemyShots=pool(80), shots=pool(160), gems=pool(80), fx=pool(120);
    public final boolean[] seenEnemies=new boolean[60], seenAreas=new boolean[16];
    private int sequence;

    /** Slots have a fresh serial number on reuse, so cooldown/status metadata cannot leak. */
    public static final class Obj {
        public boolean live;
        public int rear,formation,opening;
        public int kind,age,ttl,mode,hits,last,serial;
        public float prevX,prevY,x,y,vx,vy,hp,r,power,aux,a,b,slow,dot;
        public void reset(int kind,float x,float y,int serial) {
            live=true; this.kind=kind; this.prevX=this.x=x; this.prevY=this.y=y; this.serial=serial;
            rear=formation=opening=age=ttl=mode=hits=last=0;
            vx=vy=hp=power=aux=a=b=slow=dot=0;
            r=8;
        }
    }
    private static Obj[] pool(int size) {
        Obj[] a=new Obj[size];
        for(int i=0;i<size;i++) a[i]=new Obj();
        return a;
    }
    public Obj spawn(Obj[] group,int kind,float x,float y) {
        for(Obj o:group) if(!o.live) {
            o.reset(kind,x,y,++sequence);
            return o;
        }
        return null;
    }
    public Run(long seed,int starter) {
        this.seed=seed;
        rng=new Random(seed);
        progress=new Progress(this,starter);
        world=new World(this);
        combat=new Combat(this);
        seenAreas[0]=true;
    }
    /** One simulation tick, regardless of screen refresh rate. Reward/paused states are immutable here. */
    public void step() {
        if(state!=PLAY)return;
        ticks++; events=0;
        if(invuln>0)invuln--;
        if(comboTick>0 && --comboTick==0)combo=0;
        world.step();
        if(state==PLAY)combat.step();
        if(state==PLAY)progress.step();
        jumpRequest=0;
    }
    public void jump(){if(state==PLAY)jumpRequest=1;}
    public void hold(boolean down){held=state==PLAY && down;}
    public void pause(){
        if(state==PLAY){state=PAUSE;held=false;jumpRequest=0;}
    }
    public void resume(){if(state==PAUSE)state=PLAY;}
    // Cosmetic pool uses no gameplay RNG or gameplay serials. Merge small bursts per target.
    public void feedback(int mode, int serial, float x, float y, float amount) {
        Obj free=null;
        for(Obj f:fx) {
            if(!f.live){if(free==null)free=f;continue;}
            if(mode<=22 && f.mode==mode && f.last==serial && f.age<9){
                f.power+=amount;f.x=x;f.y=y;return;
            }
        }
        if(free!=null){free.reset(0,x,y,0);free.mode=mode;free.last=serial;free.power=amount;free.ttl=mode==23?18:28;}
    }
    public void hurt(int amount,boolean terrain) {hurtFrom(amount,terrain?2:0);}
    public void hurtFrom(int amount,int cause) {
        boolean terrain=cause==2;
        if(state!=PLAY || amount<=0 || invuln>0)return;
        int taken=progress.damage(amount,terrain);
        if(taken<=0)return;
        lastDamageKind=cause;feedback(24,0,rx,ry,Math.min(hp,taken));hp=Math.max(0,hp-taken);
        invuln=progress.invulnerability();
        if(hp==0)state=OVER;
    }
    public void defeated(Obj enemy) {
        if(!enemy.live || state!=PLAY)return;
        feedback(23,enemy.serial,enemy.x,enemy.y,1);enemy.live=false;
        kills++;
        combo++;
        comboTick=300;
        world.drop(enemy);
    }
}
