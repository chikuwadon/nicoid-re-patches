package e.e.a;
import android.widget.FrameLayout;
import android.widget.Button;
import android.widget.TextView;
import android.app.Activity;
import android.app.AlertDialog;
import android.content.DialogInterface;
import android.view.View;
import android.os.Bundle;
import android.content.Intent;
import android.content.Context;
import org.json.JSONObject;
import android.os.SystemClock;
import java.util.UUID;
import java.util.*;
import java.lang.ref.WeakReference;
import java.util.concurrent.*;
import android.app.Service;
import android.os.AsyncTask;
import android.os.Build;
import android.graphics.Rect;
import android.view.*;
import android.widget.LinearLayout;
import android.widget.Toast;
/** Current data fragment. All enclosing controller code remains separately owned. */
public final class VideoTabInlineController248 implements VideoTabMenu248.Navigator,VideoDescriptionLinks248.Host {
    // Exact compile-only access declarations; never used as a donor.
    static SavedTabs227.Tab access$0(VideoTabInlineController248 c){return c.active;}
    static FrameLayout access$1(VideoTabInlineController248 c){return c.content;}
    static Object access$2(VideoTabInlineController248 c){return c.fragment;}
    static boolean access$3(VideoTabInlineController248 c){return c.activeSignedIn248;}
    private static final class Parked {
        Object engine;
        VideoTabHistory248.Entry entry;
        final FrameLayout frame;
        Object page;
        final boolean signedIn;
        final SavedTabs227.Tab tab;
        Parked(VideoTabInlineController248 c) {
            tab=access$0(c);entry=tab.videoHistory248.current();frame=access$1(c);page=access$2(c);signedIn=access$3(c);
        }
    }
    private static final class Return248 implements Runnable {
        boolean accepted;
        final String anchor;
        final VideoTabInlineController248 controller;
        final SavedTabs227 data;
        final int generation;
        final PopupReturn244.Pending handoff;
        final String id,nonce;
        Object player;
        final Intent prepared;
        final long sent;
        final int task;
        Return248(VideoTabInlineController248 c, PopupReturn244.Pending h, Intent intent,String videoId) {
            controller=c;handoff=h;prepared=intent;id=videoId;
            generation=access$4(c).generation;task=access$5(c).getTaskId();
            anchor=access$4(c).currentId;data=MultiTabs227.data();
            sent=SystemClock.uptimeMillis();nonce=UUID.randomUUID().toString();
        }
        boolean valid() {
            VideoTabInlineController248 c=controller;
            return handoff==PopupReturn244.pending && !handoff.adopted && handoff.target==null &&
                handoff.owner==null && !handoff.finishing && access$6(c) && !access$7(c) &&
                access$8(c)==null && access$4(c).generation==generation && MultiTabs227.data()==data &&
                access$9(access$4(c).currentId,anchor) && access$5(c).getTaskId()==task &&
                !access$5(c).isChangingConfigurations() && !"legacy".equals(VideoTabLinkSettings248.read(access$5(c))) &&
                prepared.getLongExtra("nicoid_popup_return_244",-1L)==handoff.token;
        }
        @Override public void run() {
            if(access$10()!=this) return;
            access$11(null);
            if(handoff!=PopupReturn244.pending) return;
            try {
                if(valid() && !accepted){PlaybackNavigation114.launchNative248(handoff.service,prepared);return;}
            } catch(RuntimeException | LinkageError ex) {access$12(ex);}
            PopupReturn244.cancel(handoff);
        }
    }
    private static final class Request {
        final boolean create, full;
        final SavedTabs227 data;
        final int generation,page,start;
        final String id,title;
        String infoVideoId;
        final VideoTabMenu248 jump;
        Return248 returning248;
        boolean selectionOnly;
        final SavedTabs227.Tab tab;
        Parked warm;
        Request(SavedTabs227.Tab tab,String id,String title,int page,int start,VideoTabMenu248 jump,int generation,boolean full) {
            data=MultiTabs227.data();create=tab==null;
            this.tab=create?VideoTabPersistence248.create(id,title,page):tab;
            this.id=id;this.title=title;this.page=page;this.start=start;this.jump=jump;this.full=full&&page==0;this.generation=generation;
        }
    }

    // ABI-only enclosing controller and accessor projections. The nested bodies
    // below are genuine anonymous listeners; these outer shells are not owners.
    static MultiTabs227.Host access$4(VideoTabInlineController248 c){return c.host;}
    static Activity access$5(VideoTabInlineController248 c){return c.owner;}
    static boolean access$6(VideoTabInlineController248 c){return c.live();}
    static boolean access$7(VideoTabInlineController248 c){return c.switching;}
    static Request access$8(VideoTabInlineController248 c){return c.pending;}
    static boolean access$9(String a,String b){return same(a,b);}
    static Return248 access$10(){return flight248;}
    static void access$11(Return248 r){flight248=r;}
    static void access$12(Throwable t){logFailure(t);}
    static AlertDialog access$13(VideoTabInlineController248 c){return c.choice;}
    static void access$14(VideoTabInlineController248 c,AlertDialog d){c.choice=d;}
    static Object access$15(VideoTabInlineController248 c){return c.selection;}
    static boolean access$16(VideoTabInlineController248 c){return c.mountedVideo();}
    static boolean access$17(VideoTabInlineController248 c,boolean replace,String id,String title,int page,int start,boolean full){return c.openSlot(replace,id,title,page,start,full);}
    static Runnable access$18(VideoTabInlineController248 c){return c.postedRequest248;}
    static void access$19(VideoTabInlineController248 c,Runnable r){c.postedRequest248=r;}
    static boolean access$20(VideoTabInlineController248 c,Request p){return c.current(p);}
    static void access$21(VideoTabInlineController248 c,Request p){c.discard(p);}
    static Parked access$22(VideoTabInlineController248 c,Request p){return c.reusable248(p);}
    static void access$23(VideoTabInlineController248 c,Request p){c.loadInfo(p);}
    static void access$24(VideoTabInlineController248 c,Request p,Bundle b){c.install(p,b);}
    static void access$25(VideoTabInlineController248 c,Request p,Throwable t){c.failed(p,t);}
    static Bundle access$26(d0 worker,String id,org.json.JSONObject value){return decodeInfo248(worker,id,value);}
    static void access$27(VideoTabInlineController248 c,FutureTask task){c.loading=task;}
    static Button access$28(VideoTabInlineController248 c){return c.infoPlay;}
    static boolean access$29(VideoTabInlineController248 c,SavedTabs227.Tab tab,String id,String title,int page,int pos,VideoTabMenu248 m){return c.request(tab,id,title,page,pos,m);}

