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
/** Current popup retention and handoff transitions; approved runtime unchanged. */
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
    // Current approved popup entry and cancellation.
    public static boolean start(Service service) {
        if(pending!=null)return pending.service==service;
        try{
            Pending p=new Pending(service);
            if(p.video==null||((Number)MiniSession225.call(p.video,"getDuration",new Class<?>[0])).longValue()<=0)return false;
            p.token=++serial;pending=p;
            Class.forName("com.sauzask.nicoid.NicoidVideoFragment").getField("V1").set(null,p.model);
            String id=HistoryRules.id(String.valueOf(Playback214.get(service,"f")));
            if(id==null||!id.matches("(?:sm|nm|so|ss)?[0-9]+"))throw new IllegalArgumentException("Invalid retained video identifier");
            Intent i=new Intent(Intent.ACTION_VIEW,android.net.Uri.parse(new StringBuilder("https://www.nicovideo.jp/watch/").append(id).toString())).setClassName(service,"com.sauzask.nicoid.NicoidVideoActivity").addFlags(0x10050000).putExtra("intentselect",true).putExtra("nicoid_portrait_restore",true).putExtra(TOKEN,p.token);
            Object info=service.getClass().getField("s0").get(null);Object loader=Playback214.get(service,"z");
            if(loader!=null&&Playback214.get(loader,"m") instanceof android.os.Bundle)info=new android.os.Bundle((android.os.Bundle)Playback214.get(loader,"m"));
            if(info instanceof android.os.Bundle)i.putExtra("infodata",(android.os.Bundle)info);
            try{
                Object rows=Playback214.get(service,"O");
                if(rows instanceof java.util.ArrayList&&!((java.util.ArrayList<?>)rows).isEmpty()){
                    int position=((Number)Playback214.get(service,"P")).intValue();
                    Class<?> clazz=Class.forName("e.e.a.v0");Class<?> intent=Intent.class,array=java.util.ArrayList.class,integer=Integer.TYPE,bool=Boolean.TYPE;
                    clazz.getMethod("a",new Class<?>[]{intent,array,integer,bool}).invoke(null,i,rows,position,false);
                    i.putExtra("playlistposition",position).putExtra("isContinuousPlay",service.getClass().getField("j0").getBoolean(null));
                }
            }catch(Exception e){android.util.Log.w("nicoid-mini","Cannot preserve native return queue",e);}
            TabPlayback110.transfer(service,i,true);PopupFullscreen204.prepare(i);AppResume253.prepareReturn(service,i);PlaybackNavigation114.launch(service,i);
            p.timeout=()->cancel(p);MAIN.postDelayed(p.timeout,30000);return true;
        }catch(Exception e){if(pending!=null)cancel(pending);android.util.Log.w("nicoid-mini","Cannot return retained popup",e);return false;}
    }
    static void cancel(Pending p){
        if(pending!=p)return;
        pending=null;p.cancelled252=true;
        if(p.timeout!=null)MAIN.removeCallbacks(p.timeout);
        if(p.loader!=null)try{RETAINED_LOADERS.remove(p.loader);MultiTabs227.set(p.loader,"k",p.loaderListener);}catch(Exception e){android.util.Log.w("nicoid-mini","Cannot restore metadata owner",e);}
        if(p.adopted)try{
            View video=p.video;
            if(p.nativeSurface){
                Media3VideoPlayer player=Dev139.player(video);
                if(player!=null&&player==p.transferred252)((com.devbrackets.android.exomedia.ui.widget.VideoView)video).release();
            }else{
                if(video.getParent() instanceof ViewGroup)((ViewGroup)p.video.getParent()).removeView(p.video);
                if(p.empty!=null&&p.normalParent!=null&&p.empty.getParent()==null)p.normalParent.addView(p.empty,Math.min(p.normalIndex,p.normalParent.getChildCount()),p.normalParams);
                if(p.owner!=null)MultiTabs227.set(p.owner,"a0",p.empty);
                String[] sized={"setOnVideoSizedChangedListener","i","OnVideoSizeChangedListener"},completion={"setOnCompletionListener","j","OnCompletionListener"},error={"setOnErrorListener","k","OnErrorListener"},buffer={"setOnBufferUpdateListener","l","OnBufferUpdateListener"},prepared={"setOnPreparedListener","n","OnPreparedListener"};
                String[][] listeners={sized,completion,error,buffer,prepared};
                for(int i=0;i<5;i++){
                    String[] spec=listeners[i];Class<?> type=Class.forName(new StringBuilder("com.devbrackets.android.exomedia.listener.").append(spec[2]).toString());
                    p.video.getClass().getMethod(spec[0],type).invoke(p.video,new Object[1]);
                }
            }
        }catch(Exception e){android.util.Log.w("nicoid-mini","Cannot fully undo popup handover",e);}
        if(p.target!=null&&!p.target.isFinishing())VideoTabInlineController248.returnCancelled248(p.target,p);
        if(p.nativeSurface)finishNativeCancel252(p);
        else{
            DirectBackground235.State s=DirectBackground235.active;
            if(s!=null&&s.service==p.service){
                s.restoring=false;
                if(p.adopted)s.close(true);
                else {Activity a=(Activity)s.foreground.get();if(a!=null)try{if(!PlaybackBar221.player(a))s.attach(a);}catch(Exception ignored){}}
            }
        }
        ModernDebug.record("Retained popup return cancelled");
    }
    private static void finishNativeCancel252(Pending p){if(!p.adopted||pending!=null||serial!=p.token)return;Service service=p.service;if(!(service instanceof com.sauzask.nicoid.NicoidPopupViewService))return;com.sauzask.nicoid.NicoidPopupViewService s=(com.sauzask.nicoid.NicoidPopupViewService)service;com.devbrackets.android.exomedia.ui.widget.VideoView v=s.e;if(v==null||v!=p.empty)return;try{Media3VideoPlayer player=Dev139.player(v);if(player==null||player!=p.standIn252||player.hasPlaybackSession())return;DirectBackground235.State st=DirectBackground235.active;if(st!=null&&st.service==s){if(st!=p.background252)return;st.restoring=false;st.close(true);return;}PopupSwitch216.serviceClosed118(s);}catch(Exception e){android.util.Log.w("nicoid-mini","Cannot finish interrupted native popup return",e);return;}try{((Service)s).stopForeground(true); }catch(RuntimeException ignored){}try{((Service)s).stopSelf();}catch(RuntimeException e){android.util.Log.w("nicoid-mini","Cannot finish interrupted native popup return",e);}}

    private static boolean adoptNativeSurface(Pending p,Object owner){
        View oldView=p.video,empty=p.empty;
        if(!(oldView instanceof com.devbrackets.android.exomedia.ui.widget.VideoView)||!(empty instanceof com.devbrackets.android.exomedia.ui.widget.VideoView))return false;
        com.devbrackets.android.exomedia.ui.widget.VideoView from=(com.devbrackets.android.exomedia.ui.widget.VideoView)oldView,to=(com.devbrackets.android.exomedia.ui.widget.VideoView)empty;
        if(!(from.videoViewImpl instanceof android.view.TextureView)||!(to.videoViewImpl instanceof android.view.SurfaceView))return false;
        Object o=Dev139.delegate(from);if(!(o instanceof com.devbrackets.android.exomedia.core.video.exo.ExoVideoDelegate))return false;
        com.devbrackets.android.exomedia.core.video.exo.ExoVideoDelegate first=(com.devbrackets.android.exomedia.core.video.exo.ExoVideoDelegate)o;
        o=Dev139.delegate(to);if(!(o instanceof com.devbrackets.android.exomedia.core.video.exo.ExoVideoDelegate))return false;
        com.devbrackets.android.exomedia.core.video.exo.ExoVideoDelegate second=(com.devbrackets.android.exomedia.core.video.exo.ExoVideoDelegate)o;
        Media3VideoPlayer source=first.media3Player,target=second.media3Player;
        if(source==null||!source.canMoveTo(target))return false;
        com.sauzask.nicoid.NicoidVideoFragment f=(com.sauzask.nicoid.NicoidVideoFragment)owner;
        f.k0=0;to.videoUri=source.currentUri();p.transferred252=source;p.standIn252=target;p.background252=DirectBackground235.active;
        first.media3Player=target;second.media3Player=source;p.empty=from;p.video=to;p.owner=f;p.nativeSurface=true;p.adopted=true;
        source.moveToNormalView(target);VideoTabInlineController248.adoptedEngine248(source);((View)to).setKeepScreenOn(source.isPlaying());
        android.util.Log.i("nicoid-return","Playback engine transferred to foreground SurfaceView");return true;
    }
    public static boolean adopt(Object owner){
        Pending p=pending;if(p==null)return false;
        try {
            Activity a=(Activity)Playback214.get(owner,"A1");
            if(!VideoTabInlineController248.returnMatches248(a,owner))return false;
            if(p.adopted)return p.owner==owner;
            if(!HistoryRules.same(String.valueOf(Playback214.get(owner,"b0")),String.valueOf(Playback214.get(p.service,"f"))))return false;
            p.empty=(View)Playback214.get(owner,"a0");CommentSafety110.stop((View)Playback214.get(p.service,"a"));
            if(!(p.empty.getParent() instanceof ViewGroup))throw new IllegalStateException("Normal video parent unavailable");
            ViewGroup parent=(ViewGroup)p.empty.getParent();
            if(adoptNativeSurface(p,owner))return true;
            int index=parent.indexOfChild(p.empty);ViewGroup.LayoutParams params=p.empty.getLayoutParams();
            p.normalParent=parent;p.normalIndex=index;p.normalParams=params;
            DirectBackground235.State s=DirectBackground235.active;
            android.view.TextureView texture=MiniSession225.texture(p.video);
            if(s!=null&&s.service==p.service&&s.keeper!=null){p.keeper=s.keeper;s.keeper=null;}
            else if(texture!=null)p.keeper=new MiniSession225.SurfaceKeeper(texture);
            View vv=p.video;Class<?> bool=Boolean.TYPE;MiniSession225.call(vv,"setReleaseOnDetachFromWindow",new Class<?>[]{bool},false);
            if(s!=null&&s.service==p.service)s.detach();
            if(p.video.getParent() instanceof ViewGroup)((ViewGroup)p.video.getParent()).removeView(p.video);
            parent.removeView(p.empty);p.video.setId(p.empty.getId());parent.addView(p.video,index,params);
            MultiTabs227.set(owner,"a0",p.video);MultiTabs227.set(owner,"k0",0);p.owner=owner;p.adopted=true;
            ModernDebug.record("Existing popup decoder handed to normal view");return true;
        } catch(Exception e) {android.util.Log.w("nicoid-mini","Cannot hand over popup decoder",e);cancel(p);return false;}
    }
    public static void ready(Object owner){
        Pending p=pending;if(p==null||!p.adopted||p.owner!=owner||p.finishing)return;
        p.finishing=true;
        MAIN.post(()->{
            if(pending!=p)return;
            try {
                Class<?> cls=Class.forName("com.sauzask.nicoid.NicoidVideoFragment$n");
                Class<?> ownerClass=owner.getClass();java.lang.reflect.Constructor<?> ctor=cls.getDeclaredConstructor(ownerClass);ctor.setAccessible(true);
                Object listener=ctor.newInstance(owner);
                java.lang.reflect.Method method=cls.getMethod("onPrepared");
                Media3PlaybackHandoff.bindReturnedView(p,method,listener,new Object[0]);
                if(pending!=p)return;
                if(p.nativeSurface)Dev139.player(p.video).notifyReturnedVideoSize();
                if(Math.abs(((Number)MiniSession225.call(p.video,"getPlaybackSpeed",new Class<?>[0])).floatValue()-p.speed)>.001f){View vv=p.video;Class<?> fl=Float.TYPE;MiniSession225.call(vv,"setPlaybackSpeed",new Class<?>[]{fl},p.speed);}
                if(pending!=p)return;
                DirectBackground235.State s=DirectBackground235.active;
                if(s!=null&&s.service==p.service){DirectBackground235.active=null;s.detach();s.restoreControls();if(s.keeper!=null)s.keeper.close();s.video=null;s.closing=true;}
                if(p.loader!=null)MultiTabs227.set(p.service,"z",null);
                MultiTabs227.set(p.service,"e",p.empty);
                if(!p.nativeSurface)p.service.getClass().getField("k0").set(null,null);
                pending=null;VideoTabInlineController248.returnFinished248(p,owner);MAIN.removeCallbacks(p.timeout);
                if(p.keeper!=null)p.keeper.restore(p.video);
                View vv=p.video;Class<?> bool=Boolean.TYPE;MiniSession225.call(vv,"setReleaseOnDetachFromWindow",new Class<?>[]{bool},true);
                MiniCompletion.restoreReturned(p.video,owner);
                if(!p.playing){
                    Object player=MediaSessionHandoff.playback(p.video);
                    if(player instanceof Media3VideoPlayer)((Media3VideoPlayer)player).pauseForHandoff();
                    else MiniSession225.call(p.video,"pause",new Class<?>[0]);
                }
                PlaybackTransfer221.portrait(owner);LandscapeDivider.popupReturned(p.video);
                Service service=p.service;if(p.nativeSurface)service.stopForeground(1);service.stopSelf();
                ModernDebug.record("Retained popup return completed without media reload");
            }catch(Exception e){
                android.util.Log.w("nicoid-mini","Cannot finish retained popup return",e);
                Pending current=pending;
                if(current==p)cancel(p);else if(current==null&&!p.cancelled252){try{p.service.stopSelf();}catch(RuntimeException failure){android.util.Log.w("nicoid-mini","Cannot stop service after retained popup return",failure);}}
            }
        });
    }
    public static void created(Object owner){Pending p=pending;if(p==null)return;try{Activity a=(Activity)Playback214.get(owner,"A1");if(!VideoTabInlineController248.returnMatches248(a,owner))return;p.target=a;deliverMetadata(p,owner);if(!p.adopted){Class<?> cls=owner.getClass();Class<?> arg=String.class;cls.getMethod("b",new Class<?>[]{arg}).invoke(owner,new Object[1]);}}catch(Exception e){android.util.Log.w("nicoid-mini","Retained popup view initialization failed",e);cancel(p);}}
    static void deliverMetadata(Pending p,Object owner)throws Exception{if(p.metadataDelivered||p.loader==null)return;Object data=Playback214.get(p.loader,"m");if(!(data instanceof android.os.Bundle)||((android.os.Bundle)data).isEmpty())throw new IllegalStateException("Retained metadata is unavailable");android.os.Bundle copy=new android.os.Bundle((android.os.Bundle)data);Class<?> cls=owner.getClass();Class<?> arg=android.os.Bundle.class;cls.getMethod("a",new Class<?>[]{arg}).invoke(owner,new Object[]{copy});p.metadataDelivered=true;ModernDebug.record("Retained metadata delivered to normal information panels");}
}
