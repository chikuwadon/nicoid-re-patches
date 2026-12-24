package e.e.a.internal.survival;
import android.app.*;import android.content.*;import android.view.*;import android.os.*;import android.widget.*;import android.graphics.*;import android.graphics.drawable.*;import java.util.*;
/** Drives real production handlers and Paged Sheet.onMeasure. Host Android fixture, not device screenshots. */
public final class MenuGate {
 static int count;static void ok(boolean x,String m){if(!x)throw new AssertionError(m);count++;}
 static class App extends Application {final ClockStorageGate.Box box=new ClockStorageGate.Box();public SharedPreferences getSharedPreferences(String n,int m){ok(n.equals(RecordBook.FILE)&&m==0,"prefs");return box;}}
 static List<TextView> rows(Survival s){List<TextView> a=new ArrayList<>();for(View v:s.cards.children)if(v instanceof TextView)a.add((TextView)v);return a;}
 static Button btn(Survival s,String key){for(TextView b:rows(s))if(b instanceof Button&&b.value.startsWith(key))return (Button)b;throw new AssertionError("missing "+key+" page "+s.page);}
 static boolean contains(Survival s,String text){for(TextView v:rows(s))if(v.value.contains(text))return true;return false;}
 static void click(Survival s,String key){SystemClock.time+=301;btn(s,key).performClick();}
 static void back(Survival s){if(Build.VERSION.SDK_INT>=33)s.dialog.window.back.onBackInvoked();else s.dialog.kl.call(s.dialog,KeyEvent.KEYCODE_BACK,new KeyEvent());}
 static void frame(int t){Choreographer.c.frame(t*16666667L);}
 static void snapshot(Survival s,String phase,int index){
  int i=0;for(TextView row:rows(s)){String title=row.value.replace("\n"," | ");if(index==0)System.out.println("TREE "+phase+" #"+(++i)+" "+title);}
 }
 static void checkStyles(Survival s){
   Integer color=null,edge=null;int n=0;
   for(String name:s.run.progress.choices()){
    Button v=btn(s,name);ok(v.minH>=48&&v.startIcon instanceof GameGlyph,"48dp and glyph");
    ok(v.desc.toString().equals(v.value),"announcement");GradientDrawable bg=(GradientDrawable)((RippleDrawable)v.bg).content;
    if(color!=null)ok(bg.color==color&&bg.edge==edge,"equal treatment");color=bg.color;edge=bg.edge;
    ok(Survival.contrast(v.ink,bg.color)>=4.5,"card WCAG");ok(Survival.contrast(s.ink,s.surface)>=4.5&&Survival.contrast(s.accent,s.surface)>=4.5,"surface WCAG");
    Canvas c=new Canvas();v.startIcon.draw(c);ok(c.calls>=2&&c.depth==0,"geometry");++n;
   }
   ok(n>=3&&n<=5,"3..5 legal cards");ok(s.track.visible==View.VISIBLE&&s.track.a11y==View.IMPORTANT_FOR_ACCESSIBILITY_NO_HIDE_DESCENDANTS&&!s.playable(),"frozen visible canvas, inert");
 }
 static void one(int index){
  int[][] metrics={{360,800},{740,350},{820,900},{320,290},{270,480},{600,640}};int[] vh=metrics[index];View.width=vh[0];View.height=vh[1];
  Build.VERSION.SDK_INT=new int[]{26,28,37}[index%3];android.animation.ValueAnimator.enabled=index%2==0;
  App a=new App();Activity act=new Activity(a);e.e.a.UiDialogs.fg=new int[]{0xfffcfcfa,0xff17231c,0xff000000}[index%3];Survival.open(act);Survival s=(Survival)a.callbacks.iterator().next();
  ok(contains(s,"自転車ラン")&&contains(s,"サバイバル"),"title");snapshot(s,"title",index);
  click(s,"ほかのモード");ok(e.e.a.BikeRunSelector.anchor!=null&&e.e.a.BikeRunSelector.anchor.getTag()==s.dialog&&e.e.a.BikeRunSelector.anchor.getContext()==act,"old selector ABI");
  click(s,"操作ガイド");ok(contains(s,"2段ジャンプ")&&contains(s,"ウィリー"),"guide");back(s);
  String[] groups={"射撃","周回","設置","属性","アクション","特殊"};Set<String> gear=new HashSet<>();
  for(int g=0;g<6;g++){click(s,"初期武器");click(s,groups[g]);for(int w=g*5;w<g*5+5;w++){Button b=btn(s,Progress.WEAPON[w]);ok(b.startIcon instanceof GameGlyph&&b.value.contains(Progress.weaponEffect(w)),"effect");ok(b.value.contains(g==4?"操作に連動":"自動発動"),"trigger");gear.add(b.value);}
     if(g==4)snapshot(s,"starter",index);click(s,Progress.WEAPON[g*5+4]);ok(s.page==Survival.START&&s.starter==g*5+4&&new RecordBook(a).starterIndex()==g*5+4,"persist");}
  ok(gear.size()==30,"complete arsenal");
  click(s,"図鑑");for(String g:new String[]{"通常武器","進化武器","究極武器","パッシブ","敵・ボス","エリア"}){
   click(s,g);ok(contains(s,"未発見"),"unseen");int total=0;while(true){for(TextView v:rows(s))if(v.value.endsWith("未発見"))++total;
    if(!contains(s,"次の8件"))break;click(s,"次の8件");}
   ok(total==(g.equals("エリア")?16:g.equals("敵・ボス")?60:g.equals("究極武器")?8:30),"all paged "+g);
   click(s,"表示：すべて");ok(contains(s,"まだ発見"),"empty filter");back(s);
  }back(s);click(s,"走り出す");ok(s.playable()&&s.run.progress.weapons[29]==1,"live starter");
  s.run.progress.addXp(100);frame(0);frame(1);ok(s.page==Survival.REWARD,"level reward");snapshot(s,"reward",index);checkStyles(s);
  Survival.Sheet sh=(Survival.Sheet)s.overlay;sh.onMeasure(View.MeasureSpec.makeMeasureSpec(vh[0],View.MeasureSpec.EXACTLY),View.MeasureSpec.makeMeasureSpec(vh[1],View.MeasureSpec.AT_MOST));
  ok(sh.measured<=vh[0]&&sh.measuredH<=vh[1]&&(vh[0]<600?sh.measuredH<vh[1]:sh.measured<vh[0]),"visible scenery");
  ok(s.overlay.getLayoutParams().gravity==(vh[0]<600?(Gravity.BOTTOM|Gravity.CENTER_HORIZONTAL):(Gravity.END|Gravity.CENTER_VERTICAL)),"adaptive anchor");
  sh.changed.call(sh,0,0,sh.measured,sh.measuredH,0,0,0,0);ok(vh[0]<600?s.track.lp.height==vh[1]-sh.measuredH:s.track.lp.width==vh[0]-sh.measured,"stopped rider in visible strip");
  System.out.println("BOX "+vh[0]+"x"+vh[1]+" cap "+sh.measured+"x"+sh.measuredH+" palette "+Integer.toHexString(s.surface));int ticks=s.run.ticks;float metres=s.run.distance;int hp=s.run.hp;long fired=s.run.combat.emitted;
  for(int i=0;i<90;i++){frame(2+i);s.run.step();}ok(ticks==s.run.ticks&&metres==s.run.distance&&hp==s.run.hp&&fired==s.run.combat.emitted,"reward stops simulation");
  Button old=btn(s,s.run.progress.choices()[0]);int g0=s.run.progress.generation();click(s,"再抽選");ok(s.run.rerolls==1&&s.run.progress.generation()>g0,"one reroll");old.performClick();ok(s.page==Survival.REWARD,"stale generation");
  int g1=s.run.progress.generation();btn(s,"再抽選").performClick();ok(g1==s.run.progress.generation()&&s.run.rerolls==1,"double reroll blocked");click(s,"再抽選");ok(!contains(s,"残り 1回")&&contains(s,"使い切りました"),"empty rolls");
  String first=s.run.progress.choices()[index%3];back(s);ok(s.page==Survival.PAUSED&&contains(s,"現在の装備")&&contains(s,"ドローン")&&contains(s,"Lv.1"),"inspect gear");click(s,"戦闘演出");ok(new RecordBook(a).reduced,"setting persisted");click(s,"再開");ok(s.page==Survival.REWARD&&btn(s,first)!=null,"offers restored");
  click(s,first);int g2=s.run.progress.generation();if(s.page==Survival.REWARD)btn(s,s.run.progress.choices()[0]).performClick();ok(g2==s.run.progress.generation(),"adjacent levels guarded");
  while(s.page==Survival.REWARD)click(s,s.run.progress.choices()[index%3]);ok(s.track.lp.width==-1&&s.track.lp.height==-1&&s.page==Survival.LIVE&&!s.track.performLongClick(),"double tap not jump");
  back(s);click(s,"図鑑");click(s,"通常武器");click(s,"表示：すべて");ok(contains(s,"宝箱")&&contains(s,"Lv.8")&&contains(s,"Lv.1"),"full recipe");back(s);back(s);back(s);click(s,"記録して終了");
  ok(s.page==Survival.END&&s.book.runs==1&&contains(s,"自己ベスト")&&contains(s,"最終ビルド")&&contains(s,"撃破"),"result");snapshot(s,"result",index);
  click(s,"図鑑");back(s);ok(s.book.runs==1,"single record");click(s,"同じ初期武器");ok(s.run.progress.weapons[29]==1&&s.run.distance==0,"retry same");
  s.onActivityDestroyed(act);ok(a.callbacks.isEmpty(),"all listeners closed");
 }
 static void unlocks(int kind){
  android.animation.ValueAnimator.enabled=true;Build.VERSION.SDK_INT=37;
  App a=new App();Activity act=new Activity(a);Survival.open(act);Survival s=(Survival)a.callbacks.iterator().next();
  click(s,"走り出す");Run r=s.run;Progress p=r.progress;
  if(kind==0){
   for(int k=0;k<6;k++)p.weapons[k]=8;
   for(int k:new int[]{0,1,2,3,4,24})p.passives[k]=5;p.addXp(11);
   frame(0);frame(1);
   ok(s.page==Survival.REWARD&&contains(s,"武器 6/6")&&contains(s,"パッシブ 6/6"),"full 6+6");
   checkStyles(s);Set<String> unique=new HashSet<>();for(int k=0;k<5;k++){int code=p.offerCode(k);ok(code>=98&&code<=102,"maxed no illegal item");unique.add(p.choices()[k]);}
   ok(unique.size()==5,"five distinct fallback choices");click(s,"再抽選");checkStyles(s);click(s,p.choices()[4]);ok(p.weaponCount()==6&&p.passiveCount()==6,"no phantom slot after cap");
  }else{
   if(kind==1){p.weapons[0]=8;p.passives[Progress.PAIR[0]]=1;}
   else {p.weapons[0]=0;p.weapons[5]=p.weapons[9]=9;p.seenWeapons[5]=p.seenWeapons[9]=true;}
   r.pendingChests=1;frame(0);frame(1);ok(s.page==Survival.REWARD&&r.state==Run.CHEST&&contains(s,"宝箱では再抽選できません"),"no chest roll");
   int slot=-1;for(int i=0;i<p.choices().length;i++)if(p.offerCode(i)==(kind==1?60:90)){slot=i;break;}
   ok(slot>=0,"exact recipe listed");String name=p.choices()[slot];Button stale=btn(s,name);
   ok(kind==1?stale.value.contains("同じ武器枠")&&stale.value.contains(Progress.PASSIVE[Progress.PAIR[0]]):stale.value.contains("装備1枠解放")&&stale.value.contains("再取得不可"),"source disclosure");
   click(s,name);ok(s.page==Survival.CHEST_EFFECT&&contains(s,name.split("\n")[0]),"acquired distinct stage");int gen=p.generation();stale.performClick();ok(gen==p.generation(),"duplicate chest blocked");
   click(s,"演出をスキップ");ok(s.page==Survival.LIVE&&Handler.pending.isEmpty(),"no mandatory wait");
   ok(kind==1?p.weapons[0]==9&&p.passives[Progress.PAIR[0]]==1:p.weapons[5]==0&&p.weapons[9]==0&&p.ultimates[0],"recipe applied exactly");
  }
  s.onActivityDestroyed(act);
 }
 public static void main(String[]args){for(int i=0;i<6;i++)one(i);for(int k=0;k<3;k++)unlocks(k);System.out.println("PASS production menu controller / layout constraints / semantic glyphs / six native-view fixtures: "+count+" checks. Android/Skia rasterization and hardware not exercised.");}
}