    private boolean route(final String id, final String title, final int page, final int start, final boolean full) {
        final SavedTabs227 source = MultiTabs227.data();
        final Object token = access$15(this);
        final int generation = access$4(this).generation;
        final String sourceTab = access$4(this).currentId;
        DialogInterface.OnClickListener click = new DialogInterface.OnClickListener() {
            @Override public void onClick(DialogInterface dialog, int which) {
                if (dialog != access$13(VideoTabInlineController248.this) || (which != 0 && which != 1)) return;
                access$14(VideoTabInlineController248.this,null);
                if (!access$6(VideoTabInlineController248.this) || access$7(VideoTabInlineController248.this) ||
                    source != MultiTabs227.data() || token != access$15(VideoTabInlineController248.this) ||
                    generation != access$4(VideoTabInlineController248.this).generation ||
                    !access$9(sourceTab,access$4(VideoTabInlineController248.this).currentId) ||
                    !access$16(VideoTabInlineController248.this) ||
                    !"ask".equals(VideoTabLinkSettings248.read(access$5(VideoTabInlineController248.this)))) return;
                access$17(VideoTabInlineController248.this,which==1,id,title,page,start,full);
            }
        };
        DialogInterface.OnDismissListener dismiss = new DialogInterface.OnDismissListener() {
            @Override public void onDismiss(DialogInterface dialog) {
                if (access$13(VideoTabInlineController248.this)==dialog) access$14(VideoTabInlineController248.this,null);
            }
        };
        throw new AssertionError();
    }
    private boolean queueRequest248(SavedTabs227.Tab tab,String id,String title,int page,int start,VideoTabMenu248 jump,boolean selectionOnly,boolean full) {
        final Request p=access$8(this);
        Runnable task=new Runnable() {
            @Override public void run() {
                if(access$18(VideoTabInlineController248.this)==this) access$19(VideoTabInlineController248.this,null);
                if(!access$20(VideoTabInlineController248.this,p)){
                    access$21(VideoTabInlineController248.this,p); return;
                }
                try {
                    p.warm=access$22(VideoTabInlineController248.this,p);
                    if (p.warm==null && p.page==1) access$23(VideoTabInlineController248.this,p);
                    else access$24(VideoTabInlineController248.this,p,null);
                } catch(RuntimeException | LinkageError ex) {access$25(VideoTabInlineController248.this,p,ex);}
            }
        };
        throw new AssertionError();
    }
    private void ensureArea() {
        View.OnClickListener listener=new View.OnClickListener() {
            @Override public void onClick(View view) {
                if(view!=access$28(VideoTabInlineController248.this) || access$0(VideoTabInlineController248.this)==null ||
                   access$8(VideoTabInlineController248.this)!=null || access$7(VideoTabInlineController248.this) ||
                   !access$6(VideoTabInlineController248.this)) return;
                if(!access$0(VideoTabInlineController248.this).id.equals(access$4(VideoTabInlineController248.this).currentId) ||
                   MultiTabs227.data().find(access$0(VideoTabInlineController248.this).id)!=access$0(VideoTabInlineController248.this) ||
                   !VideoTabPersistence248.valid(access$0(VideoTabInlineController248.this))) return;
                VideoTabHistory248.Entry entry=access$0(VideoTabInlineController248.this).videoHistory248.current();
                if(entry.page!=1) return;
                access$29(VideoTabInlineController248.this, access$0(VideoTabInlineController248.this),entry.videoId,entry.title,0,Math.max(0,access$0(VideoTabInlineController248.this).position),null);
            }
        };
        throw new AssertionError();
    }
    public static void bindDescription(Activity activity,final TextView view) {
        if(of(activity,false)==null||view==null)return;
        Runnable task=new Runnable(){@Override public void run(){VideoDescriptionLinks248.activate(view);}};
        ((View)view).post(task);
    }
    private static final int DESCRIPTION=0x7f08007a,FULL_UI=0x1006,FULL_WINDOW=0x400,LIVE_LIMIT248=2,OWNED_UI=0x1106;
    private static final String INFO="com.sauzask.nicoid.NicoidVideoInfoActivity",LIST="com.sauzask.nicoid.NicoidVideoListActivity",NATIVE_TAB="nicoid_saved_tab_id",PLAYER="com.sauzask.nicoid.NicoidVideoActivity",RESTORE_VIDEO="nicoid_restore_inline_video248",RETURN_NONCE="nicoid_tab_return_nonce_248",RETURN_TOKEN="nicoid_popup_return_244",SLOT="nicoid-inline-video-content",SPACER="nicoid-tab-layout-spacer",STRIP="nicoid-video-tabs";
    private static final long RETURN_TTL=4500L;
    private static final Map<Object,Boolean> INLINE_PLAYERS=Collections.synchronizedMap(new WeakHashMap<Object,Boolean>());
    private static final Map<Object,Boolean> PARKED_PLAYERS248=Collections.synchronizedMap(new WeakHashMap<Object,Boolean>());
    private static final Map<Object,WeakReference<VideoTabInlineController248>> quiet248=Collections.synchronizedMap(new WeakHashMap<Object,WeakReference<VideoTabInlineController248>>());
    private static final ThreadLocal<Activity> notification248=new ThreadLocal<>();
    private static Return248 flight248;
    private static volatile Object mountingQuiet248;
    private final Rect windowFrame=new Rect();
    private final int[] windowLocation=new int[2];
    private final LinkedHashMap<String,Parked> parked=new LinkedHashMap<>();
    private final Map<View,Integer> suppressedChrome=new WeakHashMap<>();
    private final MultiTabs227.Host host;
    private final Activity owner;
    private Return248 acquiring248;
    private SavedTabs227.Tab active;
    private boolean activeSignedIn248,destroyed,fullscreen,fullscreenInfo,savedWindowFullscreen,switching;
    private VideoTabContentArea248 area;
    private float bodyOffset;
    private AlertDialog choice;
    private LinearLayout column248;
    private FrameLayout content;
    private Object fragment,selection,transferredSelection248;
    private TabFullscreenBackdrop310 fullscreenBackdrop310;
    private WeakReference infoFade313;
    private View infoLoading266,translatedBody;
    private Button infoPlay;
    private String lastVideoId,listId;
    private FutureTask<Void> loading;
    private VideoTabFragmentMount248 mount;
    private Integer originalOrientation;
    private Request pending;
    private Object[] platformBack248;
    private Runnable postedRequest248;
    private int savedImmersiveBits;

