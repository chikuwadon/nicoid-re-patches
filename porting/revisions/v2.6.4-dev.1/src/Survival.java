package e.e.a.internal.survival;

import android.app.Activity;
import android.app.AlertDialog;
import android.app.Application;
import android.content.Context;
import android.content.res.ColorStateList;
import android.content.res.Configuration;
import android.graphics.Canvas;
import android.graphics.Color;
import android.graphics.Paint;
import android.graphics.Typeface;
import android.graphics.drawable.ColorDrawable;
import android.graphics.drawable.GradientDrawable;
import android.graphics.drawable.RippleDrawable;
import android.os.Build;
import android.os.Bundle;
import android.os.Handler;
import android.os.Looper;
import android.os.SystemClock;
import android.view.Choreographer;
import android.view.Gravity;
import android.view.KeyEvent;
import android.view.View;
import android.view.ViewGroup;
import android.view.Window;
import android.view.WindowInsets;
import android.view.DisplayCutout;
import android.view.accessibility.AccessibilityEvent;
import android.view.WindowManager;
import android.widget.Button;
import android.widget.FrameLayout;
import android.widget.LinearLayout;
import android.widget.ScrollView;
import android.widget.TextView;
import e.e.a.UiDialogs;
import java.lang.ref.WeakReference;

import java.lang.reflect.Proxy;

