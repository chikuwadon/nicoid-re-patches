package e.e.a.internal.survival;

import java.util.Arrays;

/** Fixed-tick, screen-space arcade combat. Entity and contact storage belongs to one run.
 * Visuals use the same objects as collision: there are no invisible fallback hits on pool overflow. */
public final class Combat {
    public static final int BULLET=1, ORBIT=2, BEAM=3, AREA=4, TRAIL=5, SUMMON=6, SLASH=7,
        BARRIER=8, BOLT=9, MINE=10, VORTEX=11, RETURN=12, SPIKE=13;
    // Local behaviour flags. a/b on BEAM and BOLT always specify the visible segment delta.
    private static final int HOME=1, PULL=2, BURN=4, TOXIC=8, COLD=16, BLAST=32, SPREAD=64,
        ANCHOR=128, FLOOR=256, DRIFT=512, EXTEND=1024, CHAIN=2048, GUARD=4096, SAT=8192, CHASE=16384;
    private static final int MAX=160, E=80, GRID=48, COLS=20, ROWS=12;
    private static final float TAU=6.2831853f;
    // Definition order mirrors the stable ID table in Progress. Cooldowns are in 60Hz ticks.
    private static final int[] PERIOD={42,39,67,64,74,74,96,82,120,78,29,83,79,101,156,75,70,67,100,91,21,31,22,18,34,85,75,125,72,126};
    private static final float[] POWER={10,17,7,15,14,13,23,13,8,7,8,25,15,6,8,17,15,9,6,7,27,21,30,21,24,16,12,6,16,10};
    private final Run r;
    private final int[] ready=new int[38], born=new int[MAX], flags=new int[MAX], gap=new int[MAX], budget=new int[MAX];
    private final float[] phase=new float[MAX], reach=new float[MAX], spin=new float[MAX];
    private final int[][] seen=new int[MAX][E], lastHit=new int[MAX][E];
    private final int[] cell=new int[COLS*ROWS], next=new int[E], serial=new int[E], statusSerial=new int[E];
    private final int[] poison=new int[E], burn=new int[E], pStacks=new int[E], bStacks=new int[E], chill=new int[E], tickDot=new int[E];
    private final float[] pullX=new float[E],pullY=new float[E];
    private final float[] coldAmount=new float[E], pPower=new float[E], bPower=new float[E];
    private final int[] candidates=new int[E], chainVisit=new int[E];
    private int chainEpoch, guardReady, peakShots;
    private float maxEnemyR;
    public long attempts, emitted, saturated, contacts, broadCandidates, statusTicks, reflections;
    // Shared reach markers appear on every archetype, including triggered and reflective builds.
    static int widthPercent(int lv){return 100+(lv>=2?12:0)+(lv>=4?16:0)+(lv>=7?12:0);}
    public Combat(Run run){r=run;}
    public int peakShots(){return peakShots;}
    private int p(int n){return r.progress.passives[n];}
    private static int clamp(int n,int min,int max){return n<min?min:n>max?max:n;}
    private static float sq(float x){return x*x;}
    private static float cos(float a){return (float)Math.cos(a);}
    private static float sin(float a){return (float)Math.sin(a);}
    private float area(){return 1f+.10f*p(2);}
    private float shotSpeed(){return 1f+.10f*p(5);}
    private int duration(int ticks){return Math.max(1,(int)(ticks*(1f+.10f*p(6))));}
    private int count(int lv){return (lv>=3?1:0)+(lv>=6?1:0)+p(3)/2;}
    private int interval(int i,int lv){return Math.max(5,Math.round(PERIOD[i]*(1f-.06f*p(1))*(1f-.035f*(lv-1))));}
    private float power(int i,int lv,boolean evo){
        return POWER[i]*(1f+.18f*(lv-1))*(evo?1.25f:1f)*(1f+.10f*p(0));
    }
    public void step(){
        if(r.state!=Run.PLAY)return;
        tickStatus();
        buildGrid();
        for(Run.Obj f:r.fx) if(f.live&&++f.age>=f.ttl)f.live=false;
        int live=0;
        for(int i=0;i<r.shots.length;i++){
            Run.Obj s=r.shots[i];
            if(!s.live)continue;
            if(born[i]!=r.ticks)advance(i,s);
            if(s.live)live++;
        }
        for(int i=0;i<r.enemies.length;i++){
            Run.Obj e=r.enemies[i];
            if(e.live&&e.serial==serial[i]&&(pullX[i]!=0||pullY[i]!=0)){
                e.x+=Math.max(-2.5f,Math.min(2.5f,pullX[i]));
                float y=e.y+Math.max(-1.8f,Math.min(1.8f,pullY[i]));
                e.y=Math.min(r.world.groundY(e.x)-e.r,y);
            }
            pullX[i]=pullY[i]=0;
        }
        if(live>peakShots)peakShots=live;
        for(int i=0;i<30;i++){
            int rank=r.progress.weapons[i];
            if(rank<=0||r.ticks<ready[i])continue;
            int lv=Math.min(8,rank), event=i>=20&&i<=24?newEvent(i):0;
            if(event!=0&&(r.events&event)==0)continue;
            long old=emitted;
            cast(i,i+(rank>=9?30:0),lv,rank>=9);
            ready[i]=r.ticks+(old==emitted?6:interval(i,lv));
        }
        for(int i=0;i<8;i++) if(r.progress.ultimates[i]&&r.ticks>=ready[30+i]){
            long old=emitted;
            ultimate(i);
            ready[30+i]=r.ticks+(old==emitted?6:Math.max(18,(int)(ULT_PERIOD[i]*(1-.06f*p(1)))));
        }
    }
    private static int newEvent(int i){switch(i){case 20:return Run.LAND;case 21:return Run.WHEELIE;case 22:return Run.STOMP;case 23:return Run.JUMP;default:return Run.BOOST;}}
    private int make(int kind,int mode,float x,float y,float rad,float atk,int life,int opt,int cd,int hits){
        attempts++;
        for(int i=0;i<r.shots.length;i++)if(!r.shots[i].live){
            // Use run's single serial generator, identical to spawning other entity types.
            Run.Obj s=r.spawn(r.shots,kind,x,y);
            if(s==null)break;
            int lv=kind<30?r.progress.weapons[kind]:8;
            s.mode=mode;s.r=rad*widthPercent(lv)*.01f;s.power=atk;s.ttl=Math.max(1,life);s.hits=hits;
            born[i]=r.ticks;flags[i]=opt;gap[i]=Math.max(1,cd);budget[i]=Math.max(1,hits);
            phase[i]=reach[i]=spin[i]=0;Arrays.fill(seen[i],0);
            emitted++;return i;
        }
        saturated++;return -1;
    }
    private int shot(int k,int mode,float x,float y,float vx,float vy,float radius,float atk,int life,int f,int cd,int hits){
        int i=make(k,mode,x,y,radius,atk,life,f,cd,hits);
        if(i>=0){r.shots[i].vx=vx;r.shots[i].vy=vy;}
        return i;
    }
    private void fan(int k,float x,float y,float angle,float arc,int n,float v,float rad,float pow,int life,int fl,int hits){
        n=clamp(n,1,12);
        for(int j=0;j<n;j++){
            float a=angle+(n==1?0:arc*((float)j/(n-1)-.5f));
            shot(k,BULLET,x,y,cos(a)*v,sin(a)*v,rad,pow,life,fl,9999,hits);
        }
    }
    private void beam(int k,float x,float y,float len,float rise,float rad,float pow,int life,boolean anchored){
        int q=make(k,BEAM,x,y,rad,pow,life,anchored?ANCHOR:0,11,9999);
        if(q>=0){r.shots[q].a=len;r.shots[q].b=rise;}
    }
    private int field(int k,int mode,float x,float y,float rad,float pow,int life,int f,int cd){
        return make(k,mode,x,y,rad,pow,life,f,cd,9999);
    }
    private void orbit(int k,int n,float radius,float rad,float atk,int life,float rate,int fl,int cd){
        for(int j=0;j<n;j++){
            float a=TAU*j/n+r.ticks*rate;
            int i=field(k,ORBIT,r.rx+radius*cos(a),r.ry+radius*sin(a),rad,atk,life,fl,cd);
            if(i>=0){phase[i]=a;reach[i]=radius;spin[i]=rate;}
        }
    }
    private void summon(int k,int n,float atk,int life,int f){
        for(int j=0;j<n;j++){
            float a=TAU*(j+.25f)/n,x=r.rx+cos(a)*35,y=r.ry+sin(a)*24;
            if((f&FLOOR)!=0){x=r.rx+30+j*42;y=r.world.groundY(x)-9;}
            int q=field(k,SUMMON,x,y,9,atk,life,f,25);
            if(q>=0){phase[q]=a;spin[q]=.045f;reach[q]=40+j*8;}
        }
    }
    private float aheadY(int idx){return idx<0?r.ry:r.enemies[idx].y;}
    private void cast(int base,int k,int lv,boolean ev){
        float x=r.rx,y=r.ry,A=area(),S=shotSpeed(),P=power(base,lv,ev);
        int n=count(lv),pen=p(4)/2,ival=interval(base,lv),near;
        switch(base){
        case 0:
            if(ev)beam(k,x,y,720,0,5*A,P*.76f,duration(32),true);
            else fan(k,x,y,0,n>1?.20f:.10f,1+Math.min(n,2),7*S,4*A,P,112,0,1+pen);break;
        case 1:fan(k,x,y,3.1415927f,ev?1.06f:.24f,(ev?4:1)+Math.min(n,3),7*S,4*A,P,96,0,1+pen);break;
        case 2:fan(k,x,y,0,ev?TAU*(7f/8):.95f,(ev?8:3)+Math.min(n,3),6*S,4*A,P,105,0,1+pen);break;
        case 3:fan(k,x,y,0,.12f,1+(ev?n/3:0),(ev?12:8)*S,(ev?7:4)*A,P,ev?140:96,0,(ev?12:3)+pen+lv/3);break;
        case 4:fan(k,x,y,-.28f,ev?2.5f:.45f,(ev?4:1)+Math.min(n,3),4.6f*S,6*A,P,duration(148),HOME,1+pen);break;
        case 5:orbit(k,(ev?3:1)+Math.min(n,3),(ev?52:38)*A,10*A,P,ival,.070f,0,19);break;
        case 6:orbit(k,ev?2:1,(ev?72:48)*A,(ev?25:16)*A,P,ival,.039f,0,27);break;
        case 7:orbit(k,ev?3:1,(ev?78:50)*A,14*A,P,ival,.061f,EXTEND,16);break;
        case 8:summon(k,(ev?3:1)+Math.min(1,n/2),P,ival,SAT);break;
        case 9:orbit(k,(ev?2:1)+Math.min(1,n/2),32*A,(ev?16:11)*A,P,ival,ev?.125f:.087f,0,ev?6:10);break;
        case 10:field(k,TRAIL,x-7,r.world.groundY(x)-5,(ev?32:21)*A,P,duration(ev?185:98),FLOOR|DRIFT|BURN,26);break;
        case 11:field(k,MINE,x-6,r.world.groundY(x)-6,11*A,P,duration(ev?180:150),FLOOR|DRIFT|BLAST|(ev?CHAIN:0),9999);break;
        case 12:
            near=nearest(x+120,y,260,-1);float sx=near<0?x+85:r.enemies[near].x;
            for(int j=0;j<(ev?4:1)+Math.min(2,n/2);j++){
                float xx=sx+j*27;field(k,SPIKE,xx,r.world.groundY(xx)-17,(ev?26:19)*A,P,36,FLOOR|DRIFT,18);
            }break;
        case 13:
            near=nearest(x+58,y,190,-1);float px=near<0?x+48:r.enemies[near].x;
            field(k,AREA,px,r.world.groundY(px)-7,(ev?45:31)*A,P,duration(ev?160:104),FLOOR|DRIFT|TOXIC|(ev?SPREAD:0),32);break;
        case 14:summon(k,ev?3:1,P,duration(ival),FLOOR|DRIFT);break;
        case 15:lightning(k,x,y,P,ev?3+Math.min(2,n):1,ev?156:112,0);break;
        case 16:fan(k,x,y,0,.25f,1+Math.min(1,n/2),5.4f*S,(ev?12:7)*A,P,135,BURN|BLAST|(ev?SPREAD:0),1);break;
        case 17:fan(k,x,y,0,.35f,1+Math.min(2,n/2),6.2f*S,7*A,P,115,COLD|(ev?BLAST|SPREAD:0),1+pen);break;
        case 18:shot(k,VORTEX,x+10,y,1.9f*S,0,(ev?42:25)*A,P,duration(ev?180:125),PULL,18,9999);break;
        case 19:shot(k,BULLET,x,y,(ev?3.6f:2.8f)*S,0,(ev?24:15)*A,P,duration(188),0,10,(ev?28:8)+pen);break;
        case 20:field(k,AREA,x,r.world.groundY(x)-10,(ev?116:61)*A*(1+.1f*p(10)),P,15,0,9999);break;
        case 21:case 24:
            for(int j=0;j<(ev&&base==21?3:1);j++)
                shot(k,SLASH,x+j*26,y,(base==24?(ev?9:6):4.2f)*S,0,(ev?32:20)*A,P,ev?105:66,0,9999,9999);break;
        case 22:field(k,AREA,x,r.world.groundY(x)-12,(ev?81:48)*A,P,12,ev?CHAIN:0,9999);break;
        case 23:field(k,SLASH,x+14,y-6,(ev?82:43)*A,P,15,ANCHOR,9999);break;
        case 25:
            beam(k,x,y,720,0,(ev?6:4)*A,P,18,true);
            if(ev){beam(k,x,y,660,-188,5*A,P*.82f,18,true);beam(k,x,y,360,112,5*A,P*.82f,18,true);}break;
        case 26:
            for(int j=0;j<(ev?3:1)+Math.min(1,n/2);j++){
                int b=shot(k,RETURN,x,y,6.5f*S,ev?(j-1)*1.7f:0,10*A,P,duration(120),0,22,9999);
                if(b>=0)reach[b]=ev?285:215;
            }break;
        case 27:near=nearest(x+90,y,330,-1);
            field(k,VORTEX,near<0?x+115:r.enemies[near].x,aheadY(near),(ev?79:47)*A,P,duration(ev?134:90),PULL,20);break;
        case 28:field(k,BARRIER,x,y,(ev?61:37)*A,P,ival,GUARD|ANCHOR,9999);break;
        case 29:summon(k,(ev?3:1)+Math.min(1,n/2),P,ival,CHASE);break;
        default:break;
        }
    }
    private static final int[] ULT_PERIOD={72,72,78,78,65,105,104,93};
    private void ultimate(int id){
        int k=60+id;float a=area(),x=r.rx,y=r.ry;int n;
        switch(id){
        case 0:
            orbit(k,4,39*a,15*a,power(9,8,true),ULT_PERIOD[id],.13f,0,8);
            orbit(k,3,72*a,18*a,power(5,8,true),ULT_PERIOD[id],-.075f,EXTEND,15);break;
        case 1:
            for(int j=-2;j<=2;j++)beam(k,x,y,720,j*117,7*a,power(25,8,true)*.75f,duration(48),true);
            beam(k,x,y,-200,0,6*a,power(0,8,true),duration(48),true);break;
        case 2:lightning(k,x,y,power(15,8,true),6,192,COLD);break;
        case 3:
            field(k,TRAIL,x-5,r.world.groundY(x)-6,48*a,power(10,8,true),duration(200),FLOOR|DRIFT|BURN,20);
            n=nearest(x+100,y,720,-1);
            if(n>=0){Run.Obj e=r.enemies[n];shot(k,BULLET,e.x,e.y-88,0,5,15*a,power(16,8,true),85,BLAST|BURN|SPREAD,9999,1);}
            break;
        case 4:
            for(int j=0;j<4;j++){float xx=x+j*74;field(k,AREA,xx,r.world.groundY(xx)-10,62*a,power(20,8,true),22,CHAIN,9999);}
            break;
        case 5:
            summon(k,3,power(29,8,true),ULT_PERIOD[id],CHASE);
            summon(k,2,power(8,8,true),ULT_PERIOD[id],SAT);break;
        case 6:
            n=nearest(x+110,y,500,-1);
            field(k,VORTEX,n<0?x+110:r.enemies[n].x,aheadY(n),90*a,power(27,8,true),duration(135),PULL,13);
            shot(k,VORTEX,x+15,y,2.4f*shotSpeed(),0,45*a,power(18,8,true),duration(115),PULL,16,9999);break;
        case 7:
            field(k,BARRIER,x,y,78*a,power(28,8,true),ULT_PERIOD[id],GUARD|ANCHOR,9999);
            summon(k,3,power(14,8,true),duration(ULT_PERIOD[id]),FLOOR|DRIFT);break;
        default:break;
        }
    }
    private static float segment2(float x,float y,float x1,float y1,float x2,float y2){
        float dx=x2-x1,dy=y2-y1,s=dx*dx+dy*dy;
        if(s<.001f)return sq(x-x1)+sq(y-y1);
        float t=Math.max(0,Math.min(1,((x-x1)*dx+(y-y1)*dy)/s));
        return sq(x-x1-t*dx)+sq(y-y1-t*dy);
    }
    private static int gx(float x){return clamp((int)((x+96)/GRID),0,COLS-1);}
    private static int gy(float y){return clamp((int)((y+72)/GRID),0,ROWS-1);}
    private static boolean onStage(Run.Obj e){return e.x+e.r>=0&&e.x-e.r<=720&&e.y+e.r>=0&&e.y-e.r<=400;}
    private void buildGrid(){
        Arrays.fill(cell,-1);maxEnemyR=1;
        for(int i=0;i<r.enemies.length;i++){Run.Obj e=r.enemies[i];serial[i]=e.live?e.serial:0;
            if(!e.live||!onStage(e)||!r.world.canHit(e))continue;
            int c=gy(e.y)*COLS+gx(e.x);next[i]=cell[c];cell[c]=i;
            if(e.r>maxEnemyR)maxEnemyR=e.r;
        }
    }
    private int query(float x1,float y1,float x2,float y2,float pad){
        pad+=maxEnemyR;
        int left=gx(Math.min(x1,x2)-pad),right=gx(Math.max(x1,x2)+pad),
            top=gy(Math.min(y1,y2)-pad),bottom=gy(Math.max(y1,y2)+pad),n=0;
        for(int yy=top;yy<=bottom;yy++)for(int xx=left;xx<=right;xx++){
            for(int j=cell[yy*COLS+xx];j>=0;j=next[j])candidates[n++]=j;
        }broadCandidates+=n;return n;
    }
    private int nearest(float x,float y,float range,int visit){
        // Used only on cast/summon cadence, not per enemy/shot candidate. Also safe before grid rebuild.
        float d=range*range;int best=-1;
        for(int j=0;j<r.enemies.length;j++){
            Run.Obj e=r.enemies[j];if(!e.live||!onStage(e)||!r.world.canHit(e)||(visit>=0&&chainVisit[j]==visit))continue;
            float dst=sq(e.x-x)+sq(e.y-y);if(dst<d){best=j;d=dst;}
        }return best;
    }
    private void lightning(int k,float x,float y,float atk,int links,float chainRange,int fl){
        int visit=++chainEpoch;
        if(visit<=0){Arrays.fill(chainVisit,0);visit=chainEpoch=1;}
        for(int j=0;j<links;j++){
            int target=nearest(x,y,j==0?782:chainRange,visit);if(target<0)break;
            Run.Obj e=r.enemies[target];float ex=e.x,ey=e.y;chainVisit[target]=visit;
            // Delay one tick so the same visible arc is used for both impact and presentation.
            int q=make(k,BOLT,j==0?ex:x,j==0?Math.max(-20,ey-120):y,4,atk*(1-.055f*j),8,fl,9999,1);
            if(q<0)break;
            Run.Obj s=r.shots[q];s.a=ex-s.x;s.b=ey-s.y;s.last=target;s.aux=0;
            boltSerial[q]=e.serial;x=ex;y=ey;
        }
    }
    private final int[] boltSerial=new int[MAX];
    private void advance(int i,Run.Obj s){
        int f=flags[i];
        float oldX=s.prevX=s.x,oldY=s.prevY=s.y;
        s.age++;
        if(s.age>s.ttl){s.live=false;return;}
        if((f&ANCHOR)!=0){s.x=r.rx+(s.mode==SLASH?14:0);s.y=r.ry-(s.mode==SLASH?6:0);}
        if((f&DRIFT)!=0)s.x-=r.speed/60f;
        if((f&FLOOR)!=0)s.y=r.world.groundY(s.x)-(s.mode==SPIKE?17:s.mode==SUMMON?9:6);
        if(s.mode==BARRIER){s.last=Math.max(0,guardReady-r.ticks);return;}
        if(s.mode==BOLT){
            int j=s.last;Run.Obj e=r.enemies[j];
            if(s.age==1&&e.live&&e.serial==boltSerial[i]&&onStage(e)&&r.world.canHit(e)){
                s.a=e.x-s.x;s.b=e.y-s.y;contacts++;strike(j,s.power,s.x,s.y,f);
            }
            return;
        }
        if(s.mode==SUMMON){
            if((f&SAT)!=0){float a=phase[i]+s.age*spin[i];s.x=r.rx+cos(a)*reach[i];s.y=r.ry+sin(a)*reach[i];}
            if((f&CHASE)!=0){
                if(s.age==1||s.age%9==0){
                    int j=nearest(s.x,s.y,620,-1);
                    float a=phase[i]+s.age*.06f;
                    s.a=(j<0?r.rx+45:r.enemies[j].x)+cos(a)*24;
                    s.b=(j<0?r.ry-25:r.enemies[j].y)+sin(a)*22;
                }
                s.x+=Math.max(-4,Math.min(4,(s.a-s.x)*.14f));s.y+=Math.max(-4,Math.min(4,(s.b-s.y)*.14f));
            }
            if(s.age%31==1){
                int j=nearest(s.x,s.y,540,-1);
                if(j>=0){
                    Run.Obj e=r.enemies[j];float dx=e.x-s.x,dy=e.y-s.y,dist=(float)Math.sqrt(dx*dx+dy*dy);
                    float v=6*shotSpeed()/Math.max(.001f,dist);
                    shot(s.kind,BULLET,s.x,s.y,dx*v,dy*v,4*area(),s.power,110,0,9999,1+p(4)/2);
                }
            }
            if((f&CHASE)==0){if(s.x< -60)s.live=false;return;}
        }
        if(s.mode==ORBIT){
            float a=phase[i]+spin[i]*s.age,rr=reach[i]*((f&EXTEND)!=0?.72f+.28f*sin(a*2.3f):1f);
            s.x=r.rx+cos(a)*rr;s.y=r.ry+sin(a)*rr;
        }else if((f&HOME)!=0){
            if(s.age==1||s.age%6==0){
                int j=nearest(s.x,s.y,520,-1);
                if(j>=0){
                    Run.Obj e=r.enemies[j];float dx=e.x-s.x,dy=e.y-s.y,d=(float)Math.sqrt(dx*dx+dy*dy);
                    if(d>1){float v=5.3f*shotSpeed()/d;s.vx=.24f*s.vx+.76f*dx*v;s.vy=.24f*s.vy+.76f*dy*v;}
                }
            }
            s.x+=s.vx;s.y+=s.vy;
        }else if(s.mode==RETURN){
            if(s.aux!=0||s.x>=r.rx+reach[i]||s.age>=s.ttl*3/5){
                s.aux=1;float dx=r.rx-s.x,dy=r.ry-s.y,d=(float)Math.sqrt(dx*dx+dy*dy);
                if(d<9){s.live=false;return;}s.vx=dx/d*7.5f*shotSpeed();s.vy=dy/d*7.5f*shotSpeed();
            }
            s.x+=s.vx;s.y+=s.vy;
        }else {s.x+=s.vx;s.y+=s.vy;}
        if(s.x< -s.r-8||s.x>728+s.r||s.y< -s.r-8||s.y>408+s.r){s.live=false;return;}
        if(s.mode==MINE&&s.age<8)return;
        if((s.mode==AREA||s.mode==TRAIL||s.mode==SPIKE)&&s.age>1&&s.age%4!=1)return;
        if((f&TOXIC)!=0&&(f&SPREAD)!=0&&s.age==41){
            for(int j=-1;j<=1;j+=2){float xx=s.x+j*40;field(s.kind,AREA,xx,r.world.groundY(xx)-7,s.r*.71f,s.power,duration(70),FLOOR|DRIFT|TOXIC,26);}
        }
        float x1=s.x,y1=s.y,x2=x1,y2=y1;
        if(s.mode==BEAM){x2+=s.a;y2+=s.b;}
        else if(s.mode==BULLET||s.mode==RETURN||s.mode==ORBIT){x1=oldX;y1=oldY;}
        float pad=s.r*((f&PULL)!=0?1.55f:1);
        int n=query(x1,y1,x2,y2,pad);
        for(int z=0;z<n&&s.live;z++){
            int j=candidates[z];Run.Obj e=r.enemies[j];if(!e.live||e.serial!=serial[j]||!r.world.canHit(e))continue;
            float d=segment2(e.x,e.y,x1,y1,x2,y2),radius=s.r+e.r;
            if((f&PULL)!=0&&d<sq(pad+e.r)){
                // Direct displacement is capped and boss-weighted. Never pull through the floor.
                float lever=(e.kind>=50?.014f:.055f)*(1+.08f*p(28));
                pullX[j]+=(s.x-e.x)*lever;pullY[j]+=(s.y-e.y)*lever;
            }
            if(d>radius*radius||(seen[i][j]==e.serial&&r.ticks-lastHit[i][j]<gap[i]))continue;
            seen[i][j]=e.serial;lastHit[i][j]=r.ticks;contacts++;
            if(s.mode==MINE){
                s.live=false;blast(s.kind,s.x,s.y,s.r*4.5f,s.power,f&CHAIN);break;
            }
            float ex=e.x,ey=e.y;
            strike(j,s.power,x1,y1,f);
            if((f&BLAST)!=0){
                s.live=false;blast(s.kind,ex,ey,((f&SPREAD)!=0?61:36)*area(),s.power*.85f,f&(BURN|COLD));break;
            }
            if((f&CHAIN)!=0&&s.aux==0){
                s.aux=1;blast(s.kind,ex+30,ey,53*area(),s.power*.70f,0);
            }
            if(--budget[i]<=0){s.live=false;break;}
        }
    }
    private void blast(int kind,float x,float y,float rad,float atk,int fl){
        field(kind,AREA,x,y,rad,atk,12,fl&~CHAIN,9999);
        if((fl&CHAIN)!=0)for(int j=-1;j<=1;j+=2)
            field(kind,AREA,x+j*rad*.85f,y-8,rad*.72f,atk*.70f,14,0,9999);
    }
    private void prepareStatus(int j,Run.Obj e){
        if(statusSerial[j]==e.serial)return;
        statusSerial[j]=e.serial;burn[j]=poison[j]=chill[j]=tickDot[j]=bStacks[j]=pStacks[j]=0;
        coldAmount[j]=pPower[j]=bPower[j]=0;e.dot=e.slow=0;
    }
    private void strike(int j,float atk,float sx,float sy,int f){
        Run.Obj e=r.enemies[j];
        if(!e.live||!r.world.canHit(e))return;
        float scale=r.world.damageScale(e,sx,sy);
        if(!(scale>0)||!(atk>0))return;
        prepareStatus(j,e);
        float power=atk*scale*(e.kind>=50?1+.10f*p(27):1)
            *(r.comboTick>0?1+Math.min(.30f,r.combo*.012f*p(29)):1);
        boolean critical=p(7)>0&&r.rng.nextInt(100)<4*p(7);if(critical)power*=1.5f;
        if(!(power>0)||Float.isInfinite(power))return;
        r.feedback(critical?21:20,e.serial,e.x,e.y,Math.min(power,e.hp));e.hp-=power;
        if(e.hp<=0){r.defeated(e);return;}
        float boost=1+.08f*p(28);
        if((f&BURN)!=0){burn[j]=duration(90);bStacks[j]=Math.min(3,bStacks[j]+1);bPower[j]=Math.max(bPower[j],power*.17f*boost);}
        if((f&TOXIC)!=0){poison[j]=duration(144);pStacks[j]=Math.min(4,pStacks[j]+1);pPower[j]=Math.max(pPower[j],power*.12f*boost);}
        if((f&COLD)!=0){chill[j]=Math.max(chill[j],duration((int)(42*boost)));coldAmount[j]=e.kind>=50?.38f:1f;e.slow=coldAmount[j];}
        e.dot=bPower[j]*bStacks[j]+pPower[j]*pStacks[j];
    }
    private void tickStatus(){
        for(int j=0;j<r.enemies.length;j++){
            Run.Obj e=r.enemies[j];if(!e.live)continue;prepareStatus(j,e);
            if(chill[j]>0){chill[j]--;float t=chill[j]>23?1:chill[j]/23f;e.slow=coldAmount[j]*t;}
            if(burn[j]==0&&poison[j]==0){tickDot[j]=0;continue;}
            if(++tickDot[j]>=30){
                tickDot[j]=0;
                if(r.world.canHit(e)){r.feedback(22,e.serial,e.x,e.y,Math.min(e.hp,e.dot));e.hp-=e.dot;statusTicks++;if(e.hp<=0){r.defeated(e);continue;}}
            }
            if(burn[j]>0&&--burn[j]==0){bStacks[j]=0;bPower[j]=0;}
            if(poison[j]>0&&--poison[j]==0){pStacks[j]=0;pPower[j]=0;}
            e.dot=bPower[j]*bStacks[j]+pPower[j]*pStacks[j];
        }
    }
    /** Called after actual damage (not dodge or terrain). No call back into Run.hurt. */
    public void thorns(){
        int lv=p(19);if(lv<=0||r.state!=Run.PLAY)return;
        int j=nearest(r.rx,r.ry,85,-1);
        if(j>=0){
            // Pool exhaustion may drop this cosmetic spark only; damage reflection itself has no travelling collider.
            Run.Obj fx=r.spawn(r.fx,28,r.enemies[j].x,r.enemies[j].y);
            if(fx!=null){fx.r=14;fx.mode=AREA;fx.ttl=8;}
            strike(j,10f*(1+.10f*p(0))*.2f*lv,r.rx,r.ry,0);
        }
    }
    /** Called once per live enemy shot, before body contact. Never reflects terrain or enemy bodies.
     * A full player pool cannot invisibly cancel a hostile projectile. */
    public boolean reflectIncoming(Run.Obj b){
        if(b==null||!b.live||r.state!=Run.PLAY||r.ticks<guardReady)return false;
        if(r.progress.weapons[28]<=0&&!r.progress.ultimates[7])return false;
        Run.Obj shield=null;
        for(Run.Obj s:r.shots)if(s.live&&s.mode==BARRIER&&s.age<=s.ttl&&(shield==null||s.r>shield.r))shield=s;
        if(shield==null)return false;
        float d=b.kind==2?segment2(r.rx,r.ry,b.x,b.y,0,b.y):
            b.kind==5?segment2(r.rx,r.ry,b.x,b.y,b.x,r.world.groundY(b.x)):sq(b.x-r.rx)+sq(b.y-r.ry);
        if(d>sq(shield.r+b.r))return false;
        int j=nearest(r.rx,r.ry,660,-1);
        float dx=j<0?1:r.enemies[j].x-r.rx,dy=j<0?0:r.enemies[j].y-r.ry,
            dst=(float)Math.sqrt(dx*dx+dy*dy);
        if(dst<1){dx=1;dy=0;dst=1;}
        float v=7*shotSpeed()/dst;
        int q=shot(shield.kind,BULLET,r.rx,r.ry,dx*v,dy*v,6*area(),shield.power+Math.max(0,b.power)*.5f,112,0,9999,2+p(4)/2);
        if(q<0)return false;
        b.live=false;reflections++;
        int lv=clamp(r.progress.weapons[28],1,8);
        guardReady=r.ticks+Math.max(8,interval(28,lv)/(shield.kind==67?4:shield.kind>=30?3:1));return true;
    }
}