    private VideoTabInlineController248(MultiTabs227.Host h){
        host=h;owner=h.a;h.videoNavigator248=this;VideoDescriptionLinks248.attach(owner,this);
    }

    static boolean relatedFromStandalone279(Activity a,String id,String title){return false;}
    public static void updateInlineFullscreen(Object fragment){updateInlineViewport(fragment);}
    static Media3VideoPlayer engineD7(Object value){return engine248(value);}
    static String titleQueueD7(String id,Object title){return usableTitle248(id,title);}
    boolean dropFailedD7(String id){return drop248(id);}
    int predictiveGeneration312(){return host.generation;}
    private boolean leave(){return leave(true);}
    private boolean leave(boolean preserve){return leaveD7(preserve,false);}
    private boolean park248() throws Exception{return parkD7(false);}
    public static boolean returnToVideoTab248(Service service,Intent intent){return retainedReturn248(service,intent,null);}
    public static void addPlayerFlags(Window w,int flags,Object player){if(!inlinePlayer(player))w.addFlags(flags);}
    public static void adoptedEngine248(Object engine){if(engine instanceof Media3VideoPlayer)quiet248.remove(engine);}
    public static void clearPlayerFlags(Window w,int flags,Object player){if(!inlinePlayer(player))w.clearFlags(flags);}
    private void discard(Request p){if(pending==p){abandonRestore248();cancel();}}
    public static void setPlayerSystemUi(View v,int flags,Object player){if(!inlinePlayer(player))v.setSystemUiVisibility(flags);}
    public static void startFromList(Activity a,Intent i){if(!intent(a,i))a.startActivity(i);}
    public static void beforeSave(Activity a){VideoTabInlineController248 c=of(a,false);if(c!=null){c.cancel();c.snapshot(false);}}
    static boolean isInfoFadeCurrent313(Activity a,View v){return infoFadeOwner313(a,v)!=null;}
    static void markQueueD7(Object player,boolean mark){Map<Object,Boolean> m=INLINE_PLAYERS;if(mark)m.put(player,Boolean.TRUE);else m.remove(player);}
    public static boolean quietMountReturn(Object player){Object quiet=mountingQuiet248;return player!=null&&player==quiet;}
    static void refreshInfoFade313(Activity a,View v){VideoTabInlineController248 c=infoFadeOwner313(a,v);if(c!=null)SelectionSurface263.refresh(c.host.bar);}
    static boolean relatedCanFromStandalone279(Activity a){return relatedListHost279(a)!=null;}
    static boolean tabletQueueD7(Activity a){VideoTabInlineController248 c=of(a,false);if(c!=null)return c.tablet();return false;}
    void movedD7(Object old,Object value){Map<Object,Boolean> m=PARKED_PLAYERS248;m.remove(old);Boolean yes=Boolean.TRUE;m.put(value,yes);INLINE_PLAYERS.put(value,yes);}
    void sealD7(Object old,Object value){if(old!=null&&old!=value){WeakReference<VideoTabInlineController248> ref=new WeakReference<>(this);quiet248.put(old,ref);}}
    public static void inlineTouch(Activity a,MotionEvent e){if(e!=null&&inlineTouchPlayer(a)!=null){TapControls141.activityInput(a,e);TapControls141.activityTouch(a,e);}}
    public static boolean inlineFullscreen(Activity a){VideoTabInlineController248 c=of(a,false);return c!=null&&c.fullscreen;}
    public static boolean inlinePlayer(Object p){return p!=null&&INLINE_PLAYERS.containsKey(p);}
    public static Object inlineTouchPlayer(Activity a){return TabRoutes228.foreground.get()==a?switchPlayer248(a):null;}
    private void notice(String jp,String en,String tw){Toast.makeText(owner,PanelUi.tr(owner,jp,en,tw),0).show();}
    public static boolean parkedPlayer248(Object p){return p!=null&&PARKED_PLAYERS248.containsKey(p);}
    private static boolean same(String a,String b){return a==null?b==null:a.equals(b);}
    static boolean busyD5(Activity a){VideoTabInlineController248 c=of(a,false);if(c!=null&&c.pending==null)return c.switching;return true;}
    public static void legacyFinish(Activity a){if(!LIST.equals(a.getClass().getName()))a.finish();}
    static SavedTabs227.Tab nativeSlot248(SavedTabs227 data,String id){SavedTabs227.Tab t=data.find(id);return t!=null&&"video".equals(t.screen)?null:t;}
    private static VideoTabInlineController248 of(Activity a,boolean create){return a==null?null:of((MultiTabs227.Host)MultiTabs227.HOSTS.get(a),create);}
    private void releaseReturn248(){Return248 r=acquiring248;acquiring248=null;if(r!=null&&r.handoff==PopupReturn244.pending)PopupReturn244.cancel(r.handoff);}
    private void clearInfoFade313(){WeakReference r=infoFade313;infoFade313=null;if(r!=null){Object v=r.get();if(v instanceof InfoPending312)((InfoPending312)v).endFade313();}}
    static void rememberInfo310(MultiTabs227.Host h){VideoTabInlineController248 c=of(h,false);if(c!=null&&c.splitInfoEntry265()!=null)TabPreview309.rememberInfo(h,c.active,c.column248);}
    private boolean request(SavedTabs227.Tab t,String id,String title,int page,int start,VideoTabMenu248 m){return requestMode(t,id,title,page,start,m,false);}
    private static Media3VideoPlayer engine248(Object p){if(!(p instanceof View))return null;try{return Dev139.player((View)p);}catch(Exception|LinkageError ex){return null;}}
    private boolean hasInfoFade313(View v){if(infoFade313==null)return false;Object o=infoFade313.get();if(o instanceof InfoPending312)return ((InfoPending312)o).fading313(v);return false;}
    private boolean requestMode(SavedTabs227.Tab t,String id,String title,int page,int start,VideoTabMenu248 m,boolean full){return queueRequest248(t,id,title,page,start,m,full,false);}
    private boolean requestSelection248(SavedTabs227.Tab t,VideoTabHistory248.Entry e){return queueRequest248(t,e.videoId,e.title,e.page,0,null,false,true);}
    private void unregisterBack248(){Object[] p=platformBack248;if(p==null)return;try{platformBack248=PredictiveBack264.unregister(p);}catch(RuntimeException|LinkageError ex){logFailure(ex);}}
    private void activateLinks(){View v=content==null?null:content.findViewById(DESCRIPTION);if(v instanceof TextView)VideoDescriptionLinks248.activate((TextView)v);}
    public static boolean centerHost(Activity a){return a!=null&&LIST.equals(a.getClass().getName());}
    private void deactivateLinks(){View v=content==null?null:content.findViewById(DESCRIPTION);if(v instanceof TextView)VideoDescriptionLinks248.deactivate((TextView)v);}
    private void hideInfoLoading266(){View v=infoLoading266;infoLoading266=null;if(v instanceof InfoPending312){((InfoPending312)v).release();SelectionSurface263.refresh(host.bar);return;}removeInfoLoading266(v);}
    static Object activeList263(Activity a){if(!videoChromeActive(a))return null;VideoTabInlineController248 c=of(a,false);if(c==null||c.switching)return null;Object f=c.fragment;return f instanceof com.sauzask.nicoid.NicoidVideoListFragment?f:null;}
    static SavedTabs227.Tab backing248(Activity a){SavedTabs227.Tab t=nativeSlot248(MultiTabs227.data(),a.getIntent().getStringExtra(NATIVE_TAB));return list248(t)?t:null;}
    static void cancelFetch248(FutureTask<?> task,Executor e){task.cancel(true);if(e instanceof ThreadPoolExecutor)((ThreadPoolExecutor)e).remove(task);}
    private static boolean list248(SavedTabs227.Tab t){return t!=null&&"list".equals(t.screen)&&VideoTabHistory248.isTabId(t.id);}
    static boolean advanceD5(Activity a,Object p,String id,String title){SavedTabs227.Tab t=ownerD5(a,p);if(t==null||busyD5(a))return false;VideoTabInlineController248 c=of(a,false);boolean f=c.fullscreen;PlaylistReadyD6.arm(t,id,f);boolean ok=c.requestMode(t,id,title,0,Integer.MIN_VALUE,null,f);PlaylistReadyD6.rejected(ok,t);return ok;}
    public static void beforeClose(MultiTabs227.Host h,SavedTabs227.Tab t){TabKeepD7.close(t);PlaylistReadyD6.close(t);VideoTabInlineController248 c=of(h,false);if(c==null||t==null)return;c.cancel();c.drop248(t.id);if(t==c.active){c.leave(false);h.currentId=t.id;}}
    private void cancel(){SharedThumbnail319.cancel(host);clearInfoFade313();hideInfoLoading266();AlertDialog old=choice;choice=null;if(old!=null)old.dismiss();pending=null;if(postedRequest248!=null){MultiTabs227.MAIN.removeCallbacks(postedRequest248);postedRequest248=null;}FutureTask<Void> task=loading;loading=null;if(task!=null)cancelFetch248(task,AsyncTask.THREAD_POOL_EXECUTOR);}
    private static Throwable cause(Throwable t){while(t instanceof java.lang.reflect.InvocationTargetException&&t.getCause()!=null)t=t.getCause();if(t instanceof Error&&!(t instanceof LinkageError))throw (Error)t;return t;}
    private boolean consumeFullscreenChoice(){int c=PlaybackChoice266.consume(SystemClock.uptimeMillis());if(c==1)return false;if(c==2)return true;try{return android.preference.PreferenceManager.getDefaultSharedPreferences(owner).getBoolean("nicoid_fullscreen_tap262",false);}catch(ClassCastException ex){return false;}}
    public static boolean dispatchNotification248(Activity a,Object p){Activity old=notification248.get();try{notification248.set(a);return Dev115.seamlessReturn(p);}finally{if(old==null)notification248.remove();else notification248.set(old);}}
    private void failed(Request p,Throwable t){PlaylistReadyD6.failed(p);logFailure(t);if(pending!=p)return;if(p.returning248!=null){cancel();return;}abandonRestore248();cancel();if(live())notice("動画タブを開けませんでした","Could not open the video tab","無法開啟影片分頁");}
    private void finishInfo313(View v,int page){clearInfoFade313();View old=infoLoading266;hideInfoLoading266();if(page==1&&old instanceof InfoPending312&&((InfoPending312)old).handoff313(owner,v))infoFade313=new WeakReference<>(old);}
    private void hide(View v){if(v==null)return;if(!suppressedChrome.containsKey(v))suppressedChrome.put(v,v.getVisibility());if(v.getVisibility()!=View.GONE)v.setVisibility(View.GONE);}
    public static Button infoGlassButton35(Activity a){VideoTabInlineController248 c=of(a,false);if(c==null||!videoChromeActive(a)||c.switching||c.fullscreen||inlinePlayer(c.fragment))return null;Button b=c.infoPlay;return b!=null&&((View)b).getVisibility()==View.VISIBLE?b:null;}
    private static double linearInfo266(int c){double v=c/255.0;return v<=0.04045?v/12.92:Math.pow((v+0.055)/1.055,2.4);}
    private static void logFailure(Throwable t){if(t!=null)android.util.Log.w("nicoid-tabs",new StringBuilder("Inline page: ").append(cause(t).getClass().getSimpleName()).toString());}
    private static boolean matchesSlot310(SavedTabs227.Tab t,String item,int page){return t!=null&&item.equals(t.item)&&VideoTabPersistence248.valid(t)&&t.videoHistory248.current().page==page;}
    static SavedTabs227.Tab matchingSlot310(SavedTabs227 d,String current,String item,int page){if(item==null)return null;if(current!=null){SavedTabs227.Tab t=d.find(current);if(matchesSlot310(t,item,page))return t;}ArrayList tabs=d.tabs;for(int i=tabs.size();--i>=0;){SavedTabs227.Tab t=(SavedTabs227.Tab)tabs.get(i);if(matchesSlot310(t,item,page))return t;}return null;}
    static boolean nativeOpenD7(MultiTabs227.Host h,SavedTabs227.Tab t,String id,String title,int start){VideoTabInlineController248 c=of(h,true);if(c!=null)return c.requestMode(t,id,title,0,start,null,false);return false;}
    public static boolean open(Activity a,String id,String title,int page){VideoTabInlineController248 c=of(a,true);return c!=null&&c.route(id,title,page,0,false);}
    public static View pendingInfo312(Activity a){VideoTabInlineController248 c=of(a,false);if(c==null)return null;Request p=c.pending;if(p==null||!c.current(p))return null;View v=c.infoLoading266;return v instanceof InfoPending312&&((InfoPending312)v).visible312()?v:null;}
    private void quietPlayer248(Object p,boolean mark){if(p==null)return;Media3VideoPlayer engine=engine248(p);if(mark){WeakReference<VideoTabInlineController248> r=new WeakReference<>(this);quiet248.put(p,r);if(engine!=null)quiet248.put(engine,r);}else{quiet248.remove(p);if(engine!=null)quiet248.remove(engine);}}
    private void recordVideoOpener257(Request p){if(!p.create)return;SavedTabs227.Tab tab=p.tab;if(tab==null||TabRoutes228.foreground.get()!=owner)return;SavedTabs227 d=p.data;String id=host.currentId;if(id!=null&&id.equals(d.selected)&&d.find(id)!=null)tab.opener257=id;}
    public static void refreshInlineChrome(Activity a){if(!inlineFullscreen(a))return;View decor=a.getWindow().getDecorView();View bar=AppBarPlacement202.access$0(decor,"ActionBarContainer");View content=AppBarPlacement202.access$0(decor,"ContentFrameLayout");hideInlineChrome(a,bar,content);}
    public static void reloadPassiveReturn(Object fragment){if(!PlaybackTabReturn.isPassive(fragment))return;VideoTabInlineController248 c=of((Activity)MultiTabs227.get(fragment,"A1"),false);if(c==null||c.fragment!=fragment)return;SavedTabs227.Tab t=c.active;if(t==null)return;VideoTabHistory248.Entry e=t.videoHistory248.current();if(e!=null)c.requestSelection248(t,e);}
    private static void removeInfoLoading266(View v){if(v==null)return;try{if(v.getParent() instanceof ViewGroup)((ViewGroup)v.getParent()).removeView(v);}catch(RuntimeException ex){v.setVisibility(View.GONE);}}
    public static void restoreState248(Activity a,Bundle b){if(b==null||a.getIntent()==null)return;try{a.getIntent().removeExtra(RESTORE_VIDEO);String id=b.getString(RESTORE_VIDEO);if(VideoTabHistory248.isTabId(id))a.getIntent().putExtra(RESTORE_VIDEO,id);}catch(RuntimeException ex){logFailure(ex);}}
    public static View swipeBody(Activity a){VideoTabInlineController248 c=of(a,false);return c!=null&&c.live()&&!c.switching&&c.mountedVideo()?c.area.slot():null;}
    private static String usableTitle248(String id,Object title){if(!(title instanceof CharSequence))return "";VideoTabHistory248.Entry e=VideoTabHistory248.entry(id,title.toString(),0);if(e!=null&&!id.equals(e.title)&&!"null".equalsIgnoreCase(e.title))return e.title;return "";}
    public static boolean videoChromeActive(Activity a){VideoTabInlineController248 c=of(a,false);return c!=null&&c.active!=null&&c.content!=null&&c.active.id.equals(c.host.currentId);}
    public static boolean videoSwipe(SavedTabs227.Tab a,SavedTabs227.Tab b){return a!=null&&"video".equals(a.screen)||b!=null&&"video".equals(b.screen);}
    public void open(MultiTabs227.Host h,SavedTabs227.Tab t,VideoTabMenu248 m){if(h!=host||!live()||!m.stillValid())return;VideoTabHistory248.Entry e=m.target();request(t,e.videoId,e.title,e.page,0,m);}
    boolean splitInfoRequest265(VideoTabHistory248.Entry e,boolean full){if(e!=null&&splitInfoEntry265()==e)return requestMode(active,e.videoId,e.title,0,Math.max(0,active.position),null,full);return false;}
    public static boolean allowStart248(Object p){if(p==null)return true;if(quiet248.containsKey(p))return false;Object f=mountingQuiet248;if(f!=null){try{Object v=MultiTabs227.get(f,"a0");if(v==p||engine248(v)==p)return false;}catch(Exception|LinkageError ex){logFailure(ex);}}return true;}
    public static boolean capture(MultiTabs227.Host h){VideoTabInlineController248 c=of(h,false);if(c==null)return false;boolean hidden=TabRoutes228.foreground.get()!=h.a;if(hidden){c.unregisterBack248();c.cancel();}if(c.active==null)return VideoTabPersistence248.valid(MultiTabs227.data().find(h.currentId));c.snapshot(hidden);return true;}
    public static Object centerPlayer(Activity a,View v){if(!centerHost(a)||v==null||Build.VERSION.SDK_INT<19||!v.isAttachedToWindow())return null;Object p=inlineTouchPlayer(a);if(p==null)return null;try{return MultiTabs227.get(p,"x1")==v?p:null;}catch(Exception|LinkageError ex){return null;}}
    public static View listBody(LinearLayout list){for(int i=0;i<list.getChildCount();i++){View child=list.getChildAt(i);Object tag=child.getTag();if(!SLOT.equals(tag)&&!SPACER.equals(tag)&&!STRIP.equals(tag))return child;}return null;}
    private static boolean phoneLandscape(Object p) throws Exception{return Integer.valueOf(2).equals(MultiTabs227.get(p,"o0"))&&Boolean.FALSE.equals(MultiTabs227.get(p,"r0"));}
    public static void playerOrientation(Activity a,int orientation,Object p){if(!inlinePlayer(p)){a.setRequestedOrientation(orientation);return;}VideoTabInlineController248 c=of(a,false);if(c==null||c.fragment!=p||c.switching||!c.live())return;if(c.originalOrientation==null)c.originalOrientation=a.getRequestedOrientation();if(a.getRequestedOrientation()!=orientation)a.setRequestedOrientation(orientation);}
    private void prune248(){for(String key:parked.keySet().toArray(new String[parked.size()]))if(!valid248(parked.get(key)))drop248(key);}
    private void registerBack248(){Object[] old=platformBack248;if(Build.VERSION.SDK_INT<33||!mountedVideo()||TabRoutes228.foreground.get()!=owner)return;try{platformBack248=PredictiveBack264.registerInline312(owner,this,platformBack248);}catch(RuntimeException|LinkageError ex){logFailure(ex);}}
    static boolean relatedFromInfo279(Activity a,Object[] snapshot){if(snapshot==null||!Arrays.equals(snapshot,relatedSnapshot279(a)))return false;VideoTabInlineController248 c=(VideoTabInlineController248)snapshot[0];SavedTabs227.Tab t=(SavedTabs227.Tab)snapshot[1];VideoTabHistory248.Entry e=(VideoTabHistory248.Entry)snapshot[2];return c.request(t,e.videoId,e.title,2,0,null);}
    private void releasePlayerChrome(){detachPlayerControls();endFullscreen();if(originalOrientation==null)return;int value=originalOrientation;originalOrientation=null;if(!owner.isFinishing()&&!owner.isDestroyed()&&owner.getRequestedOrientation()!=value)owner.setRequestedOrientation(value);}
    VideoTabHistory248.Entry predictiveRoute312(){if(!live()||!mountedVideo()||switching||pending!=null||choice!=null||active==null||active.videoHistory248==null||TabRoutes228.foreground.get()!=owner)return null;return active.videoHistory248.current();}

