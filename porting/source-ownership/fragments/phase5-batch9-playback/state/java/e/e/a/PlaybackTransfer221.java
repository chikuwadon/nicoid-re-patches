package e.e.a;
import android.app.Activity;
import android.os.Handler;
import android.os.Looper;
import android.view.View;
import java.util.UUID;
/** Current transfer state, callbacks and playback handoff operations. */
public final class PlaybackTransfer221 {
    static final class Transfer {
        boolean committing, playing, resumeOnCancel, toPopup;
        String id, token;
        long position;
        Object source, sourcePlayer, target, targetPlayer;
        float speed;
        Runnable timeout;
        Transfer() {}
    }

    private static final Handler MAIN=new Handler(Looper.getMainLooper());
    static final String PORTRAIT="nicoid_portrait_restore",TOKEN="nicoid_playback_transfer";
    private static Transfer pending;
    private PlaybackTransfer221(){}
    static Object get(Object o,String n)throws Exception{return Playback214.get(o,n);}
    static void set(Object o,String n,Object value)throws Exception{o.getClass().getField(n).set(o,value);}
    static Object call(Object o,String n,Class<?>[] types,Object... args)throws Exception{return o.getClass().getMethod(n,types).invoke(o,args);}
    static String id(Object o,boolean popup)throws Exception{return String.valueOf(get(o,popup?"f":"b0"));}
    static boolean isPlaying(Object o)throws Exception{return PlaybackState.isPlaying(o);}
    static long position(Object o)throws Exception{return PlaybackState.nonnegativePosition(o);}
    static boolean valid(Transfer t){if(t==null)return false;try{return get(t.source,t.toPopup?"a0":"e")==t.sourcePlayer&&t.id.equals(id(t.source,!t.toPopup));}catch(Exception ignored){return false;}}
    public static boolean retaining(Activity a){Transfer t=pending;if(t==null||!t.toPopup||!valid(t))return false;try{return get(t.source,"A1")==a;}catch(Exception ignored){return false;}}
    public static Object keepPopupModel(Object fallback){fallback=PopupReturn244.keep(fallback);Transfer t=pending;if(t!=null&&!t.toPopup&&valid(t)){try{fallback=t.source.getClass().getField("k0").get(null);}catch(Exception ignored){}}return fallback;}
    static boolean matches(Transfer t,Object o,boolean popup){if(t==null||t.toPopup!=popup||!valid(t))return false;try{if(!t.id.equals(id(o,popup)))return false;if(popup)return t.target==o;Activity a=(Activity)get(o,"A1");return a!=null&&t.token.equals(a.getIntent().getStringExtra(TOKEN));}catch(Exception ignored){return false;}}
    static Transfer capture(Object source,boolean popup)throws Exception{
        if(pending!=null)throw new IllegalStateException("Transfer already in progress");
        final Transfer t=new Transfer();t.source=source;t.sourcePlayer=get(source,popup?"e":"a0");t.id=id(source,popup);
        if(t.sourcePlayer==null||t.id.length()==0||"null".equals(t.id))throw new IllegalStateException("No prepared source");
        if(((Number)call(t.sourcePlayer,"getDuration",new Class<?>[0])).longValue()<=0)throw new IllegalStateException("Source not prepared");
        t.position=position(t.sourcePlayer);t.playing=isPlaying(t.sourcePlayer);t.toPopup=!popup;t.token=UUID.randomUUID().toString();
        try{t.speed=((Number)call(t.sourcePlayer,"getPlaybackSpeed",new Class<?>[0])).floatValue();}catch(Exception ignored){t.speed=1f;}
        if(Float.isNaN(t.speed)||Float.isInfinite(t.speed)||t.speed<=0)t.speed=1f;
        pending=t;t.timeout=new Runnable(){public void run(){if(pending==t){cancel(t);ModernDebug.record("Playback transfer timed out; original session retained");}}};
        MAIN.postDelayed(t.timeout,20000);return t;
    }
    static void awaitStart(final Transfer t,final int attempt){
        MAIN.postDelayed(new Runnable(){public void run(){if(pending!=t)return;try{if(!valid(t)){cancel(t);return;}if(isPlaying(t.targetPlayer)){complete(t);return;}if(attempt>=29){cancel(t);return;}awaitStart(t,attempt+1);}catch(Exception ignored){cancel(t);}}},100);
    }
    public static void popupControls(final Object owner){
        String tag="popup-portrait-restore";
        try{View root=(View)get(owner,"a");android.view.ViewGroup controls=(android.view.ViewGroup)root.findViewWithTag("popup-modern-controls");
            if(controls==null||root.findViewWithTag(tag)!=null)return;
            View button=PlaybackBar221.button(root.getContext(),"▯",PanelUi.tr(root.getContext(),"縦向き通常再生へ戻る","Return to portrait playback","返回直向一般播放"),
                new View.OnClickListener(){public void onClick(View v){restore(owner,true);}});
            button.setTag(tag);controls.addView(button,new android.view.ViewGroup.LayoutParams(PanelUi.dp(root.getContext(),44),PanelUi.dp(root.getContext(),44)));
        }catch(Exception e){android.util.Log.w("nicoid-transfer","Cannot attach portrait restore control",e);}
    }
    // Current approved transfer operations, source-only verification.
    static void cancel(Transfer t){if(pending!=t)return;pending=null;MAIN.removeCallbacks(t.timeout);try{if(t.committing&&t.targetPlayer!=null)call(t.targetPlayer,"pause",new Class<?>[0]);if(t.committing&&t.resumeOnCancel&&valid(t)&&PlaybackSession.allowRetry(t.source))call(t.sourcePlayer,"start",new Class<?>[0]);}catch(Exception e){android.util.Log.w("nicoid-transfer","Cannot restore original playback",e);}try{if(t.target instanceof android.app.Service)((android.app.Service)t.target).stopSelf();else if(t.target!=null){Activity a=(Activity)get(t.target,"A1");if(a!=null&&t.token.equals(a.getIntent().getStringExtra(TOKEN)))a.finish();}}catch(Exception ignored){}}
    static void complete(Transfer t)throws Exception{if(pending!=t)return;pending=null;MAIN.removeCallbacks(t.timeout);PlaybackHandoffOptions.apply(t.source,t.target,t.toPopup);if(t.toPopup){Object src=t.source;Activity a=(Activity)get(src,"A1");if(!VideoTabInlineController248.transferred248(a,src))a.finish();}else{portrait(t.target);((Activity)get(t.target,"A1")).getIntent().removeExtra(PORTRAIT);((android.app.Service)t.source).stopSelf();}ModernDebug.record("Playback transfer ready; position, state and speed preserved");PlaybackBar221.refresh();}
    public static boolean restore(Object o,boolean popup) {
        boolean restored=Media3PlaybackHandoff.tryRestorePopup(o);if(restored)return restored;
        Transfer t=null;
        try {
            if(pending!=null)return false;
            android.app.Service svc=(android.app.Service)o;t=capture(o,true);
            Object model=o.getClass().getField("k0").get(null);
            Class.forName("com.sauzask.nicoid.NicoidVideoFragment").getField("V1").set(null,model);
            android.content.Intent i=new android.content.Intent("android.intent.action.VIEW",android.net.Uri.parse(new StringBuilder("https://www.nicovideo.jp/watch/").append(t.id).toString()))
                .setClassName(svc,"com.sauzask.nicoid.NicoidVideoActivity").addFlags(0x10000000).putExtra("intentselect",true).putExtra("playposition",(int)Math.min(Integer.MAX_VALUE,t.position)).putExtra(TOKEN,t.token).putExtra(PORTRAIT,popup);
            Object info=o.getClass().getField("s0").get(null);if(info instanceof android.os.Bundle)i.putExtra("infodata",(android.os.Bundle)info);
            Object rows=get(o,"O");if(rows instanceof java.util.ArrayList){
                Class<?> v0=Class.forName("e.e.a.v0");
                Class<?>[] types=new Class<?>[4];types[0]=android.content.Intent.class;types[1]=java.util.ArrayList.class;types[2]=int.class;types[3]=boolean.class;
                java.lang.reflect.Method method=v0.getMethod("a",types);
                Object[] args=new Object[4];args[0]=i;args[1]=rows;args[2]=((Number)get(o,"P")).intValue();args[3]=true;method.invoke(null,args);
            }
            svc.startActivity(i);return true;
        }catch(Exception e){if(t!=null)cancel(t);android.util.Log.w("nicoid-transfer","Cannot restore playback",e);return false;}
    }
    public static boolean allowStart(Object p){MiniSession225.Session s=MiniSession225.access$2();if(s!=null&&p==s.video&&s.firstResume&&!s.directEntry&&!s.intendedPlaying)return false;Transfer t=pending;if(t==null)return true;if(t.committing&&t.targetPlayer==p)return true;try{if(t.toPopup){if(t.target!=null&&get(t.target,"e")==p)return false;return true;}if(!(p instanceof View))return true;android.content.Context c=((View)p).getContext();for(int i=0;i<8&&c instanceof android.content.ContextWrapper;i++){if(c instanceof Activity)return !t.token.equals(((Activity)c).getIntent().getStringExtra(TOKEN));c=((android.content.ContextWrapper)c).getBaseContext();}}catch(Exception e){android.util.Log.w("nicoid-transfer","Cannot inspect pending playback",e);}return true;}



