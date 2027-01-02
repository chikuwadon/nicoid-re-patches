package e.e.a;
import android.app.Activity;
import android.widget.FrameLayout;
import java.lang.ref.WeakReference;
import java.util.WeakHashMap;
import com.sauzask.nicoid.NicoidVideoFragment;
import com.devbrackets.android.exomedia.ui.widget.VideoView;
import com.devbrackets.android.exomedia.listener.OnPreparedListener;

/** Current retained weak references and read-only state predicates; proof-only, not a runtime donor. */
public final class TabKeepD7 {
    private TabKeepD7() {}
    static <T> WeakReference<T> w(T x) { return new WeakReference<T>(x); }
    static class Held {
        WeakReference<VideoTabInlineController248> ctl;
        WeakReference<Activity> a;
        WeakReference<VideoTabInlineController248.Parked> parked;
        WeakReference<SavedTabs227.Tab> tab;
        WeakReference<NicoidVideoFragment> page;
        WeakReference<VideoView> captured;
        WeakReference<NicoidVideoFragment> fresh=w(null);
        WeakReference<OnPreparedListener> early=w(null),once=w(null);
        boolean failed,heldStop,inside,pendingFailed,replayingStop;
        WeakReference<Object> registered=w(null),pendingReg=w(null),errorReg=w(null),pendingErrorReg=w(null);
        Held(VideoTabInlineController248 c,Activity activity,VideoTabInlineController248.Parked p) {
            ctl=w(c); a=w(activity); parked=w(p); tab=w(p.tab); page=w((NicoidVideoFragment)p.page);
            captured=w(((NicoidVideoFragment)p.page).a0);
        }
    }
    static Held h;
    static final WeakHashMap<Object,Boolean> retired=new WeakHashMap<>();
    static final WeakHashMap<Activity,Boolean> visible=new WeakHashMap<>();
    static boolean live(Held x) {
        if(x==null||x!=h||x.a.get()==null||x.a.get().isDestroyed()||x.a.get().isFinishing()
            ||x.parked.get()==null||x.page.get()==null||x.ctl.get()==null)return false;
        SavedTabs227.Tab tab=x.tab.get();
        return tab!=null&&MultiTabs227.data().find(tab.id)==tab;
    }
    public static SavedTabs227.Tab owner(Object page) {
        Held x=h;
        return live(x)&&page!=null&&x.page.get()==page?x.tab.get():null;
    }
    public static Object page(){Held x=h;return live(x)?x.page.get():null;}
    public static FrameLayout frame(Object page){return owner(page)==null?null:h.parked.get().frame;}
    static boolean warm(VideoTabInlineController248.Parked p){return live(h)&&h.parked.get()==p;}
    static boolean validEngine(VideoTabInlineController248.Parked p,Media3VideoPlayer e){return warm(p)&&e!=null&&!e.releasedD7()&&(p.engine==e||p.engine==null);}
    static boolean canParkAnother(VideoTabInlineController248 c){return !live(h)||h.ctl.get()!=c;}
    public static boolean retired(Object page){return page!=null&&retired.containsKey(page);}
    public static boolean retainLifecycle(NicoidVideoFragment page) {
        Held x=h;
        if(!live(x)||x.replayingStop||x.page.get()!=page)return false;
        Activity a=x.a.get(),f=(Activity)TabRoutes228.foreground.get();
        if(a==null||a.isChangingConfigurations())return false;
        if((f!=null&&f!=a&&f.getTaskId()==a.getTaskId()&&!f.isFinishing())||x.inside){x.heldStop=true;return true;}
        return false;
    }



    static void inside(Activity a){Held x=h;if(live(x)&&x.a.get()==a)x.inside=true;}

    public static void settings(android.content.Context c){if(h!=null&&c!=null&&!TabKeepPrefD7.enabled(c))release(true);}
    public static void refreshEntry(Object page){if(owner(page)!=null){VideoTabInlineController248.Parked p=h.parked.get();p.entry=p.tab.videoHistory248.current();}}
    static void registered(NicoidVideoFragment p,Object listener){Held x=h;if(!live(x))return;
        if(x.page.get()==p){x.once.clear();x.failed=false;x.registered=w(listener);}
        if(x.fresh.get()==p){x.early.clear();x.pendingFailed=false;x.pendingReg=w(listener);}
    }
    static void errorRegistered(NicoidVideoFragment p,Object listener){Held x=h;if(!live(x))return;if(x.page.get()==p)x.errorReg=w(listener);if(x.fresh.get()==p)x.pendingErrorReg=w(listener);}

    static String evict(java.util.LinkedHashMap rows,String id){Held x=h;if(live(x)&&id.equals(x.tab.get().id)){for(Object k:rows.keySet())if(!id.equals(k))return(String)k;return null;}return id;}
    // Existing release state machine remains at the approved runtime owner.
    static void release(boolean stop){Held x=h;if(x==null)return;h=null;NicoidVideoFragment page=x.page.get(),fresh=x.fresh.get();if(fresh!=null){retired.put(fresh,true);if(x.ctl.get()!=null)x.ctl.get().sealD7(fresh.a0,null);}if(page!=null){retired.put(page,true);VideoTabInlineController248 ctl=x.ctl.get();if(stop&&ctl!=null&&page.a0!=null)ctl.quietD7(page.a0);}}