/** One lazily-created session. No platform components, permissions or resources are registered at startup. */
public final class Survival implements Application.ActivityLifecycleCallbacks,Choreographer.FrameCallback {
    private static WeakReference<Survival> active;
    static final int START=0,STARTER=1,LIVE=2,PAUSED=3,REWARD=4,END=5,CODEX=6,ENTRIES=7,QUIT=8,CHEST_EFFECT=9;
    final Application app; final RecordBook book; final GameClock clock=new GameClock();
    final Handler handler=new Handler(Looper.getMainLooper());
    Activity activity; AlertDialog dialog; Stage root; InkTrack track; LinearLayout strip,cards;
    TextView hud; Loadout loadout; ScrollView overlay;
    Run run; int surface,ink,accent,faint,danger,starter,page=START,backFromCodex=START,category,task,epoch;
    private String ownerClass;
    private boolean dead,replacing,framePosted,recorded,covered,resumed=true;
    private int lastHud=-1; long clickAfter;
    private Object backDispatcher,backCallback;
    private final Runnable abandon=new Runnable(){public void run(){if(replacing)close();}};
    private final Runnable splash=new Runnable(){public void run(){if(page==CHEST_EFFECT&&!covered)fromState();}};
    public static void open(Activity a){
        if(a==null||a.isFinishing() || a.isDestroyed())return;
        Survival old=active==null?null:active.get();
        if(old!=null&&!old.dead){if(old.activity==a&&old.dialog!=null&&old.dialog.isShowing())return;old.close();}
        Survival s=new Survival(a);active=new WeakReference<Survival>(s);
        s.app.registerActivityLifecycleCallbacks(s);
        try{s.attach(a);}catch(RuntimeException ex){s.close();throw ex;}
    }
    Survival(Activity a){app=a.getApplication();book=new RecordBook(app);starter=book.starterIndex();task=a.getTaskId();ownerClass=a.getClass().getName();}
    int dp(float n){return Math.round(n*activity.getResources().getDisplayMetrics().density);}
    static boolean dark(int c){return luma(c)<.39;}
    static double linear(int n){double s=n/255.0;return s<=.04045?s/12.92:Math.pow((s+.055)/1.055,2.4);}
    static double luma(int c){return .2126*linear(Color.red(c))+.7152*linear(Color.green(c))+.0722*linear(Color.blue(c));}
    static double contrast(int a,int b){double x=luma(a)+.05,y=luma(b)+.05;return Math.max(x,y)/Math.min(x,y);}
    static int mix(int a,int b,int pct){int q=100-pct;return Color.rgb((Color.red(a)*q+Color.red(b)*pct)/100,(Color.green(a)*q+Color.green(b)*pct)/100,(Color.blue(a)*q+Color.blue(b)*pct)/100);}
    static int safeAccent(int requested,int bg,int fore){
        float[] h=new float[3];Color.colorToHSV(requested,h);
        int c=h[0]>=255&&h[0]<=352&&h[1]>.10f?(dark(bg)?0xff71d9b2:0xff006b51):requested;
        c|=0xff000000;for(int i=0;i<13&&contrast(c,bg)<4.5;i++)c=mix(c,fore,18);
        return contrast(c,bg)>=4.5?c:fore;
    }
    private void attach(Activity a){
        activity=a;resumed=true;replacing=false;handler.removeCallbacks(abandon);
        surface=UiDialogs.surface(a);ink=contrast(0xfff5f7f6,surface)>contrast(0xff1b2221,surface)?0xfff5f7f6:0xff1b2221;
        accent=safeAccent(UiDialogs.accent(a),surface,ink);faint=mix(surface,ink,32);danger=safeAccent(dark(surface)?0xffffc06a:0xff954500,surface,ink);
        AlertDialog.Builder b=UiDialogs.builder(a);
        root=new Stage(b.getContext());root.setFitsSystemWindows(true);root.setBackgroundColor(surface);
        track=new InkTrack(root.getContext(),this);root.addView(track,new FrameLayout.LayoutParams(-1,-1));
        strip=new LinearLayout(root.getContext());strip.setOrientation(LinearLayout.HORIZONTAL);strip.setGravity(Gravity.CENTER_VERTICAL);
        strip.setPadding(dp(12),0,dp(5),0);strip.setBackgroundColor(surface);
        LinearLayout meta=new LinearLayout(root.getContext());meta.setOrientation(LinearLayout.VERTICAL);
        hud=label("",14,true);meta.addView(hud);loadout=new Loadout(root.getContext());meta.addView(loadout,new LinearLayout.LayoutParams(-1,dp(12)));
        strip.addView(meta,new LinearLayout.LayoutParams(0,-2,1));strip.addView(button("一時停止",()->pauseScreen(),false),new LinearLayout.LayoutParams(-2,-2));
        root.addView(strip,new FrameLayout.LayoutParams(-1,-2,Gravity.TOP));
        strip.addOnLayoutChangeListener((v,l,t,rr,bb,ol,ot,orr,ob)->{
            if(track!=null&&page==LIVE){FrameLayout.LayoutParams lp=(FrameLayout.LayoutParams)track.getLayoutParams();
                if(lp.topMargin!=bb-t){lp.topMargin=bb-t;track.setLayoutParams(lp);}}
        });
        dialog=b.create(); final AlertDialog installed=dialog;
        dialog.setCancelable(false);dialog.setCanceledOnTouchOutside(false);
        dialog.setOnKeyListener((d,key,event)->{if(key!=KeyEvent.KEYCODE_BACK&&key!=KeyEvent.KEYCODE_ESCAPE)return false;if(event.getAction()==KeyEvent.ACTION_UP&&!event.isCanceled())back();return true;});
        dialog.setOnDismissListener(d->{if(installed==dialog&&!dead&&!replacing){if(activity!=null&&activity.isChangingConfigurations())prepareReplacement();else close();}});
        dialog.show();dialog.setContentView(root);Window w=dialog.getWindow();
        if(w!=null){w.setLayout(-1,-1);w.setBackgroundDrawable(new ColorDrawable(surface));w.clearFlags(WindowManager.LayoutParams.FLAG_DIM_BEHIND);registerBack(w);}
        if(run!=null){fromState();}else show(START);
    }
    // Keep old runtimes verifier-safe; use only the public API 33 callback/dispatcher interfaces.
    void registerBack(Window w){
        if(Build.VERSION.SDK_INT<33)return;
        try{
            Class<?> cb=Class.forName("android.window.OnBackInvokedCallback");
            Class<?> dispatcher=Class.forName("android.window.OnBackInvokedDispatcher");
            Object target=Window.class.getMethod("getOnBackInvokedDispatcher").invoke(w);
            Object callback=Proxy.newProxyInstance(Survival.class.getClassLoader(),new Class<?>[]{cb},(proxy,m,args)->{
                String n=m.getName();if("onBackInvoked".equals(n)){if(!dead&&!replacing)back();return null;}
                if("hashCode".equals(n))return System.identityHashCode(proxy);
                if("equals".equals(n))return args!=null&&args.length==1&&proxy==args[0];
                return "SurvivalBack";});
            dispatcher.getMethod("registerOnBackInvokedCallback",int.class,cb).invoke(target,1000000,callback);
            backDispatcher=target;backCallback=callback;
        }catch(ReflectiveOperationException|RuntimeException ignored){backDispatcher=null;backCallback=null;}
    }
    void unregisterBack(){if(backDispatcher!=null&&backCallback!=null)try{
        Class<?> cls=Class.forName("android.window.OnBackInvokedDispatcher"), cb=Class.forName("android.window.OnBackInvokedCallback");
        cls.getMethod("unregisterOnBackInvokedCallback",cb).invoke(backDispatcher,backCallback);
    }catch(ReflectiveOperationException|RuntimeException ignored){}backCallback=null;backDispatcher=null;}
    final class Stage extends FrameLayout {
        Stage(Context c){super(c);}
        @Override public WindowInsets onApplyWindowInsets(WindowInsets wi){
            int l=wi.getSystemWindowInsetLeft(),t=wi.getSystemWindowInsetTop();
            int r=wi.getSystemWindowInsetRight(),b=wi.getSystemWindowInsetBottom();
            if(Build.VERSION.SDK_INT>=28){DisplayCutout cut=wi.getDisplayCutout();if(cut!=null){
                l=Math.max(l,cut.getSafeInsetLeft());t=Math.max(t,cut.getSafeInsetTop());
                r=Math.max(r,cut.getSafeInsetRight());b=Math.max(b,cut.getSafeInsetBottom());}}
            setPadding(l,t,r,b);return wi;
        }
        @Override public void onWindowFocusChanged(boolean f){super.onWindowFocusChanged(f);if(this!=root||dead||replacing)return;if(!f)freeze();else schedule();}
        @Override protected void onConfigurationChanged(Configuration c){super.onConfigurationChanged(c);if(this==root&&run!=null&&!dead)freeze();}
    }
    final class Loadout extends View {
        final Paint p=new Paint(Paint.ANTI_ALIAS_FLAG);Loadout(Context c){super(c);p.setStyle(Paint.Style.STROKE);setImportantForAccessibility(View.IMPORTANT_FOR_ACCESSIBILITY_NO);}
        @Override protected void onDraw(Canvas c){if(run==null)return;float d=getResources().getDisplayMetrics().density;
            float w=getWidth(),h=getHeight();p.setColor(faint);p.setStrokeWidth(2*d);c.drawLine(0,h*.58f,w*.42f,h*.58f,p);
            p.setColor(accent);c.drawLine(0,h*.58f,w*.42f*Math.min(1,run.xp/(float)Math.max(1,run.progress.neededXP())),h*.58f,p);
            float x=w*.46f,q=Math.min(3.8f*d,Math.max(1,w*.45f/27f));p.setStrokeWidth(d*1.3f);
            for(int i=0;i<run.progress.weapons.length;i++)if(run.progress.weapons[i]>0){
                if(run.progress.weapons[i]==9)c.drawCircle(x,h*.55f,q,p);
                switch(i%5){case 0:c.drawLine(x-q,h*.55f+q*.7f,x+q,h*.55f-q*.7f,p);break;
                case 1:c.drawRect(x-q*.55f,h*.55f-q*.55f,x+q*.55f,h*.55f+q*.55f,p);break;
                case 2:c.drawLine(x-q,h*.55f+q,x,h*.55f-q,p);c.drawLine(x,h*.55f-q,x+q,h*.55f+q,p);break;
                case 3:c.drawCircle(x,h*.55f,q*.65f,p);break;
                default:c.drawLine(x-q,h*.55f,x+q,h*.55f,p);c.drawLine(x,h*.55f-q,x,h*.55f+q,p);}
                x+=q*3.1f;}
            for(boolean u:run.progress.ultimates)if(u){c.drawCircle(x,h*.55f,q,p);c.drawCircle(x,h*.55f,q*.4f,p);x+=q*3.1f;}
        }
    }
    private TextView label(String s,float sp,boolean strong){TextView t=new TextView(root.getContext());t.setText(s);t.setTextSize(sp);t.setTextColor(ink);if(strong)t.setTypeface(Typeface.create("sans-serif-medium",Typeface.NORMAL));return t;}
    private Button button(String s,Runnable task,boolean solid){
        Context c=root.getContext();Button v=new Button(c);v.setAllCaps(false);v.setText(s);v.setTextSize(15);v.setGravity(Gravity.START|Gravity.CENTER_VERTICAL);v.setSingleLine(false);v.setMinWidth(0);v.setMinimumWidth(0);v.setMinHeight(dp(48));v.setMinimumHeight(dp(48));v.setStateListAnimator(null);v.setElevation(0);
        GradientDrawable bg=new GradientDrawable();bg.setColor(solid?accent:mix(surface,ink,8));bg.setCornerRadius(dp(12));
        int on=solid?(contrast(accent,0xffffffff)>contrast(accent,0xff111111)?0xffffffff:0xff111111):ink;
        v.setTextColor(on);v.setBackgroundTintList(null);v.setBackground(new RippleDrawable(ColorStateList.valueOf((on&0xffffff)|0x26000000),bg,null));
        v.setPadding(dp(14),dp(6),dp(14),dp(6));v.setOnClickListener(w->{if(!dead&&!replacing)task.run();});return v;
    }
    private void line(String s,boolean head){TextView v=label(s,head?22:15,head);v.setPadding(0,dp(head?4:5),0,dp(6));cards.addView(v,new LinearLayout.LayoutParams(-1,-2));}
    private void marker(String s){TextView v=label(s,12,true);v.setTextColor(accent);v.setLetterSpacing(.07f);cards.addView(v);}
    private void action(String s,Runnable task,boolean solid){int token=epoch;
        LinearLayout.LayoutParams lp=new LinearLayout.LayoutParams(-1,-2);lp.topMargin=dp(6);
        cards.addView(button(s,()->{if(token==epoch&&dialog!=null&&dialog.isShowing()&&root.hasWindowFocus())task.run();},solid),lp);
    }
    final class Sheet extends ScrollView {
        Sheet(Context c){super(c);}
        @Override protected void onMeasure(int width,int height){
            int size=Math.min(MeasureSpec.getSize(width),dp(520));
            super.onMeasure(MeasureSpec.makeMeasureSpec(size,MeasureSpec.EXACTLY),height);
        }
    }
    private void panel(){
        overlay=new Sheet(root.getContext());overlay.setFillViewport(false);overlay.setFocusable(true);overlay.setBackgroundColor(surface);overlay.setVerticalScrollBarEnabled(true);
        cards=new LinearLayout(root.getContext());cards.setOrientation(LinearLayout.VERTICAL);cards.setPadding(dp(18),dp(14),dp(18),dp(22));
        overlay.addView(cards,new ScrollView.LayoutParams(-1,-2));
        root.addView(overlay,new FrameLayout.LayoutParams(-1,-2,Gravity.CENTER));
    }
    private static String nice(String s){int p=s.indexOf('\n');return p<0?s:s.substring(0,p);}
    private void show(int to){
        if(dead||root==null)return;epoch++;unschedule();clock.clear();track.clearInput();page=to;
        if(overlay!=null){cards.animate().cancel();root.removeView(overlay);overlay=null;cards=null;}
        boolean live=to==LIVE;
        root.setBackgroundColor(surface);track.setVisibility(live?View.VISIBLE:View.INVISIBLE);strip.setVisibility(live?View.VISIBLE:View.GONE);
        Window w=dialog==null?null:dialog.getWindow();if(w!=null){if(live&&resumed)w.addFlags(WindowManager.LayoutParams.FLAG_KEEP_SCREEN_ON);else w.clearFlags(WindowManager.LayoutParams.FLAG_KEEP_SCREEN_ON);}
        if(live){
            track.requestFocus();lastHud=-1;updateHud();schedule();track.invalidate();return;
        }
        panel();
        switch(to){
        case START: marker("BICYCLE RUN   /   02");line("サバイバル",true);
            line("自動攻撃しながら走り、経験値で装備を選びます。ライフが0になると終了です。",false);
            line("タップでジャンプ、空中でもう一度タップで2段ジャンプ。長押しを離すと高くジャンプし、走行中の上下スワイプでウィリーを切り替えます。",false);
            action("走り出す",()->start(),true);action("初期武器    "+Progress.WEAPON[starter],()->show(STARTER),false);
            action("図鑑・記録",()->codex(START),false);action("閉じる",()->close(),false);break;
        case STARTER: marker("LOADOUT");line("初期武器を選ぶ",true);line("初回のデフォルトは前方ショットです。",false);
            action("戻る",()->show(START),false);
            for(int i=0;i<Progress.WEAPON.length;i++){final int n=i;action((i==starter?"選択中  ":"")+Progress.WEAPON[i]+"\n"+Progress.weaponEffect(i),()->{starter=n;book.starter(n);show(START);},false);}break;
        case PAUSED: marker("PAUSE");line("一時停止",true);line(summary(),false);
            action("再開",()->{covered=false;if(run.state==Run.PAUSE)run.resume();fromState();},true);
            action("図鑑・記録",()->codex(PAUSED),false);action("このランを終了",()->show(QUIT),false);
            line("現在の装備",true);line(buildText(true),false);break;
        case REWARD: boolean chest=run.state==Run.CHEST;int gen=run.progress.generation();
            marker(chest?"TREASURE":"LEVEL UP");line(chest?"宝箱を開いた":"レベルアップ",true);line(chest?"進化・合成は任意です。報酬を1つ選んでください。":"強化を1つ選んでください。選択中は走行時間が進みません。",false);
            String[] choices=run.progress.choices();for(int i=0;i<choices.length;i++){final int n=i;final String name=choices[i];
                action(name,()->{if(!accept()||!run.progress.choose(n,gen))return;book.collect(run);book.flush();
                    if(chest&&android.animation.ValueAnimator.areAnimatorsEnabled()){show(CHEST_EFFECT);line(nice(name),false);
                        cards.setAlpha(.55f);cards.animate().alpha(1f).setDuration(180).start();handler.postDelayed(splash,650);}else fromState();},i==0);}
            if(!chest&&run.rerolls>0)action("再抽選    残り "+run.rerolls+"回",()->{if(accept()&&run.progress.reroll(gen))show(REWARD);},false);
            else line("再抽選    残り "+run.rerolls+"回"+(chest?"（宝箱では使用不可）":""),false);
            action("一時停止",()->pauseScreen(),false);break;
        case CHEST_EFFECT: marker("TREASURE   /   ACQUIRED");line("報酬を獲得",true);
            action("演出をスキップ",()->{handler.removeCallbacks(splash);fromState();},true);break;
        case QUIT: marker("FINISH RUN");line("今回の走行を終了しますか？",true);line("現在の距離と発見を記録します。このランは再開できません。",false);
            action("走行に戻る",()->show(PAUSED),true);action("記録して終了",()->{run.state=Run.OVER;covered=false;fromState();},false);break;
        case END: marker("RESULT");line("走行結果",true);line(summary(),false);
            line("自己ベスト  "+book.best+" m\n撃破  "+run.kills+"    ボス撃破  "+run.bossKills+"\n到達エリア  "+World.AREA[run.area],false);
            action("同じ初期武器で再挑戦",()->start(),true);action("初期武器を変更",()->{run=null;show(STARTER);},false);action("図鑑・記録",()->codex(END),false);action("閉じる",()->close(),false);
            line("最終ビルド",true);line(buildText(false),false);break;
        case CODEX: marker("FIELD NOTES");line("図鑑・記録",true);
            line("自己ベスト  "+book.best+" m    最高Lv "+book.maxLevel+"\n走行 "+book.runs+"回  /  総距離 "+book.totalMetres+" m\n撃破 "+book.totalKills+"  /  ボス撃破 "+book.totalBoss,false);
            action("戻る",()->show(backFromCodex),false);
            for(int i=0;i<6;i++){final int n=i;String[] ids=ids(i);int found=0;for(String id:ids)if(book.seen(prefix(i)+id))found++;action(group(i)+"    "+found+" / "+ids.length,()->{category=n;show(ENTRIES);},false);}break;
        case ENTRIES:marker("FIELD NOTES");line(group(category),true);action("図鑑に戻る",()->show(CODEX),false);
            String[] names=names(category),ids=ids(category);for(int i=0;i<names.length;i++){
                String t=book.seen(prefix(category)+ids[i])?names[i]+"\n"+details(category,i):"未発見";line((i+1)+"   "+t,false);}break;
        }
        cards.sendAccessibilityEvent(AccessibilityEvent.TYPE_WINDOW_STATE_CHANGED);
    }
    private static String details(int n,int i){
        if(n==0)return Progress.weaponEffect(i)+"   /   進化条件："+Progress.PASSIVE[Progress.PAIR[i]];
        if(n==1)return Progress.evolutionEffect(i)+"   /   元武器："+Progress.WEAPON[i];
        if(n==2)return Progress.ultimateEffect(i)+"   /   "+Progress.EVOLUTION[Progress.ULT_A[i]]+" ＋ "+Progress.EVOLUTION[Progress.ULT_B[i]];
        if(n==3)return Progress.passiveEffect(i,0,5);
        if(n==4){WorldDefs.Enemy e=WorldDefs.ENEMIES[i];return (e.flying?"飛行":"地上")+"   /   基礎HP "+e.hp+"   経験値 "+e.xp;}
        WorldDefs.Area a=WorldDefs.AREAS[i];return "ボス："+World.ENEMY[a.boss]+"   /   地形 "+Integer.bitCount(a.tiles)+"種";
    }
    private boolean accept(){long n=SystemClock.uptimeMillis();if(n<clickAfter)return false;clickAfter=n+260;return true;}
    private static String group(int n){return GROUPS[n];} private static final String[] GROUPS={"通常武器","進化武器","究極武器","パッシブ","敵・ボス","エリア"};
    private static String prefix(int n){return n==0?"w:":n==1?"v:":n==2?"u:":n==3?"p:":"";}
    private static String[] names(int n){return n==0?Progress.WEAPON:n==1?Progress.EVOLUTION:n==2?Progress.ULTIMATE:n==3?Progress.PASSIVE:n==4?World.ENEMY:World.AREA;}
    private static String[] ids(int n){return n==0?Progress.WEAPON_ID:n==1?Progress.EVOLUTION_ID:n==2?Progress.ULTIMATE_ID:n==3?Progress.PASSIVE_ID:n==4?RecordBook.EIDS:RecordBook.AIDS;}
    private void codex(int origin){backFromCodex=origin;if(run!=null){book.collect(run);book.flush();}show(CODEX);}
    private String summary(){return (int)run.distance+" m    Lv "+run.level+"    ライフ "+run.hp+" / "+run.maxHp;}
    private String buildText(boolean conditions){StringBuilder b=new StringBuilder();
        Progress p=run.progress;for(int i=0;i<p.weapons.length;i++)if(p.weapons[i]>0){
            int l=p.weapons[i];b.append(l==9?Progress.EVOLUTION[i]+"  [進化]":Progress.WEAPON[i]+"  Lv "+l).append('\n');
            if(conditions&&l<9)b.append("   → 武器Lv 8 + ").append(Progress.PASSIVE[Progress.PAIR[i]]).append(" Lv 1\n");}
        for(int i=0;i<p.ultimates.length;i++)if(p.ultimates[i])b.append(Progress.ULTIMATE[i]).append("  [究極]\n");
        if(conditions)for(int i=0;i<Progress.ULT_A.length;i++){int a=Progress.ULT_A[i],z=Progress.ULT_B[i];
            if(p.weapons[a]==9||p.weapons[z]==9)b.append("   → ").append(Progress.EVOLUTION[a]).append(" ＋ ").append(Progress.EVOLUTION[z]).append("：").append(Progress.ULTIMATE[i]).append('\n');}
        for(int i=0;i<p.passives.length;i++)if(p.passives[i]>0)b.append(Progress.PASSIVE[i]).append("  Lv ").append(p.passives[i]).append('\n');
        return b.toString().trim();}
    private void start(){run=new Run(System.nanoTime(),starter);recorded=false;covered=false;clickAfter=0;show(LIVE);}
    private void fromState(){if(dead||run==null)return;if(run.state==Run.OVER){
        if(!recorded){recorded=true;book.finish(run);}show(END);
    }else if(covered||run.state==Run.PAUSE)show(PAUSED);
    else if(run.state==Run.CHOICE||run.state==Run.CHEST)show(REWARD);else show(LIVE);}
    private void pauseScreen(){if(run==null)return;covered=true;run.pause();handler.removeCallbacks(splash);show(PAUSED);book.collect(run);book.flush();}
    private void freeze(){if(dead||replacing||root==null||run==null)return;
        if(page==LIVE||page==REWARD||page==CHEST_EFFECT)pauseScreen();else{track.clearInput();unschedule();clock.clear();}}
    boolean playable(){return !dead&&!replacing&&resumed&&!covered&&page==LIVE&&run!=null&&run.state==Run.PLAY&&root!=null&&root.hasWindowFocus()&&root.isShown();}
    private void updateHud(){if(lastHud>=0&&run.ticks-lastHud<15)return;lastHud=run.ticks;
        hud.setText((int)run.distance+" m   Lv "+run.level+"   HP "+run.hp+"/"+run.maxHp+"   "+World.AREA[run.area]);
        hud.setContentDescription(summary()+"、経験値 "+run.xp+" / "+run.progress.neededXP()+"、"+World.AREA[run.area]);loadout.invalidate();}
    private void schedule(){if(!framePosted&&playable()){framePosted=true;Choreographer.getInstance().postFrameCallback(this);}}
    private void unschedule(){if(framePosted){framePosted=false;Choreographer.getInstance().removeFrameCallback(this);}}
    @Override public void doFrame(long nanos){framePosted=false;if(!playable()){clock.clear();return;}
        int steps=clock.steps(nanos);for(int i=0;i<steps&&run.state==Run.PLAY;i++)run.step();
        if(run.state!=Run.PLAY){fromState();return;}if(steps!=0){updateHud();track.invalidate();}schedule();}
    private void back(){if(dead||replacing)return;switch(page){
        case LIVE:case REWARD:pauseScreen();break;case CHEST_EFFECT:handler.removeCallbacks(splash);fromState();break;
        case PAUSED: show(QUIT);break;case QUIT:show(PAUSED);break;case CODEX:show(backFromCodex);break;
        case ENTRIES:show(CODEX);break;case STARTER:show(START);break;default:close();
    }}
    private void detach(){
        unschedule();clock.clear();handler.removeCallbacks(splash);unregisterBack();
        if(track!=null)track.clearInput();
        AlertDialog old=dialog;dialog=null;if(old!=null){old.setOnDismissListener(null);if(old.isShowing())old.dismiss();}
        if(root!=null)root.removeAllViews();activity=null;root=null;track=null;strip=null;hud=null;loadout=null;overlay=null;cards=null;
    }
    private void prepareReplacement(){if(replacing||dead)return;replacing=true;covered=run!=null&&run.state!=Run.OVER;
        if(run!=null){run.pause();book.collect(run);book.flush();}detach();
        handler.postDelayed(abandon,15000);}
    private void close(){if(dead)return;dead=true;if(run!=null){book.collect(run);book.flush();}
        handler.removeCallbacks(abandon);detach();app.unregisterActivityLifecycleCallbacks(this);run=null;
        if(active!=null&&active.get()==this)active=null;}
    @Override public void onActivityPaused(Activity a){if(a==activity){resumed=false;freeze();}}
    @Override public void onActivityStopped(Activity a){if(a==activity){resumed=false;freeze();}}
    @Override public void onActivityDestroyed(Activity a){if(a==activity){if(a.isChangingConfigurations())prepareReplacement();else close();}}
    @Override public void onActivityResumed(Activity a){if(a==activity){resumed=true;schedule();}else if(replacing&&a.getTaskId()==task&&a.getClass().getName().equals(ownerClass)&&!a.isFinishing())attach(a);}
    @Override public void onActivityCreated(Activity a,Bundle b){}
    @Override public void onActivityStarted(Activity a){}
    @Override public void onActivitySaveInstanceState(Activity a,Bundle b){}
}