    public static boolean explicitPlay248(Object player){WeakReference<VideoTabInlineController248> r=quiet248.get(player);if(r==null)return allowStart248(player);VideoTabInlineController248 c=r.get();if(c==null||c.pending!=null||inlineTouchPlayer(c.owner)!=c.fragment||c.fragment==null)return false;try{if(MultiTabs227.get(c.fragment,"a0")!=player)return false;PlaybackTabReturn.explicitOther(c.fragment);c.quietPlayer248(player,false);return true;}catch(Exception|LinkageError ex){logFailure(ex);return false;}}
    private boolean current(Request p){if(pending!=p||!live()||p.data!=MultiTabs227.data()||host.generation!=p.generation)return false;if(p.create){if(p.data.tabs.size()>=64||p.data.find(p.tab.id)!=null)return false;}else if(p.data.find(p.tab.id)!=p.tab)return false;return p.jump==null||p.jump.stillValid();}
    private boolean mountedVideo(){return active!=null&&selection!=null&&fragment!=null&&active.id.equals(host.currentId)&&content!=null&&area!=null&&area.slot().getParent()==host.parent&&content.isAttachedToWindow()&&area.slot().getVisibility()==View.VISIBLE;}
    static SavedTabs227.Tab ownerD5(Activity a,Object p){VideoTabInlineController248 c=of(a,false);if(c==null||!c.live()||c.fragment!=p||!c.mountedVideo()||TabRoutes228.foreground.get()!=a)return null;SavedTabs227.Tab t=c.active;if(t==null)return null;SavedTabs227 d=MultiTabs227.data();return t==d.find(d.selected)?t:null;}
    public static void legacyStart(Activity a,Intent i,Object p){if(!LIST.equals(a.getClass().getName())){a.startActivity(i);return;}VideoTabInlineController248 c=of(a,false);if(c!=null&&c.live()&&!c.switching&&c.fragment==p&&c.mountedVideo()&&TabRoutes228.foreground.get()==a&&!intent(a,i))a.startActivity(i);}
    public static boolean abortReturn248(Object p){if(!inlinePlayer(p))return false;try{VideoTabInlineController248 c=of((Activity)MultiTabs227.get(p,"A1"),false);Return248 r=c==null?null:c.acquiring248;if(r==null||r.player!=p)return false;if(r.handoff==PopupReturn244.pending)PopupReturn244.cancel(r.handoff);return true;}catch(Exception|LinkageError ex){logFailure(ex);return false;}}
    public static boolean notificationReturn248(Service service,Intent intent,Intent original){Activity a=notification248.get();if(a!=null&&PLAYER.equals(a.getClass().getName())&&a.getIntent()==original&&original!=null&&!original.hasExtra(RETURN_TOKEN)&&original.hasExtra("nicoid_notification_return_140"))return retainedReturn248(service,intent,a);return false;}
    public static void returnFinished248(PopupReturn244.Pending h,Object p){VideoTabInlineController248 c=of(h.target,false);Return248 r=c==null?null:c.acquiring248;if(r==null||r.handoff!=h||r.player!=p)return;c.acquiring248=null;if(c.live()&&c.fragment==p&&!r.prepared.getBooleanExtra("isFullScreen",false)&&r.prepared.getBooleanExtra("nicoid_portrait_restore",false)){try{playerOrientation(c.owner,7,p);}catch(RuntimeException|LinkageError ex){logFailure(ex);}}}
    public static boolean returnMatches248(Activity a,Object p){if(a==null||!LIST.equals(a.getClass().getName()))return PopupReturn244.matches(a);VideoTabInlineController248 c=of(a,false);Return248 r=c==null?null:c.acquiring248;return r!=null&&r.handoff==PopupReturn244.pending&&r.player==c.fragment&&(p==null||p==r.player)&&c.live()&&(r.handoff.owner==null||r.handoff.owner==r.player)&&(r.handoff.target==null||r.handoff.target==a)&&r.prepared.getLongExtra(RETURN_TOKEN,-1L)==r.handoff.token;}
    public static void saveState248(Activity a,Bundle b){VideoTabInlineController248 c=of(a,false);if(b==null||c==null||!c.live())return;SavedTabs227 d=MultiTabs227.data();SavedTabs227.Tab t=d.find(d.selected);if(!VideoTabPersistence248.valid(t))return;if(t==c.active&&t.id.equals(c.host.currentId)||c.active==null&&restoring248(a,t.id))b.putString(RESTORE_VIDEO,t.id);}
    private boolean openSlot(boolean replace,String id,String title,int page,int start,boolean full){SavedTabs227.Tab t=null;if(!replace){SavedTabs227 d=MultiTabs227.data();String selected=d.selected;if(mountedVideo()){t=active;if(VideoTabPersistence248.valid(t)&&d.find(selected)==t)return requestMode(t,id,title,page,start,null,full);}t=matchingSlot310(d,selected,id,page);if(t!=null&&start==0&&!full)return requestSelection248(t,t.videoHistory248.current());}return requestMode(t,id,title,page,start,null,full);}
    private boolean live(){return Build.VERSION.SDK_INT>=19&&!destroyed&&!owner.isFinishing()&&!owner.isDestroyed()&&host.videoNavigator248==this&&MultiTabs227.HOSTS.get(owner)==host&&MultiTabs227.enabled();}
    private static VideoTabInlineController248 of(MultiTabs227.Host h,boolean create){if(h==null||Build.VERSION.SDK_INT<19)return null;if(h.videoNavigator248 instanceof VideoTabInlineController248)return (VideoTabInlineController248)h.videoNavigator248;if(create&&h.videoNavigator248==null&&MultiTabs227.enabled()&&LIST.equals(h.a.getClass().getName())&&MultiTabs227.HOSTS.get(h.a)==h&&!h.a.isFinishing()&&!h.a.isDestroyed())return new VideoTabInlineController248(h);return null;}