    static void close(SavedTabs227.Tab tab){if(h!=null&&h.tab.get()==tab)release(true);}
    static void destroy(Activity a){visible.remove(a);if(h!=null&&h.a.get()==a)release(true);}
    static void ended(VideoTabInlineController248.Parked p){if(h!=null&&h.parked.get()==p)release(true);}
    static void resumed(Activity a){Held x=h;if(!live(x))return;x.inside=false;visible.put(a,true);}
    static void started(Activity a){visible.put(a,true);}
    static void shown(VideoTabInlineController248.Parked p){retired.remove(p.page);Held x=h;if(x==null||x.parked.get()!=p)return;if(x.fresh.get()!=null)retired.put(x.fresh.get(),true);h=null;retired.remove(p.page);p.frame.invalidate();}
    public static void replace(Object o){Held x=h;if(x==null)return;NicoidVideoFragment old=x.page.get(),fresh=x.fresh.get();if(o!=null&&(old!=null&&(o==old||o==old.a0)||fresh!=null&&(o==fresh||o==fresh.a0)))return;release(true);}
    public static boolean stage(Object old,Object next){if(owner(old)==null||!(next instanceof NicoidVideoFragment)||next==old||h.fresh.get()!=null)return false;h.fresh=w((NicoidVideoFragment)next);h.pendingReg=w(null);h.pendingErrorReg=w(null);h.pendingFailed=false;h.early=w(null);retired.remove(next);return true;}
    static void stopped(Activity a){visible.remove(a);Held x=h;if(live(x)&&x.heldStop&&visible.isEmpty()){x.heldStop=false;x.inside=false;NicoidVideoFragment p=x.page.get();if(p!=null){x.replayingStop=true;try{p.a0();}finally{x.replayingStop=false;}}}}
    static boolean park(VideoTabInlineController248 c,Activity a,VideoTabInlineController248.Parked p,Object owner,boolean live){if(!live||!(p.page instanceof NicoidVideoFragment)||owner==null||a==null||TabRoutes228.foreground.get()!=a||!TabKeepPrefD7.enabled(a)||!VideoTabInlineController248.allowStart248(owner)||p.tab==null||MultiTabs227.data().find(p.tab.id)!=p.tab)return false;if(h!=null&&h.page.get()!=p.page)return false;h=new Held(c,a,p);retired.remove(p.page);return true;}
    static boolean error(NicoidVideoFragment p,Object listener){if(retired.containsKey(p))return false;Held x=h;if(!live(x))return true;if(x.page.get()==p){if(x.errorReg.get()!=null&&x.errorReg.get()!=listener)return false;x.once.clear();x.failed=true;}if(x.fresh.get()==p){if(x.pendingErrorReg.get()!=null&&x.pendingErrorReg.get()!=listener)return false;x.early.clear();x.pendingFailed=true;}return true;}
    static int ready(NicoidVideoFragment p,Object listener){if(retired.containsKey(p))return -1;Held x=h;if(!live(x))return 0;if(x.fresh.get()==p){if(!x.pendingFailed&&(x.pendingReg.get()==null||x.pendingReg.get()==listener)&&listener instanceof OnPreparedListener)x.early=w((OnPreparedListener)listener);return -1;}if(x.page.get()!=p)return 0;if(x.failed||x.once.get()==listener||x.registered.get()!=null&&x.registered.get()!=listener)return -1;if(listener instanceof OnPreparedListener)x.once=w((OnPreparedListener)listener);return 0;}
    public static void abort(Object old,Object next){Held x=h;if(x==null||x.page.get()!=old||x.fresh.get()!=next)return;NicoidVideoFragment fresh=x.fresh.get();x.fresh.clear();x.early.clear();retired.put(next,true);if(fresh==null||fresh.a0==null||x.ctl.get()==null)return;VideoTabInlineController248 ctl=x.ctl.get();VideoTabInlineController248.Parked p=x.parked.get();boolean moved=p!=null&&p.frame!=null&&fresh.x1!=null&&fresh.x1.getParent()==p.frame;if(moved){p.page=fresh;p.entry=null;p.engine=null;ctl.movedD7(old,fresh);}release(true);ctl.quietD7(fresh.a0);if(moved)ctl.dropFailedD7(p.tab.id);}
    public static boolean rebind(Object old,Object next,Object engine){Held x=h;if(owner(old)==null||x.fresh.get()!=next||!(next instanceof NicoidVideoFragment))return false;NicoidVideoFragment p=(NicoidVideoFragment)next;VideoTabInlineController248.Parked parked=x.parked.get();if(engine==null)engine=VideoTabInlineController248.engineD7(p.a0);parked.page=p;parked.engine=engine;parked.entry=parked.tab.videoHistory248.current();VideoView captured=x.captured.get();VideoTabInlineController248 ctl=x.ctl.get();ctl.sealD7(captured,p.a0);if(old instanceof NicoidVideoFragment)ctl.sealD7(((NicoidVideoFragment)old).a0,p.a0);x.captured=w(p.a0);ctl.movedD7(old,p);retired.put(old,true);retired.remove(p);x.page=w(p);x.fresh.clear();x.once.clear();x.registered=x.pendingReg;x.errorReg=x.pendingErrorReg;x.failed=x.pendingFailed;x.pendingReg=w(null);x.pendingErrorReg=w(null);OnPreparedListener listener=x.early.get();x.early.clear();if(listener!=null)listener.onPrepared();return true;}
}
