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
    static final int START=0,STARTER=1,LIVE=2,PAUSED=3,REWARD=4,END=5,CODEX=6,ENTRIES=7,QUIT=8,CHEST_EFFECT=9,STARTER_DETAIL=10,GUIDE=11;
    private int family,codexPage; private boolean foundOnly;
    final Application app; final RecordBook book; final GameClock clock=new GameClock();
    final Handler handler=new Handler(Looper.getMainLooper());
    Activity activity; AlertDialog dialog; Stage root; InkTrack track; LinearLayout strip,cards;
    TextView hud; Loadout loadout; ScrollView overlay;
    Run run; int surface,ink,accent,faint,danger,starter,page=START,backFromCodex=START,category,task,epoch;
    private String ownerClass;
    private boolean dead,replacing,framePosted,recorded,covered,resumed=true;
    boolean motionAllowed=true;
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
        hud=label("",15,true);meta.addView(hud);loadout=new Loadout(root.getContext());meta.addView(loadout,new LinearLayout.LayoutParams(-1,dp(23)));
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
        if(page==STARTER||page==STARTER_DETAIL||page==GUIDE||page==CODEX||page==ENTRIES)show(page);else if(run!=null){fromState();}else show(START);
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
        final Paint p=new Paint(Paint.ANTI_ALIAS_FLAG);
        final char[] one=new char[1];
        Loadout(Context c){super(c);setImportantForAccessibility(View.IMPORTANT_FOR_ACCESSIBILITY_NO);}
        @Override protected void onDraw(Canvas c){
            if(run==null)return;float d=getResources().getDisplayMetrics().density;
            float w=getWidth(),h=getHeight(),cy=h*.48f;if(w<=0||h<=0)return;
            Progress g=run.progress;
            int slots=0;for(int rank:g.weapons)if(rank>0)slots++;for(boolean u:g.ultimates)if(u)slots++;
            // Six combat slots max. Full passives / descriptions on pause; never render 12 empty boxes.
            float legend=w>110*d?22*d:0;float end=Math.max(legend+4*d,Math.min(w*.44f,w-slots*21*d-4*d));
            if(legend>0){p.setStyle(Paint.Style.FILL);p.setColor(ink);p.setTextSize(9.5f*d);c.drawText("EXP",0,cy+3*d,p);}
            p.setStrokeWidth(3*d);p.setColor(faint);c.drawLine(legend,cy,end,cy,p);p.setColor(accent);
            c.drawLine(legend,cy,legend+(end-legend)*Math.min(1,run.xp/(float)Math.max(1,g.neededXP())),cy,p);
            float cell=Math.min(32*d,(w-end-3*d)/Math.max(1,slots)),q=Math.min(6.6f*d,cell*.28f);
            float x=end+3*d+q;
            if(q<=0)return;
            for(int i=0;i<g.weapons.length;i++)if(g.weapons[i]>0){int lv=g.weapons[i];
                p.setColor(accent);GameGlyph.draw(c,p,GameGlyph.weapon(i),x,cy,q);
                p.setStyle(Paint.Style.FILL);p.setColor(ink);p.setTextSize(Math.min(10*d,cell*.39f));
                one[0]=lv==9?'★':(char)('0'+lv);c.drawText(one,0,1,x+q+1,cy+3*d,p);x+=cell;}
            for(boolean u:g.ultimates)if(u){p.setColor(accent);GameGlyph.draw(c,p,GameGlyph.FUSION,x,cy,q);x+=cell;}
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
    private static final String[] FAMILIES={"射撃","周回","設置","属性","アクション","特殊"};
    private static final String[] FAMILY_NOTE={"前後や扇状を狙う","自転車の周囲を守る","コースに攻撃を残す","炎・氷・雷などで攻める","ジャンプや着地に連動","光線・反射・追撃など"};
    private static final int[] FAMILY_ICON={0,5,11,15,23,28};
    private static final String[] DIRECTION=("前方 後方 前方・扇状 前方 前方・追尾 周囲 周囲 周囲 周囲・射撃 周囲 後方・地面 後方・地面 前方・地面 地面 設置地点から周辺 敵の位置 前方 前方 前方 前方 足元から周囲 前方 足元から周囲 前方 前方 前方 前方から手元 敵の周辺 周囲 近くの敵").split(" ");
    private void banner(String text,int icon){
        TextView v=label(text,25,true);v.setPadding(0,dp(4),0,dp(5));v.setGravity(Gravity.CENTER_VERTICAL);
        v.setCompoundDrawablesRelative(new GameGlyph(icon,accent,dp(34)),null,null,null);v.setCompoundDrawablePadding(dp(8));cards.addView(v);
    }
    private GradientDrawable plate(int color,int radius,int stroke){
        GradientDrawable bg=new GradientDrawable();bg.setColor(color);bg.setCornerRadius(dp(radius));
        if(stroke!=0)bg.setStroke(dp(1),stroke);return bg;
    }
    private void tile(String title,String desc,int icon,Runnable task,boolean selected){
        int token=epoch;String text=desc.isEmpty()?title:title+"\n"+desc;
        android.text.SpannableString spans=new android.text.SpannableString(text);
        spans.setSpan(new android.text.style.StyleSpan(Typeface.BOLD),0,title.length(),android.text.Spanned.SPAN_EXCLUSIVE_EXCLUSIVE);
        if(!desc.isEmpty())spans.setSpan(new android.text.style.RelativeSizeSpan(.87f),title.length()+1,text.length(),android.text.Spanned.SPAN_EXCLUSIVE_EXCLUSIVE);
        TextView t=task==null?label("",15,false):button("",()->{if(token==epoch&&dialog!=null&&dialog.isShowing()&&root.hasWindowFocus())task.run();},false);
        t.setText(spans);t.setGravity(Gravity.START|Gravity.CENTER_VERTICAL);t.setTextColor(ink);t.setTextSize(15);t.setContentDescription(text);
        int bg=mix(surface,ink,selected?12:5),edge=selected?accent:mix(surface,ink,23);
        // On AMOLED the main plate remains pure black. Neutral, equal strokes on all unselected choices.
        GradientDrawable p=plate(bg,13,edge);if(task!=null)t.setBackground(new RippleDrawable(ColorStateList.valueOf((ink&0xffffff)|0x26000000),p,null));else t.setBackground(p);
        int tint=safeAccent(accent,bg,ink);
        t.setCompoundDrawablesRelative(new GameGlyph(icon,tint,dp(30)),null,null,null);t.setCompoundDrawablePadding(dp(11));t.setPadding(dp(12),dp(8),dp(11),dp(8));
        LinearLayout.LayoutParams lp=new LinearLayout.LayoutParams(-1,-2);lp.topMargin=dp(5);cards.addView(t,lp);
    }
    private static int entryIcon(int type,int i){return type<2?GameGlyph.weapon(i):type==2?GameGlyph.FUSION:type==3?GameGlyph.passive(i):GameGlyph.group(type);}
    private static int offerIcon(int c){return c<0?GameGlyph.STAR:c<30?GameGlyph.weapon(c):c<60?GameGlyph.passive(c-30):c<90?GameGlyph.weapon(c-60):c<98?GameGlyph.FUSION:c==101?GameGlyph.SHIELD:GameGlyph.PLUS;}
    private String slots(){return "武器 "+run.progress.weaponCount()+"/6　パッシブ "+run.progress.passiveCount()+"/6";}
    private String offerNote(int c){Progress p=run.progress;
        if(c>=0&&c<30){int partner=Progress.PAIR[c];
            return (p.weapons[c]==0?"武器枠＋1　·　":"")+"進化：武器Lv.8 ＋ "+Progress.PASSIVE[partner]+" Lv.1"+(p.passives[partner]>0?"（所持）":"");}
        if(c>=30&&c<60){int id=c-30;StringBuilder b=new StringBuilder(p.passives[id]==0?"パッシブ枠＋1":"枠を使わず強化");
            for(int i=0;i<30;i++)if(p.weapons[i]>0&&p.weapons[i]<=8&&Progress.PAIR[i]==id){b.append("　·　").append(Progress.WEAPON[i]).append("の進化素材");break;}return b.toString();}
        if(c>=60&&c<90)return "同じ武器枠で進化　·　"+Progress.PASSIVE[Progress.PAIR[c-60]]+"は維持";
        if(c>=90&&c<98)return ""; // source loss / slot release are included by Progress.describe
        return "装備枠は消費しません";
    }
    private void showBuild(boolean conditions){Progress p=run.progress;line(slots(),false);
        for(int i=0;i<30;i++){int lv=p.weapons[i];if(lv==0)continue;
            String d=lv==9?Progress.evolutionEffect(i):Progress.weaponEffect(i);
            if(conditions&&lv<9)d+="\n進化：武器Lv.8 ＋ "+Progress.PASSIVE[Progress.PAIR[i]]+" Lv.1";
            if(conditions&&lv==9)for(int u=0;u<8;u++){int a=Progress.ULT_A[u],b=Progress.ULT_B[u];if(a==i||b==i)d+="\n合成："+Progress.EVOLUTION[a==i?b:a]+" → "+Progress.ULTIMATE[u];}
            tile((lv==9?Progress.EVOLUTION[i]+"　進化":Progress.WEAPON[i]+"　Lv."+lv),d,GameGlyph.weapon(i),null,false);}
        for(int i=0;i<8;i++)if(p.ultimates[i])tile(Progress.ULTIMATE[i]+"　究極",Progress.ultimateEffect(i),GameGlyph.FUSION,null,false);
        for(int i=0;i<30;i++)if(p.passives[i]>0)tile(Progress.PASSIVE[i]+"　Lv."+p.passives[i],Progress.passiveEffect(i,0,p.passives[i]),GameGlyph.passive(i),null,false);
    }

    final class Sheet extends ScrollView {
        Sheet(Context c){super(c);}
        @Override protected void onMeasure(int width,int height){
            int available=MeasureSpec.getSize(width),v=MeasureSpec.getSize(height);
            boolean floating=page==REWARD||page==CHEST_EFFECT;
            int size=Math.min(available,dp(520));
            if(floating && available>=dp(600))size=Math.min(size,Math.max(dp(310),available*3/5));
            if(floating && v>=dp(120))height=MeasureSpec.makeMeasureSpec(available>=dp(600)?v:v*82/100,MeasureSpec.AT_MOST);
            super.onMeasure(MeasureSpec.makeMeasureSpec(size,MeasureSpec.EXACTLY),height);
        }
    }
    private void panel(){
        overlay=new Sheet(root.getContext());overlay.setFillViewport(false);overlay.setFocusable(true);overlay.setBackground(plate(surface,18,mix(surface,ink,30)));overlay.setVerticalScrollBarEnabled(true);
        cards=new LinearLayout(root.getContext());cards.setOrientation(LinearLayout.VERTICAL);cards.setPadding(dp(18),dp(14),dp(18),dp(22));
        overlay.addView(cards,new ScrollView.LayoutParams(-1,-2));
        boolean floating=page==REWARD||page==CHEST_EFFECT;
        boolean side=floating&&root.getWidth()-root.getPaddingLeft()-root.getPaddingRight()>=dp(600);
        int gravity=floating?(side?Gravity.END|Gravity.CENTER_VERTICAL:Gravity.BOTTOM|Gravity.CENTER_HORIZONTAL):Gravity.CENTER;
        if(floating)overlay.addOnLayoutChangeListener((v,l,t,r,b,ol,ot,orr,ob)->{
            if(v!=overlay||track==null)return;
            int w=root.getWidth()-root.getPaddingLeft()-root.getPaddingRight(),h=root.getHeight()-root.getPaddingTop()-root.getPaddingBottom();
            // Fit the stopped run itself in the visible strip, rather than leaving only clipped sky.
            trackFrame(side?Math.max(1,w-(r-l)):-1,side?-1:Math.max(1,h-(b-t)),0);
        });
        root.addView(overlay,new FrameLayout.LayoutParams(-1,-2,gravity));
    }
    private void trackFrame(int width,int height,int top){
        FrameLayout.LayoutParams lp=(FrameLayout.LayoutParams)track.getLayoutParams();
        if(lp.width!=width||lp.height!=height||lp.topMargin!=top){
            lp.width=width;lp.height=height;lp.topMargin=top;lp.gravity=Gravity.TOP|Gravity.START;track.setLayoutParams(lp);
        }
    }
    private static String nice(String s){int p=s.indexOf('\n');return p<0?s:s.substring(0,p);}
    private void show(int to){
        if(dead||root==null)return;epoch++;unschedule();clock.clear();track.clearInput();page=to;
        if(overlay!=null){cards.animate().cancel();root.removeView(overlay);overlay=null;cards=null;}
        boolean live=to==LIVE;
        root.setBackgroundColor(surface);
        boolean frozenScene=to==REWARD||to==CHEST_EFFECT;
        track.setVisibility(live||frozenScene?View.VISIBLE:View.INVISIBLE);
        track.setFocusable(live);track.setImportantForAccessibility(live?View.IMPORTANT_FOR_ACCESSIBILITY_AUTO:View.IMPORTANT_FOR_ACCESSIBILITY_NO_HIDE_DESCENDANTS);
        if(frozenScene)track.invalidate();
        strip.setVisibility(live?View.VISIBLE:View.GONE);
        Window w=dialog==null?null:dialog.getWindow();if(w!=null){if(live&&resumed)w.addFlags(WindowManager.LayoutParams.FLAG_KEEP_SCREEN_ON);else w.clearFlags(WindowManager.LayoutParams.FLAG_KEEP_SCREEN_ON);}
        if(live){
            trackFrame(-1,-1,strip.getHeight());track.requestFocus();lastHud=-1;updateHud();schedule();track.invalidate();return;
        }
        panel();
        switch(to){
        case START:
            marker("BICYCLE RUN   /   SURVIVAL");banner("自転車ラン", GameGlyph.BIKE);
            line("サバイバル  ·  走りながら装備を育てるモード",false);
            action("走り出す",()->start(),true);
            tile("初期武器　"+Progress.WEAPON[starter],"装備を変更　/　"+Progress.weaponEffect(starter),GameGlyph.weapon(starter),()->show(STARTER),false);
            tile("図鑑・記録","自己ベスト  "+book.best+" m",GameGlyph.CODEX,()->codex(START),false);
            action("操作ガイド",()->show(GUIDE),false);
            action("ほかのモード・クラシック",()->{View anchor=new View(activity);anchor.setTag(dialog);e.e.a.BikeRunSelector.showFor(anchor);},false);
            action("閉じる",()->close(),false);break;
        case GUIDE:marker("RIDER'S GUIDE");banner("操作ガイド",GameGlyph.BIKE);
            line("自動攻撃で敵を倒し、経験値を集めると装備を選べます。ライフが0になると走行終了です。",false);
            tile("タップでジャンプ","空中でもう一度タップすると2段ジャンプ。長押しして離すと高くジャンプします。",GameGlyph.JUMP,null,false);
            tile("上下スワイプでウィリー","地面を走行中に切り替えられます。操作に反応する武器もあります。",GameGlyph.WHEEL,null,false);
            tile("踏みつけと回避","地上の敵を踏むかジャンプでかわすと経験値を獲得。成功を重ねるとライフも回復します。",GameGlyph.STOMP,null,false);
            tile("ボスと宝箱","エリートやボスを倒すと回復と宝箱を獲得。ボスが撤退すると報酬はありません。",GameGlyph.STAR,null,false);
            action("タイトルに戻る",()->show(START),false);break;
        case STARTER:
            marker("GARAGE   /   30 WEAPONS");banner("初期武器を選ぶ",GameGlyph.GEAR);
            line("現在："+Progress.WEAPON[starter]+"　/　デフォルト：前方ショット",false);
            for(int g=0;g<FAMILIES.length;g++){final int n=g;
                tile(FAMILIES[g],FAMILY_NOTE[g]+"  ·  5種"+(starter/5==g?"  ·  装備中":""),GameGlyph.weapon(FAMILY_ICON[g]),()->{family=n;show(STARTER_DETAIL);},false);}
            action("タイトルに戻る",()->show(START),false);break;
        case STARTER_DETAIL:
            marker("GARAGE   /   "+(family+1)+" OF 6");banner(FAMILIES[family],GameGlyph.weapon(FAMILY_ICON[family]));
            action("分類に戻る",()->show(STARTER),false);
            for(int i=family*5;i<family*5+5;i++){final int n=i;
                tile(Progress.WEAPON[i]+(i==starter?"  ·  選択中":""),DIRECTION[i]+"　/　"+(family==4?"操作に連動":"自動発動")+"\n"+Progress.weaponEffect(i),
                     GameGlyph.weapon(i),()->{starter=n;book.starter(n);show(START);},i==starter);}break;
        case PAUSED:marker("PIT STOP");banner("一時停止",GameGlyph.BIKE);line(summary()+"\n"+World.AREA[run.area]+"　/　経験値 "+run.xp+" / "+run.progress.neededXP(),false);
            action("再開",()->{covered=false;if(run.state==Run.PAUSE)run.resume();fromState();},true);
            action("図鑑・記録",()->codex(PAUSED),false);
            action("戦闘演出を軽減： "+(book.reduced?"ON":"OFF"),()->{book.reduced(!book.reduced);show(PAUSED);},false);
            action("このランを終了",()->show(QUIT),false);
            marker("LOADOUT   /   現在の装備");showBuild(true);break;
        case REWARD:{
            boolean chest=run.state==Run.CHEST;int gen=run.progress.generation();
            marker(chest?"PIT CACHE   /   報酬を1つ選択":"LEVEL UP   /   強化を1つ選択");
            banner(chest?"宝箱を開いた":"レベルアップ　Lv."+run.level,chest?GameGlyph.STAR:GameGlyph.UP);
            line(slots()+"　·　走行停止中",false);
            String[] choices=run.progress.choices();for(int i=0;i<choices.length;i++){
                final int n=i,c=run.progress.offerCode(i);final String name=choices[i],first=nice(name);
                String detail=name.substring(Math.min(name.length(),first.length()+1)),extra=offerNote(c);
                tile(first,detail+(extra.isEmpty()?"":"\n"+extra),offerIcon(c),()->{
                    if(!accept()||!run.progress.choose(n,gen))return;book.collect(run);book.flush();
                    if(chest&&!book.reduced&&android.animation.ValueAnimator.areAnimatorsEnabled()){show(CHEST_EFFECT);tile(first,detail,offerIcon(c),null,false);
                        cards.setAlpha(.7f);cards.animate().alpha(1f).setDuration(160).start();handler.postDelayed(splash,650);}else fromState();},false);}
            if(!chest&&run.rerolls>0)action("再抽選    残り "+run.rerolls+"回",()->{if(accept()&&run.progress.reroll(gen))show(REWARD);},false);
            else line(chest?"宝箱では再抽選できません":"再抽選を使い切りました",false);
            action("一時停止",()->pauseScreen(),false);break;}
        case CHEST_EFFECT:marker("PIT CACHE   /   ACQUIRED");banner("報酬を獲得",GameGlyph.STAR);
            action("演出をスキップ",()->{handler.removeCallbacks(splash);fromState();},true);break;
        case QUIT:marker("FINISH RUN");banner("今回の走行を終了しますか？",GameGlyph.FLAG);line("現在の距離と発見を記録します。このランは再開できません。",false);
            action("走行に戻る",()->show(PAUSED),true);action("記録して終了",()->{run.state=Run.OVER;covered=false;fromState();},false);break;
        case END:marker("FINISH LINE   /   走行結果");banner((int)run.distance+" m",GameGlyph.FLAG);
            line("自己ベスト  "+book.best+" m   ·   到達エリア  "+World.AREA[run.area]+"\nLv."+run.level+"   /   撃破 "+run.kills+"   /   ボス撃破 "+run.bossKills,false);
            action("同じ初期武器で再挑戦",()->start(),true);action("初期武器を変更",()->{run=null;show(STARTER);},false);
            action("図鑑・記録",()->codex(END),false);action("閉じる",()->close(),false);
            marker("LOADOUT   /   最終ビルド");showBuild(false);break;
        case CODEX:marker("FIELD NOTES   /   COLLECTION");banner("図鑑・記録",GameGlyph.CODEX);
            line("自己ベスト  "+book.best+" m    最高Lv "+book.maxLevel+"\n走行 "+book.runs+"回  /  総距離 "+book.totalMetres+" m\n撃破 "+book.totalKills+"  /  ボス撃破 "+book.totalBoss,false);
            action("戻る",()->show(backFromCodex),false);
            for(int i=0;i<6;i++){final int n=i;String[] groupIds=ids(i);int found=0;for(String id:groupIds)if(book.seen(prefix(i)+id))found++;
                tile(group(i),"発見 "+found+" / "+groupIds.length,GameGlyph.group(i),()->{category=n;codexPage=0;foundOnly=false;show(ENTRIES);},false);}break;
        case ENTRIES:marker("FIELD NOTES   /   "+group(category));banner(group(category),GameGlyph.group(category));action("図鑑に戻る",()->show(CODEX),false);
            action(foundOnly?"表示：発見済みのみ　·　すべて表示":"表示：すべて　·　発見済みに絞る",()->{foundOnly=!foundOnly;codexPage=0;show(ENTRIES);},false);
            String[] names=names(category),ids=ids(category);int visible=0;
            for(int i=0;i<names.length;i++){boolean seen=book.seen(prefix(category)+ids[i]);if(foundOnly&&!seen)continue;
                int idx=visible++;if(idx/8!=codexPage)continue;
                if(seen)tile((i+1)+"   "+names[i],details(category,i),entryIcon(category,i),null,false);
                else line((i+1)+"　未発見",false);}
            if(visible==0)line("この分類には、まだ発見した項目がありません。",false);
            else {int pages=(visible+7)/8;marker((codexPage+1)+" / "+pages+" ページ");
                if(codexPage>0)action("前の8件",()->{codexPage--;show(ENTRIES);},false);
                if(codexPage+1<pages)action("次の8件",()->{codexPage++;show(ENTRIES);},false);}
            break;
        }
        cards.sendAccessibilityEvent(AccessibilityEvent.TYPE_WINDOW_STATE_CHANGED);
    }
    private static String details(int n,int i){
        if(n==0)return Progress.weaponEffect(i)+"　/　進化："+Progress.WEAPON[i]+" Lv.8 ＋ "+Progress.PASSIVE[Progress.PAIR[i]]+" Lv.1 → "+Progress.EVOLUTION[i]+"（宝箱）";
        if(n==1)return Progress.evolutionEffect(i)+"　/　"+Progress.WEAPON[i]+" Lv.8 ＋ "+Progress.PASSIVE[Progress.PAIR[i]]+" Lv.1（宝箱）";
        if(n==2)return Progress.ultimateEffect(i)+"   /   "+Progress.EVOLUTION[Progress.ULT_A[i]]+" ＋ "+Progress.EVOLUTION[Progress.ULT_B[i]];
        if(n==3)return Progress.passiveEffect(i,0,5);
        if(n==4){WorldDefs.Enemy e=WorldDefs.ENEMIES[i];return (i>=50?"ボス　·　":i>=44?"エリート　·　":"")+(e.flying?"飛行":"地上")+"   /   基礎HP "+e.hp+"   経験値 "+e.xp+(i>=44?"   /   撃破で宝箱":"");}
        WorldDefs.Area a=WorldDefs.AREAS[i];
        StringBuilder route=new StringBuilder("地形：");int seen=0;
        for(int b=0;b<4;b++){int k=Course.motif(i,b);if((seen&(1<<k))!=0)continue;if(seen!=0)route.append("・");route.append(TILES[k]);seen|=1<<k;}
        return route+"　/　ボス："+World.ENEMY[a.boss];
    }
    private static final String[] TILES={"分岐足場","ジャンプ台","崩れる足場","昇降足場","路上障害","頭上障害","特殊路面","低い天井","危険な水面・溶岩","断続レーザー"};
    private boolean accept(){long n=SystemClock.uptimeMillis();if(n<clickAfter)return false;clickAfter=n+260;return true;}
    private static String group(int n){return GROUPS[n];} private static final String[] GROUPS={"通常武器","進化武器","究極武器","パッシブ","敵・ボス","エリア"};
    private static String prefix(int n){return n==0?"w:":n==1?"v:":n==2?"u:":n==3?"p:":"";}
    private static String[] names(int n){return n==0?Progress.WEAPON:n==1?Progress.EVOLUTION:n==2?Progress.ULTIMATE:n==3?Progress.PASSIVE:n==4?World.ENEMY:World.AREA;}
    private static String[] ids(int n){return n==0?Progress.WEAPON_ID:n==1?Progress.EVOLUTION_ID:n==2?Progress.ULTIMATE_ID:n==3?Progress.PASSIVE_ID:n==4?RecordBook.EIDS:RecordBook.AIDS;}
    private void codex(int origin){backFromCodex=origin;if(run!=null){book.collect(run);book.flush();}show(CODEX);}
    private String summary(){return (int)run.distance+" m    Lv "+run.level+"    ライフ "+run.hp+" / "+run.maxHp;}
    private void start(){run=new Run(System.nanoTime(),starter);recorded=false;covered=false;clickAfter=0;show(LIVE);}
    private void fromState(){if(dead||run==null)return;if(run.state==Run.OVER){
        if(!recorded){recorded=true;book.finish(run);}show(END);
    }else if(covered||run.state==Run.PAUSE)show(PAUSED);
    else if(run.state==Run.CHOICE||run.state==Run.CHEST)show(REWARD);else show(LIVE);}
    private void pauseScreen(){if(run==null)return;covered=true;run.pause();handler.removeCallbacks(splash);show(PAUSED);book.collect(run);book.flush();}
    private void freeze(){if(dead||replacing||root==null||run==null)return;
        if(page==LIVE||page==REWARD||page==CHEST_EFFECT)pauseScreen();else{track.clearInput();unschedule();clock.clear();}}
    boolean playable(){return !dead&&!replacing&&resumed&&!covered&&page==LIVE&&run!=null&&run.state==Run.PLAY&&root!=null&&root.hasWindowFocus()&&root.isShown();}
    private void updateHud(){if(lastHud>=0&&run.ticks-lastHud<15)return;
        if(lastHud<0)motionAllowed=android.animation.ValueAnimator.areAnimatorsEnabled();lastHud=run.ticks;
        String stats=(int)run.distance+" m  ·  "+World.AREA[run.area]+"\nHP "+run.hp+"/"+run.maxHp+"   Lv "+run.level;
        if(run.comboTick>0&&run.combo>=2&&run.progress.passives[29]>0)stats+="   ×"+run.combo;
        hud.setText(stats);
        hud.setContentDescription(summary()+"、経験値 "+run.xp+" / "+run.progress.neededXP()+"、"+World.AREA[run.area]+"。装備の詳細は一時停止で確認できます。");loadout.invalidate();}
    private void schedule(){if(!framePosted&&playable()){framePosted=true;Choreographer.getInstance().postFrameCallback(this);}}
    private void unschedule(){if(framePosted){framePosted=false;Choreographer.getInstance().removeFrameCallback(this);}}
    @Override public void doFrame(long nanos){framePosted=false;if(!playable()){clock.clear();return;}
        int steps=clock.steps(nanos);for(int i=0;i<steps&&run.state==Run.PLAY;i++)run.step();
        if(run.state!=Run.PLAY){fromState();return;}if(steps!=0){updateHud();track.invalidate();}schedule();}
    private void back(){if(dead||replacing)return;switch(page){
        case LIVE:case REWARD:pauseScreen();break;case CHEST_EFFECT:handler.removeCallbacks(splash);fromState();break;
        case PAUSED: show(QUIT);break;case QUIT:show(PAUSED);break;case CODEX:show(backFromCodex);break;
        case ENTRIES:show(CODEX);break;case STARTER_DETAIL:show(STARTER);break;case GUIDE:case STARTER:show(START);break;default:close();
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
