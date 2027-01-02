package e.e.a;
import android.app.Activity;
import android.app.Service;
import android.view.View;
import android.view.ViewGroup;
import android.content.Context;
import android.content.Intent;
import android.os.Handler;
import android.os.Looper;
import java.util.Set;
import java.util.Collections;
import java.util.WeakHashMap;
/** Current popup retention predicates; handoff transitions remain at the approved owner. */
public final class PopupReturn244 {
    static final class Pending {
        Service service;
        View video,empty;
        Object model,owner,loader,loaderListener;
        Activity target;
        ViewGroup normalParent;
        ViewGroup.LayoutParams normalParams;
        int normalIndex;
        float speed;
        long token;
        boolean playing,adopted,finishing,metadataDelivered,nativeSurface,cancelled252;
        Runnable timeout;
        MiniSession225.SurfaceKeeper keeper;
        DirectBackground235.State background252;
        Media3VideoPlayer standIn252,transferred252;
        Pending(Service s)throws Exception {
            service=s;video=(View)Playback214.get(s,"e");
            model=s.getClass().getField("k0").get(null);
            playing=Boolean.TRUE.equals(MiniSession225.call(video,"isPlaying",new Class<?>[0]));
            speed=1f;
            try{speed=((Number)MiniSession225.call(video,"getPlaybackSpeed",new Class<?>[0])).floatValue();}catch(Exception ignored){}
            if(Float.isNaN(speed)||Float.isInfinite(speed)||speed<=0)speed=1f;
        }
    }

    static final Set<Object> RETAINED_LOADERS=Collections.newSetFromMap(new WeakHashMap<Object,Boolean>());
    static final String TOKEN="nicoid_popup_return_244";
    static Pending pending;
    static long serial;
    static final Handler MAIN=new Handler(Looper.getMainLooper());
    public PopupReturn244(){}
    public static boolean retainedLoader(Object loader){return RETAINED_LOADERS.contains(loader);}
    public static boolean restore(Object service){return service instanceof Service&&start((Service)service);}
    public static Object keep(Object fallback){return pending==null?fallback:pending.model;}
    static boolean matches(Activity a){
        if(pending==null||a==null)return false;
        if(VideoTabInlineController248.centerHost(a))return VideoTabInlineController248.returnMatches248(a,null);
        return a.getIntent().getLongExtra(TOKEN,-1)==pending.token;
    }
    public static boolean retaining(Context c,Intent i){return c instanceof Activity&&matches((Activity)c)&&i!=null&&i.getComponent()!=null&&i.getComponent().getClassName().equals("com.sauzask.nicoid.NicoidPopupViewService");}
    public static boolean reuseLoader(Object owner){
        if(PlaybackTabReturn.install(owner))return true;
        Pending p=pending;if(p==null)return false;
        try{Activity a=(Activity)Playback214.get(owner,"A1");
            if(!VideoTabInlineController248.returnMatches248(a,owner)||!HistoryRules.same(String.valueOf(Playback214.get(owner,"b0")),String.valueOf(Playback214.get(p.service,"f"))))return false;
            Object loader=Playback214.get(p.service,"z");if(loader==null)throw new IllegalStateException("Retained metadata loader unavailable");
            p.loader=loader;RETAINED_LOADERS.add(loader);p.loaderListener=Playback214.get(loader,"k");MultiTabs227.set(loader,"k",owner);MultiTabs227.set(owner,"h1",loader);
            ModernDebug.record("Reused prepared popup metadata without starting a second HLS session");return true;
        }catch(Exception e){android.util.Log.w("nicoid-mini","Cannot reuse retained metadata",e);return false;}
    }
    // Compiler-only current entry signature.
    public static boolean start(Service service){throw new AssertionError();}
    static void cancel(Pending p){throw new AssertionError();}
    private static void finishNativeCancel252(Pending p){if(!p.adopted||pending!=null||serial!=p.token)return;Service service=p.service;if(!(service instanceof com.sauzask.nicoid.NicoidPopupViewService))return;com.sauzask.nicoid.NicoidPopupViewService s=(com.sauzask.nicoid.NicoidPopupViewService)service;com.devbrackets.android.exomedia.ui.widget.VideoView v=s.e;if(v==null||v!=p.empty)return;try{Media3VideoPlayer player=Dev139.player(v);if(player==null||player!=p.standIn252||player.hasPlaybackSession())return;DirectBackground235.State st=DirectBackground235.active;if(st!=null&&st.service==s){if(st!=p.background252)return;st.restoring=false;st.close(true);return;}PopupSwitch216.serviceClosed118(s);}catch(Exception e){android.util.Log.w("nicoid-mini","Cannot finish interrupted native popup return",e);return;}try{((Service)s).stopForeground(true); }catch(RuntimeException ignored){}try{((Service)s).stopSelf();}catch(RuntimeException e){android.util.Log.w("nicoid-mini","Cannot finish interrupted native popup return",e);}}

    public static void created(Object owner){Pending p=pending;if(p==null)return;try{Activity a=(Activity)Playback214.get(owner,"A1");if(!VideoTabInlineController248.returnMatches248(a,owner))return;p.target=a;deliverMetadata(p,owner);if(!p.adopted){Class<?> cls=owner.getClass();Class<?> arg=String.class;cls.getMethod("b",new Class<?>[]{arg}).invoke(owner,new Object[1]);}}catch(Exception e){android.util.Log.w("nicoid-mini","Retained popup view initialization failed",e);cancel(p);}}
    static void deliverMetadata(Pending p,Object owner)throws Exception{if(p.metadataDelivered||p.loader==null)return;Object data=Playback214.get(p.loader,"m");if(!(data instanceof android.os.Bundle)||((android.os.Bundle)data).isEmpty())throw new IllegalStateException("Retained metadata is unavailable");android.os.Bundle copy=new android.os.Bundle((android.os.Bundle)data);Class<?> cls=owner.getClass();Class<?> arg=android.os.Bundle.class;cls.getMethod("a",new Class<?>[]{arg}).invoke(owner,new Object[]{copy});p.metadataDelivered=true;ModernDebug.record("Retained metadata delivered to normal information panels");}
}
