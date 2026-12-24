package e.e.a.internal.survival;
import java.util.Arrays;

/** Directed tests distinguish forward/rear fans, piercing caps, explosions, orbit, return and freeze. */
public final class CombatMechanicsGate {
    static int checks;
    static void ck(boolean pass,String msg){checks++;if(!pass)throw new AssertionError(msg);}
    static double hp(Run.Obj e){return e.hp;}
    static Run weapon(int id){return CombatGate.run(id);}
    static Run.Obj target(Run r,int k,float dx,float dy){return CombatGate.target(r,k,r.rx+dx,r.ry+dy,10000);}
    static void step(Run r,int n){CombatGate.tick(r,n,0);}
    static void fireThenUnequip(Run r){step(r,1);Arrays.fill(r.progress.weapons,0);Arrays.fill(r.progress.ultimates,false);}
    static int modes(Run r,int mode){int n=0;for(Run.Obj s:r.shots)if(s.live&&s.mode==mode)n++;return n;}
    static void pointing(){
        Run r=weapon(0);Run.Obj ahead=target(r,0,53,0),behind=target(r,0,-53,0);
        fireThenUnequip(r);step(r,25);ck(ahead.hp<10000&&behind.hp==10000,"forward only");
        r=weapon(1);ahead=target(r,0,53,0);behind=target(r,0,-53,0);fireThenUnequip(r);step(r,25);
        ck(ahead.hp==10000&&behind.hp<10000,"rear only");
        r=weapon(2);step(r,1);ck(modes(r,Combat.BULLET)==3,"basic spread three");
        int up=0,down=0;for(Run.Obj s:r.shots)if(s.live){if(s.vy<0)up++;if(s.vy>0)down++;}
        ck(up==1&&down==1,"diverging trajectories");
        r=weapon(32);step(r,1);int left=0,right=0;for(Run.Obj s:r.shots)if(s.live){if(s.vx<0)left++;if(s.vx>0)right++;}
        ck(left>0&&right>0,"evolved radial");
        r=weapon(3);Run.Obj[] row=new Run.Obj[5];for(int i=0;i<row.length;i++)row[i]=target(r,0,25+i*40,0);
        fireThenUnequip(r);step(r,42);ck(row[0].hp<10000&&row[1].hp<10000&&row[2].hp<10000&&row[3].hp==10000&&row[4].hp==10000,"pierce cap 3");
        r=weapon(4);Run.Obj air=target(r,0,72,-65);fireThenUnequip(r);step(r,60);ck(air.hp<10000,"curving shot reached out-of-lane target");
        r=weapon(25);fireThenUnequip(r);ck(modes(r,Combat.BEAM)==1,"one laser");
        r=weapon(55);fireThenUnequip(r);ck(modes(r,Combat.BEAM)==3,"prism branches");
    }
    static void mechanical(){
        Run r=weapon(5);step(r,1);Run.Obj o=r.shots[0];float ox=o.x,oy=o.y;step(r,12);
        ck(o.live&&Math.hypot(o.x-ox,o.y-oy)>12&&Math.abs(Math.hypot(o.x-r.rx,o.y-r.ry)-38)<.01,"orbit maintains separation");
        r=weapon(26);fireThenUnequip(r);o=r.shots[0];float peak=o.x;boolean back=false;for(int t=0;t<150;t++){step(r,1);if(!o.live)break;if(o.x<peak-2)back=true;peak=Math.max(peak,o.x);}
        ck(peak>r.rx+200&&back&&!o.live,"out-and-back path");
        r=weapon(11);Run.Obj e=target(r,0,-7,4);fireThenUnequip(r);step(r,7);ck(e.hp==10000&&modes(r,Combat.MINE)==1,"mine arming delay");
        step(r,4);ck(e.hp<10000&&modes(r,Combat.AREA)>0,"mine actual blast");
        r=weapon(41);e=target(r,0,-7,4);fireThenUnequip(r);step(r,9);ck(modes(r,Combat.AREA)>=3,"cluster mine child bursts");
        r=weapon(46);e=target(r,0,73,0);Run.Obj adj=target(r,0,80,-34);fireThenUnequip(r);step(r,28);
        ck(adj.hp<10000&&adj.dot>0&&e.dot>0,"large fire impact reached adjacent target and applied burn");
        r=weapon(47);e=target(r,0,68,0);adj=target(r,0,75,-38);fireThenUnequip(r);step(r,13);ck(e.slow>0&&adj.slow>0,"evolved ice area");
        r=weapon(43);e=target(r,0,80,0);fireThenUnequip(r);step(r,42);ck(modes(r,Combat.AREA)>=3,"poison spreads once");
        step(r,42);ck(modes(r,Combat.AREA)<=3,"no poison replication loop");
        r=weapon(14);e=target(r,0,100,0);fireThenUnequip(r);ck(modes(r,Combat.SUMMON)==1,"placed turret");step(r,1);
        ck(modes(r,Combat.BULLET)>0,"turret creates actual shots");
        r=weapon(29);e=target(r,0,150,-30);fireThenUnequip(r);o=r.shots[0];ox=o.x;step(r,30);ck(o.x>ox+35,"drone chases target");
        r=weapon(60);fireThenUnequip(r);ck(modes(r,Combat.ORBIT)==7,"ultimate paired orbit rings");
        r=weapon(61);fireThenUnequip(r);ck(modes(r,Combat.BEAM)==6,"ultimate directional beams");
        r=weapon(63);e=target(r,0,130,0);fireThenUnequip(r);ck(modes(r,Combat.BULLET)>0&&modes(r,Combat.TRAIL)>0,"inferno rain and ground");
        r=weapon(64);fireThenUnequip(r);ck(modes(r,Combat.AREA)==4,"cataclysm ground chain");
        r=weapon(65);fireThenUnequip(r);ck(modes(r,Combat.SUMMON)==5,"armada orbit and pursuit");
        r=weapon(66);fireThenUnequip(r);ck(modes(r,Combat.VORTEX)==2,"event horizon stationary and advancing");
        r=weapon(67);fireThenUnequip(r);ck(modes(r,Combat.BARRIER)==1&&modes(r,Combat.SUMMON)==3,"citadel dual functions");
    }
    public static void main(String[]args){pointing();mechanical();System.out.println("CombatMechanicsGate PASS "+checks+" directed assertions");}
}