    public static void prepared(Object owner,boolean popup) {
        Transfer t=pending;if(!matches(t,owner,popup)||t.committing)return;
        try {
            if(t.toPopup){Activity a=(Activity)get(t.source,"A1");if(a==null||a.isFinishing()||a.isDestroyed()){cancel(t);return;}}
            t.target=owner;
            Object player=get(owner,popup?"e":"a0");
            if(Media3PlaybackHandoff.isBinding(player)){complete(t);return;}
            long duration=((Number)call(player,"getDuration",new Class<?>[0],new Object[0])).longValue();if(duration<=0)return;
            long pos=Math.min(position(t.sourcePlayer),Math.max(0,duration-1));boolean playing=MiniPolicy263.commit(t,t.sourcePlayer);
            Class<?>[] speedType=new Class<?>[]{float.class};Object[] speedArgs=new Object[1];speedArgs[0]=t.speed;call(player,"setPlaybackSpeed",speedType,speedArgs);
            if(Math.abs(position(player)-pos)>250){Class<?>[] seekType=new Class<?>[]{long.class};Object[] seekArgs=new Object[1];seekArgs[0]=pos;call(player,"seekTo",seekType,seekArgs);}
            t.targetPlayer=player;t.resumeOnCancel=playing;t.committing=true;
            call(t.sourcePlayer,"pause",new Class<?>[0],new Object[0]);call(player,playing?"start":"pause",new Class<?>[0],new Object[0]);
            if(playing&&!isPlaying(player))awaitStart(t,0);else complete(t);
        }catch(Exception e){cancel(t);android.util.Log.w("nicoid-transfer","Cannot finish playback transfer",e);}
    }
    public static void bindService(Object owner,android.content.Intent i){Transfer t=pending;if(t!=null&&t.toPopup&&i!=null&&t.token.equals(i.getStringExtra(TOKEN))&&t.id.equals(i.getStringExtra("url")))t.target=owner;}
    public static void destroyed(Object owner){Transfer t=pending;if(t!=null&&(t.source==owner||t.target==owner))cancel(t);PlaybackBar221.refresh();}
    public static void portrait(Object owner){if(owner==null||!(owner instanceof com.sauzask.nicoid.NicoidVideoFragment))return;try{Activity a=(Activity)get(owner,"A1");if(a!=null&&a.getIntent().getBooleanExtra(PORTRAIT,false))PlayerGestures219.fullscreen(a,owner,false);}catch(Exception e){android.util.Log.w("nicoid-transfer","Cannot restore portrait layout",e);}}
    static android.content.Intent serviceIntent(android.content.Context c,Transfer t,boolean background){
        android.content.Intent i=new android.content.Intent().setClassName(c,"com.sauzask.nicoid.NicoidPopupViewService").putExtra("url",t.id).putExtra("nowpoti",(int)Math.min(Integer.MAX_VALUE,t.position)).putExtra("isBackgroundPlay",background);
        if(background)i.putExtra("nicoid_mini_continue_263",MiniPolicy263.capture(t,t.sourcePlayer));
        return i.putExtra(TOKEN,t.token);
    }
    public static boolean stopService(android.content.Context c,android.content.Intent i){
        if(PopupReturn244.retaining(c,i))return true;Transfer t=pending;
        if(t!=null&&!t.toPopup&&valid(t)&&c instanceof Activity&&i!=null&&i.getComponent()!=null&&"com.sauzask.nicoid.NicoidPopupViewService".equals(i.getComponent().getClassName())&&t.token.equals(((Activity)c).getIntent().getStringExtra(TOKEN)))return true;
        return c.stopService(i);
    }
    public static boolean popup(Object owner,boolean background) {
        Transfer t=null;
        try {
            Activity a=(Activity)get(owner,"A1");
            if(a==null||a.isFinishing()||PlayerGestures219.flag(owner,"x0"))return false;
            Transfer prev=pending;
            if(prev!=null)return prev.source==owner;
            if(!background&&!VideoMiniPlayer.canTransfer(a,owner)){
                FeedbackHud219.makeText(a,PanelUi.tr(a,"ポップアップ再生には他のアプリの上に表示する権限が必要です","Allow display over other apps for popup playback","懸浮播放需要顯示於其他應用程式上層的權限"),0).show();return false;
            }
            Object model=get(owner,"g1");if(model==null||get(model,"d")==null)return false;
            t=capture(owner,false);
            android.content.Intent i=serviceIntent(a,t,background);
            VideoMiniPlayer.markAudioOnly(i,owner);
            Class<?> f=Class.forName("com.sauzask.nicoid.NicoidVideoFragment"),svc=Class.forName("com.sauzask.nicoid.NicoidPopupViewService"),v0=Class.forName("e.e.a.v0");
            f.getField("V1").set(null,model);svc.getField("t0").setInt(null,(int)Math.min(Integer.MAX_VALUE,t.position));
            Object rows=get(owner,"C1");
            if(rows instanceof java.util.ArrayList){
                Class<?>[] types=new Class<?>[4];types[0]=android.content.Intent.class;types[1]=java.util.ArrayList.class;types[2]=int.class;types[3]=boolean.class;
                java.lang.reflect.Method method=v0.getMethod("a",types);
                Object[] args=new Object[4];args[0]=i;args[1]=rows;args[2]=((Number)get(owner,"D1")).intValue();args[3]=true;
                method.invoke(null,args);
            }
            v0.getMethod("a",new Class<?>[]{android.content.Context.class,android.content.Intent.class}).invoke(null,new Object[]{a,i});
            ModernDebug.record(background?"Preparing background playback transfer":"Preparing popup playback transfer");
            return true;
        }catch(Exception e){if(t!=null)cancel(t);android.util.Log.w("nicoid-transfer","Cannot prepare playback transfer",e);return false;}
    }

    public static int policy(Object owner,boolean back){if(MiniSession225.back(owner,back))return 1;try{if(AppSwitchGuard.intercept(owner,back))return 0;Activity a=(Activity)owner;Object player=PlaybackRouting25.owner(a);if(player==null||a.isFinishing())return -1;Transfer t=pending;if(t!=null&&t.source==player)return 1;if(!isPlaying(get(player,"a0")))return -1;String option=android.preference.PreferenceManager.getDefaultSharedPreferences(a).getString(back?"back_playback":"app_switch_playback","none");if(!"popup".equals(option)&&!"background".equals(option))return -1;return popup(player,"background".equals(option))?1:0;}catch(Exception ignored){return -1;}}
}
