package e.e.a.internal.survival;
import java.util.Arrays;


/** Simulates the shipping Combat with controlled targets; no Android timing claims. */
public final class CombatGate {
    static int asserts;
    static void ck(boolean ok,String why){asserts++;if(!ok)throw new AssertionError(why);}
    static void arm(Run r,int id){
        Arrays.fill(r.progress.weapons,0);Arrays.fill(r.progress.ultimates,false);
        if(id>=60)r.progress.ultimates[id-60]=true;else r.progress.weapons[id%30]=id>=30?9:1;
    }
    static Run run(int id){Run r=new Run(123,0);arm(r,id);r.speed=0;return r;}
    static Run.Obj target(Run r,int kind,float x,float y,float hp){
        Run.Obj e=r.spawn(r.enemies,kind,x,y);e.hp=hp;e.r=10;return e;
    }
    static void tick(Run r,int events){r.ticks++;r.events=events;r.combat.step();}
    static void tick(Run r,int n,int events){for(int i=0;i<n;i++)tick(r,events);}
    static int count(Run.Obj[] a){int n=0;for(Run.Obj s:a)if(s.live)n++;return n;}
    static void roster(){
        int[] byMode=new int[14],states=new int[68];
        for(int k=0;k<68;k++){
            Run r=run(k);float y=r.ry;
            // Both sides, nearby orbit and ground, and a separate flying line.
            for(int i=0;i<38;i++)target(r,0,16+i*13,y+(i%7==0?-7:0),100000);
            for(int i=0;i<10;i++)target(r,0,75+i*32,y-48,100000);
            for(int t=0;t<260;t++){
                tick(r,t%30==0?31:0);
                if(k==28||k==58||k==67){
                    if(t%10==2){Run.Obj b=r.spawn(r.enemyShots,0,r.rx+25,y);b.r=4;b.power=3;r.combat.reflectIncoming(b);b.live=false;}
                }
                for(Run.Obj s:r.shots)if(s.live){byMode[s.mode]++;states[k]|=1<<s.mode;}
            }
            float damage=0;for(Run.Obj e:r.enemies)if(e.live)damage+=100000-e.hp;
            ck(r.combat.emitted>0&&damage>0,"no actual hits, k="+k+" emitted="+r.combat.emitted+" dmg="+damage);
            ck(count(r.shots)<=160&&r.combat.peakShots()<=160,"cap "+k);
            ck(states[k]!=0,"missing visible actor "+k);
        }
        for(int i=1;i<byMode.length;i++)ck(byMode[i]>0,"shape "+i);
        System.out.println("Combat roster: all 30 normal, 30 evolved, 8 ultimate dealt damage; all 13 visual/contact modes observed");
    }
    static void edgeAndIdentity(){
        for(int k=20;k<=24;k++){
            Run r=run(k);tick(r,90,0);ck(r.combat.emitted==0,"action without event "+k);
            int[] event={Run.LAND,Run.WHEELIE,Run.STOMP,Run.JUMP,Run.BOOST};
            tick(r,event[k-20]);long fired=r.combat.emitted;ck(fired>0,"event "+k);
            tick(r,8,0);ck(r.combat.emitted==fired,"action held "+k);
        }
        Run r=run(0);Run.Obj e=target(r,0,r.rx+20,r.ry,20);tick(r,52,0);
        ck(r.kills==1&&!e.live,"kill routing");
        Run v=run(30);Run.Obj shield=target(v,30,v.rx+100,v.ry,10000),unshield=target(v,0,v.rx+115,v.ry,10000);
        tick(v,10,0);ck(10000-shield.hp<10000-unshield.hp,"directional resistance");
        Run off=run(15);Run.Obj queued=target(off,0,760,off.ry,100);tick(off,15,0);ck(queued.hp==100&&off.combat.emitted==0,"no invisible lightning hit");
        Run invisible=run(25);Run.Obj ghost=target(invisible,38,180,invisible.ry,100);ghost.aux=125;
        tick(invisible,10,0);ck(ghost.hp==100,"phase immune");
        // A replacement at the same index is not treated as the old enemy hit by this beam.
        Run same=run(25);Run.Obj old=target(same,0,161,same.ry,1000);tick(same,2,0);
        ck(old.hp<1000,"beam first hit");float was=old.hp;tick(same,4,0);ck(old.hp==was,"per-target interval");
        int serial=old.serial;old.live=false;Run.Obj replacement=target(same,0,161,same.ry,1000);
        ck(old==replacement&&old.serial!=serial,"fixture slot reuse");tick(same,0);ck(old.hp<1000,"new serial eligible immediately");
    }
    static void statuses(){
        Run v=run(17);Run.Obj weak=target(v,0,v.rx+12,v.ry,1000);tick(v,4,0);ck(weak.slow>.95,"normal frozen");
        Run b=run(17);Run.Obj boss=target(b,50,b.rx+12,b.ry,1000);tick(b,4,0);ck(boss.slow>0&&boss.slow<=.38f,"boss freeze capped");
        arm(b,0);Arrays.fill(b.progress.weapons,0);tick(b,90,0);ck(boss.slow==0,"chill expires");
        Run burn=run(10);burn.speed=0;Run.Obj e=target(burn,0,burn.rx-6,burn.ry,99999);tick(burn,101,0);
        ck(e.dot>0&&burn.combat.statusTicks>0,"damage over time");
        Arrays.fill(burn.progress.weapons,0);for(Run.Obj s:burn.shots)s.live=false;
        tick(burn,180,0);ck(e.dot==0,"DoT expiry");float h=e.hp;tick(burn,90,0);ck(e.hp==h,"expired status is inert");
        Run p=run(27);Run.Obj center=target(p,0,p.rx+90,p.ry,99999),other=target(p,0,p.rx+115,p.ry,99999);
        float x=other.x;tick(p,6,0);ck(other.x<x&&center.live,"vortex pull");
        Run ice=run(62);for(int j=0;j<6;j++)target(ice,0,140+28*j,ice.ry,1000);
        tick(ice,2,0);int frozen=0;for(Run.Obj a:ice.enemies)if(a.slow>0)frozen++;ck(frozen==6,"all chain targets unique "+frozen);
    }
    static void guard(){
        Run g=run(28);Run.Obj b=g.spawn(g.enemyShots,0,g.rx,g.ry);ck(!g.combat.reflectIncoming(b),"unarmed guard");
        tick(g,0);b.y-=120;ck(!g.combat.reflectIncoming(b)&&b.live,"out of range");
        b.x=650;b.y=g.ry;b.kind=2;ck(g.combat.reflectIncoming(b)&&!b.live,"beam crosses barrier");
        Run.Obj bolt=g.spawn(g.enemyShots,5,g.rx,0);ck(!g.combat.reflectIncoming(bolt)&&bolt.live,"guard recharge");
        tick(g,74,0);ck(g.combat.reflectIncoming(bolt),"vertical strike");
        Run shield=run(28);tick(shield,0);while(shield.spawn(shield.shots,0,0,0)!=null){}
        Run.Obj full=shield.spawn(shield.enemyShots,0,shield.rx,shield.ry);ck(!shield.combat.reflectIncoming(full)&&full.live,"full pool not invisible immunity");
        Run r=run(0);r.progress.passives[19]=5;Run.Obj e=target(r,0,r.rx+12,r.ry,20);r.combat.thorns();ck(e.hp==10&&r.hp==30,"thorns nonrecursive");
    }
    static void intentionalStress(){
        Run r=run(0);for(int i=0;i<80;i++)target(r,0,20+(i%16)*42,240+i/16*15,100000000);
        // Intentionally non-legal overfull loadout to reach the hard cap, separate from realistic builds.
        Arrays.fill(r.progress.weapons,9);Arrays.fill(r.progress.ultimates,true);Arrays.fill(r.progress.passives,5);
        long[] micros=new long[2400];
        for(int i=0;i<micros.length;i++){long st=System.nanoTime();tick(r,i%3==0?31:0);micros[i]=System.nanoTime()-st;
            ck(count(r.shots)<=160&&count(r.enemies)==80,"capacity under pressure");
            for(Run.Obj f:r.shots)if(f.live)ck(Float.isFinite(f.x)&&Float.isFinite(f.y)&&Float.isFinite(f.power),"finite shot");
        }
        Arrays.sort(micros);
        ck(r.combat.saturated>0,"pool cap reached");
        System.out.println("Deliberately overfull max-load host experiment: peak="+r.combat.peakShots()+"/160, rejected="+r.combat.saturated+", broadCandidates="+r.combat.broadCandidates+", tick p95(us)="+micros[2280]/1000+" excluding Android renderer; not valid-build DPS");
    }
    public static void main(String[] args){roster();edgeAndIdentity();statuses();guard();intentionalStress();System.out.println("CombatGate PASS "+asserts+" assertions");}
}
