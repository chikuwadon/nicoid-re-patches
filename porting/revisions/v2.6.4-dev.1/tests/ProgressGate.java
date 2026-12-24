package e.e.a.internal.survival;
import java.util.*;
/** JVM progression gate. Tests use the real Run + public reward methods. Prepared loadouts isolate recipes. */
public final class ProgressGate {
    static int checks, acquired, maxed, evolutions, combinations, passives;
    static void ok(boolean c,String s){if(!c)throw new AssertionError(s);checks++;}
    static int byName(String[] choices,String prefix,String name){
        for(int i=0;i<choices.length;i++)if(choices[i].startsWith(prefix+"　"+name+"　")||choices[i].startsWith(prefix+"　"+name+"\n"))return i;
        return -1;
    }
    static void press(Run r,int i){
        int t=r.progress.generation();ok(i>=0,"missing required candidate "+Arrays.toString(r.progress.choices()));ok(r.progress.choose(i,t),"commit");ok(!r.progress.choose(i,t),"stale generation committed");
    }
    static void level(Run r){ok(r.state==Run.PLAY,"not playing");int n=r.progress.neededXP();r.progress.addXp(n-r.xp);r.progress.step();ok(r.state==Run.CHOICE,"not choosing");}
    static void chest(Run r){ok(r.state==Run.PLAY,"not playing");r.pendingChests++;r.progress.step();ok(r.state==Run.CHEST,"not a chest");}
    static void constrain(Run r,int weapon,int passive){
        int[] ws=r.progress.weapons,ps=r.progress.passives;
        if(weapon>=0){
            int n=0;for(int j=0;j<ws.length&&n<5;j++)if(j!=weapon){n++;ws[j]=8;}
        }else{Arrays.fill(ws,0);for(int j=0;j<6;j++)ws[j]=8;}
        if(passive>=0){
            int n=0;for(int j=0;j<ps.length&&n<5;j++)if(j!=passive){n++;ps[j]=5;}
        }else{for(int j=0;j<6;j++)ps[j]=5;}
    }
    static void allWeapons(){
        // Real seeded offers: every normally selectable base weapon can be acquired aside from starter.
        boolean[] found=new boolean[30];for(int seed=1;seed<=4000&&acquired<30;seed++){
            Run r=new Run(97L*seed,seed%30);level(r);
            String[] opts=r.progress.choices();for(int w=0;w<30;w++)if(!found[w]){
                int k=byName(opts,"新規",Progress.WEAPON[w]);if(k>=0){press(r,k);ok(r.progress.weapons[w]==1&&r.progress.seenWeapons[w],"new");found[w]=true;acquired++;break;}
            }
        }
        ok(acquired==30,"seed space does not reach every base");
        for(int w=0;w<30;w++){
            Run r=new Run(999-w,w);Progress p=r.progress;
            constrain(r,w,-1);
            for(int lv=1;lv<8;lv++){
                level(r);int idx=byName(p.choices(),"強化",Progress.WEAPON[w]);int before=p.weaponCount();press(r,idx);
                ok(p.weapons[w]==lv+1&&p.weaponCount()==before,"max slot upgrade");
            }
            maxed++;Arrays.fill(p.weapons,0);p.weapons[w]=8;Arrays.fill(p.passives,0);
            chest(r);ok(byName(p.choices(),"進化",Progress.EVOLUTION[w])<0,"missing passive should block recipe");press(r,0);
            Arrays.fill(p.weapons,0);p.weapons[w]=7;Arrays.fill(p.passives,0);p.passives[Progress.PAIR[w]]=1;
            chest(r);ok(byName(p.choices(),"進化",Progress.EVOLUTION[w])<0,"rank seven");press(r,0);
            Arrays.fill(p.weapons,0);p.weapons[w]=8;Arrays.fill(p.passives,0);p.passives[Progress.PAIR[w]]=1;
            chest(r);ok(byName(p.choices(),"進化",Progress.EVOLUTION[w])==0,"not priority");press(r,0);
            ok(p.weapons[w]==9&&p.weaponCount()==1&&p.passives[Progress.PAIR[w]]==1&&p.seenEvolutions[w],"replaced wrong slot");evolutions++;
        }
    }
    static void fusions(){
        for(int u=0;u<8;u++){
            int a=Progress.ULT_A[u],b=Progress.ULT_B[u];Run r=new Run(2200+u,a);Progress p=r.progress;
            p.weapons[a]=p.weapons[b]=8;p.seenWeapons[b]=true;p.passives[Progress.PAIR[a]]=p.passives[Progress.PAIR[b]]=1;
            chest(r);press(r,byName(p.choices(),"進化",Progress.EVOLUTION[a]));
            chest(r);ok(byName(p.choices(),"合成",Progress.ULTIMATE[u])<0,"requires 2 evos");press(r,byName(p.choices(),"進化",Progress.EVOLUTION[b]));
            chest(r);int yes=byName(p.choices(),"合成",Progress.ULTIMATE[u]);ok(yes==0&&p.choices().length>=2,"optional transform");press(r,1);
            ok(!p.ultimates[u]&&p.weapons[a]==9&&p.weapons[b]==9,"decline didn't leave sources");int count=p.weaponCount();
            chest(r);press(r,byName(p.choices(),"合成",Progress.ULTIMATE[u]));
            ok(p.weapons[a]==0&&p.weapons[b]==0&&p.weaponCount()==count-1&&p.ultimates[u]&&p.seenUltimates[u]&&p.seenEvolutions[a]&&p.seenEvolutions[b],"fusion bookkeeping");
            Arrays.fill(p.seenWeapons,true);Arrays.fill(p.passives,0);for(int i=0;i<6;i++)p.passives[i]=5;Arrays.fill(p.weapons,0);
            level(r);for(String s:p.choices())ok(!s.startsWith("新規　"),"consumed source redrawn");
            combinations++;
        }
    }
    static void allPassives(){
        for(int a=0;a<30;a++){
            Run r=new Run(14+a,0);Progress p=r.progress;constrain(r,-1,a);
            // At five passive slots any legal sixth is eligible. Once acquired it is the only growing passive.
            for(int calls=0;p.passives[a]==0&&calls<2000;calls++){
                level(r);int k=byName(p.choices(),"新規",Progress.PASSIVE[a]);
                if(k>=0)press(r,k);else{
                    // Start other offered unlock at 1 then discard only this artificial sixth slot.
                    press(r,0);for(int j=0;j<30;j++)if(p.passives[j]==1)p.passives[j]=0;
                }
            }
            ok(p.passives[a]==1,"new passive "+a);int rolls=r.rerolls,hp=r.maxHp;
            for(int lv=1;lv<5;lv++){
                level(r);press(r,byName(p.choices(),"強化",Progress.PASSIVE[a]));ok(p.passives[a]==lv+1&&p.passiveCount()==6,"progressive passive");
            }
            ok(p.seenPassives[a],"discovery");
            if(a==14)ok(r.maxHp==hp+2,"max life milestones");
            if(a==23)ok(r.rerolls==rolls+4,"reroll grants");
            passives++;
        }
    }
    static void full(Run r) {Arrays.fill(r.progress.weapons,0);Arrays.fill(r.progress.passives,0);for(int i=0;i<6;i++){r.progress.weapons[i]=8;r.progress.passives[i]=5;}r.progress.passives[5]=0;r.progress.passives[24]=5;}
    static void priority(){
        for(int w=0;w<30;w++)for(int seed=0;seed<8;seed++){
            Run r=new Run(seed,w);Progress p=r.progress;level(r);String[] labels=p.choices();
            ok(labels.length==3&&byName(labels,"強化",Progress.WEAPON[w])==0,"fresh build-direction priority");
            ok(!labels[1].equals(labels[2]),"priority lost diversity");
            press(r,1); // declining the upgrade is always legal.
            ok(p.weapons[w]==1,"forced direction");
        }
        for(int w=0;w<30;w++){
            Run r=new Run(100+w,w);Progress p=r.progress;int mate=Progress.PAIR[w];p.weapons[w]=8;
            level(r);String[] labels=p.choices();
            ok(byName(labels,"新規",Progress.PASSIVE[mate])==0,"Lv8 ingredient rescue");
            press(r,0);ok(p.passives[mate]==1&&p.weapons[w]==8,"Lv8 recipe ingredient");
            chest(r);press(r,byName(p.choices(),"進化",Progress.EVOLUTION[w]));ok(p.weapons[w]==9,"Lv8+ingredient route");
            Run no=new Run(202+w,w);no.progress.weapons[w]=8;int count=0;for(int i=0;i<30&&count<6;i++)if(i!=mate){no.progress.passives[i]=5;count++;}
            level(no);ok(byName(no.progress.choices(),"新規",Progress.PASSIVE[mate])<0,"ingredient overwrites full inventory");
        }
        Run r=new Run(77,0);r.distance=100;r.progress.step();ok(r.xp==5,"intro distance XP");r.distance=1500;r.progress.step();ok(r.xp==65&&r.state==Run.CHOICE,"intro bonus boundary");r.distance=1600;int old=r.xp;while(r.state==Run.CHOICE)press(r,0);old=r.xp;r.progress.step();ok(r.xp==old+3,"post-intro reward");
    }
    static void bounds(){
        Run r=new Run(888,-999);Progress p=r.progress;ok(p.weapons[0]==1,"invalid starter");
        r.progress.addXp(10+24+40);r.progress.step();int[] xp={64,40,0};
        for(int i=0;i<3;i++){ok(r.xp==xp[i]&&r.level==i+2&&r.state==Run.CHOICE,"sequential XP "+i);int ticks=r.ticks;
            for(int j=0;j<120;j++)r.step();ok(r.ticks==ticks,"unpaused during choice");press(r,0);}
        ok(r.state==Run.PLAY,"resume");
        Run q=new Run(551,0);full(q);level(q);String[] f=q.progress.choices();ok(f.length==5&&new HashSet<String>(Arrays.asList(f)).size()==5,"full fallback");for(String s:f)ok(s.startsWith("補給　")||s.startsWith("レア補給　"),"new gear in full");
        int old=q.progress.generation();ok(q.progress.reroll(old)&&q.rerolls==1&&!q.progress.reroll(old)&&!q.progress.choose(0,old),"stale reroll");ok(q.progress.reroll()&&q.rerolls==0&&!q.progress.reroll(),"limit");press(q,0);
        Run g=new Run(981,0);g.progress.passives[21]=5;for(int i=0;i<10;i++)g.progress.addXp(1);ok(g.xp==14,"fractional xp lost");
        g=new Run(193,0);Run.Obj gem=g.spawn(g.gems,1,g.rx+2,g.ry);gem.power=3;g.progress.step();g.progress.step();ok(!gem.live&&g.xp==3,"gem consumed twice");
        gem=g.spawn(g.gems,1,-40,g.ry);g.progress.step();ok(!gem.live&&g.xp==3,"offscreen XP credited");
        g.distance=100;g.progress.step();g.progress.step();ok(g.xp==8,"distance credited twice");g.distance=200;g.progress.step();ok(g.xp==3&&g.state==Run.CHOICE,"missing interval");
        g=new Run(99,0);gem=g.spawn(g.gems,1,g.rx+84,g.ry);g.progress.step();ok(gem.mode==0,"base magnet too large");g.progress.passives[20]=5;g.progress.step();ok(gem.mode==1,"magnet upgrade");
        g=new Run(771,0);g.progress.passives[15]=5;g.progress.passives[17]=5;ok(g.progress.damage(1,true)==1&&g.progress.damage(10,true)==7,"terrain / armor");
        int avoided=0;for(int i=0;i<10000;i++)if(g.progress.damage(10,false)==0)avoided++;ok(avoided>1250&&avoided<1750,"dodge distribution");
        g.progress.passives[18]=5;ok(g.progress.invulnerability()==90,"invulnerable");g.progress.passives[21]=5;g.progress.addXp(Integer.MAX_VALUE);ok(g.xp==Integer.MAX_VALUE,"overflow");
        g.progress.step();ok(g.state==Run.CHOICE,"huge XP blocked or spent all at once");
        Run same=new Run(111,0),other=new Run(111,0);for(int i=0;i<50;i++){level(same);level(other);ok(Arrays.equals(same.progress.choices(),other.progress.choices()),"non-reproducible");press(same,0);press(other,0);}
    }
    public static void main(String[] args){allWeapons();fusions();allPassives();bounds();priority();System.out.println("ProgressGate PASS: "+checks+" assertions; acquisition "+acquired+"/30, Lv8 "+maxed+"/30, evolution "+evolutions+"/30, fusion "+combinations+"/8, passive acquire→Lv5 "+passives+"/30");}
}