    private void abandonRestore248() {throw new AssertionError();}
    public static boolean acceptReturn248(android.app.Activity a0,android.content.Intent a1) {throw new AssertionError();}
    public static android.view.View ambientTab37(android.app.Activity a0,android.view.View a1) {throw new AssertionError();}
    public static boolean back(android.app.Activity a0) {throw new AssertionError();}
    private boolean backPlayback248() {throw new AssertionError();}
    private void beginFullscreen() {throw new AssertionError();}
    private static android.os.Bundle decodeInfo248(e.e.a.d0 a0,java.lang.String a1,org.json.JSONObject a2) {throw new AssertionError();}
    public static void destroy(android.app.Activity a0) {throw new AssertionError();}
    private void detachPlayerControls() {throw new AssertionError();}
    private void dispatchInfo311(Request a0) {throw new AssertionError();}
    private boolean drop248(java.lang.String a0) {throw new AssertionError();}
    private void endFullscreen() {throw new AssertionError();}
    private void enterRequestedFullscreen(Request a0,java.lang.Object a1) {throw new AssertionError();}
    static boolean feedIntent257(android.app.Activity a0,android.content.Intent a1) {throw new AssertionError();}
    private boolean finishTransfer248() {throw new AssertionError();}
    public static void fitInlineChrome(android.app.Activity a0,android.view.View a1,android.view.View a2,int[] a3,int a4) {throw new AssertionError();}
    static boolean fromFeed257(e.e.a.MultiTabs227.Host a0,e.e.a.SavedTabs227.Tab a1) {throw new AssertionError();}
    public static boolean hideInlineChrome(android.app.Activity a0,android.view.View a1,android.view.View a2) {throw new AssertionError();}
    private static e.e.a.VideoTabInlineController248 infoFadeOwner313(android.app.Activity a0,android.view.View a1) {throw new AssertionError();}
    public static java.lang.Object inlinePagerFragment(android.app.Activity a0,android.view.View a1) {throw new AssertionError();}
    public static boolean inlinePlayerView(android.view.View a0) {throw new AssertionError();}
    private void install(Request a0,android.os.Bundle a1) {throw new AssertionError();}
    private boolean installReturn248(Return248 a0) throws java.lang.Exception {throw new AssertionError();}
    public static boolean intent(android.app.Activity a0,android.content.Intent a1) {throw new AssertionError();}
    private boolean leaveD7(boolean a0,boolean a1) {throw new AssertionError();}
    static void limitChromeOffsets(int[] a0,int a1,int a2,int a3,int a4,int a5,int a6,int a7) {throw new AssertionError();}
    private int livePosition248(Request a0) {throw new AssertionError();}
    private void loadInfo(final Request p) {
        final boolean signedIn=v0.e(access$5(this));
        final d0 worker=null;
        Runnable task=new Runnable(){
            long epoch314;
            @Override public void run(){
                Bundle result=null;
                Throwable error=null;
                try {
                    epoch314=SessionCookies194.generation314(access$5(VideoTabInlineController248.this));
                    if(signedIn){
                        Object session=v0.class.getMethod("h",Context.class).invoke(null,access$5(VideoTabInlineController248.this));
                        if(session==null) throw new IllegalStateException("No active session");
                        d0.class.getField("I").set(worker,session);
                    }
                    epoch314=SessionCookies194.currentGeneration314();
                    if(Thread.currentThread().isInterrupted()) return;
                    JSONObject info=GuestWatch.watch(worker,p.id);
                    if(info!=null && !Thread.currentThread().isInterrupted())result=access$26(worker,p.id,info);
                } catch(Exception | LinkageError ex){error=ex;}
                if(Thread.currentThread().isInterrupted())return;
                final Bundle answer=result;
                final Throwable failure=error;
                MultiTabs227.MAIN.post(new Runnable(){
                    @Override public void run(){
                        if(!access$20(VideoTabInlineController248.this,p)){access$21(VideoTabInlineController248.this,p);return;}
                        access$27(VideoTabInlineController248.this,null);
                        try {
                            boolean liveSignedIn=v0.e(access$5(VideoTabInlineController248.this));
                            boolean expected=signedIn;
                            if(liveSignedIn!=expected || expected && !SessionCookies194.same314(epoch314)){
                                access$21(VideoTabInlineController248.this,p);return;
                            }
                            if(answer==null){
                                if(failure==null && GuestWatch.hasFailure(worker))access$21(VideoTabInlineController248.this,p);
                                else access$25(VideoTabInlineController248.this,p,failure);
                                return;
                            }
                            p.infoVideoId=answer.getString("videoId");
                            access$24(VideoTabInlineController248.this,p,answer);
                        } catch(RuntimeException | LinkageError ex) {access$25(VideoTabInlineController248.this,p,ex);}
                    }
                });
            }
        };
        throw new AssertionError();
    }
    private void newFrame248() throws java.lang.ReflectiveOperationException {throw new AssertionError();}
    public static void onTitle248(android.app.Activity a0,java.lang.Object a1,java.lang.String a2,android.os.Bundle a3) {throw new AssertionError();}
    private void pageOp248(java.lang.Object a0,int a1) throws java.lang.Exception {throw new AssertionError();}
    private boolean parkD7(boolean a0) throws java.lang.Exception {throw new AssertionError();}
    private android.view.View pendingAnchor313() {throw new AssertionError();}
    private static android.app.Activity relatedListHost279(android.app.Activity a0) {throw new AssertionError();}
    static java.lang.Object[] relatedSnapshot279(android.app.Activity a0) {throw new AssertionError();}
    private void removeFragment() throws java.lang.Exception {throw new AssertionError();}
    private void restoreList() {throw new AssertionError();}
    static boolean restoring248(android.app.Activity a0,java.lang.String a1) {throw new AssertionError();}
    public static boolean resume(e.e.a.MultiTabs227.Host a0) {throw new AssertionError();}
    static boolean resumeFeed257(e.e.a.MultiTabs227.Host a0,e.e.a.VideoTabInlineController248 a1) {throw new AssertionError();}
    private boolean resumeReturn248() {throw new AssertionError();}
    private static boolean retainedReturn248(android.app.Service a0,android.content.Intent a1,android.app.Activity a2) {throw new AssertionError();}
    public static void returnCancelled248(android.app.Activity a0,e.e.a.PopupReturn244.Pending a1) {throw new AssertionError();}
    private Parked reusable248(Request a0) {throw new AssertionError();}
    public static boolean select(e.e.a.MultiTabs227.Host a0,java.lang.String a1) {throw new AssertionError();}
    private void show248(Parked a0) throws java.lang.Exception {throw new AssertionError();}
    private static android.view.View showInfoLoading266(android.app.Activity a0) {throw new AssertionError();}
    private void showLoading311() {throw new AssertionError();}
    private void snapshot(boolean a0) {throw new AssertionError();}
    public static void startFromContext(android.content.Context a0,android.content.Intent a1) {throw new AssertionError();}
    public static android.content.Intent startup248(android.app.Activity a0,e.e.a.SavedTabs227.Tab a1,e.e.a.SavedTabs227 a2) {throw new AssertionError();}
    public static boolean swipeBinding(e.e.a.MultiTabs227.Host a0,e.e.a.SavedTabs227.Tab a1,int a2,e.e.a.SavedTabs227.Tab a3) {throw new AssertionError();}
    public static java.lang.Object switchPlayer248(android.app.Activity a0) {throw new AssertionError();}
    private boolean tablet() {throw new AssertionError();}
    public static boolean thumbnailOwner319(android.app.Activity a0,java.lang.Object a1,java.lang.String a2,int a3,android.view.View a4) {throw new AssertionError();}
    private static java.lang.String titleFor248(Request a0,android.os.Bundle a1) {throw new AssertionError();}
    public static boolean transferred248(android.app.Activity a0,java.lang.Object a1) {throw new AssertionError();}
    private static boolean uniqueReturnHost248(android.app.Activity a0,android.app.Activity a1) {throw new AssertionError();}
    public static boolean updateInlineViewport(java.lang.Object a0) {throw new AssertionError();}
    private void updateVideoTitle() {throw new AssertionError();}
    private boolean valid248(Parked a0) {throw new AssertionError();}
    public java.lang.Object activeToken(android.widget.TextView a0) {throw new AssertionError();}
    public void open(java.lang.Object a0,java.lang.String a1,java.lang.String a2,boolean a3,boolean a4) {throw new AssertionError();}
     android.widget.TextView predictiveLabel312(e.e.a.VideoTabHistory248.Entry a0,android.widget.TextView a1) {throw new AssertionError();}
     void quietD7(java.lang.Object a0) {throw new AssertionError();}
     e.e.a.VideoTabHistory248.Entry splitInfoEntry265() {throw new AssertionError();}
}
