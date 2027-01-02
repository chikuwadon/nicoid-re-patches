package e.e.a;
import android.content.Context;
import android.content.SharedPreferences;
import android.os.SystemClock;
import android.preference.PreferenceManager;
import android.view.Display;
import android.view.TextureView;
import android.view.View;
import java.util.WeakHashMap;
import java.util.concurrent.locks.LockSupport;

/** Current comment clock/configuration. Exact source proof; approved runtime retained. */
public final class CommentMotion {
    private static final WeakHashMap<Object,CommentMotionRules> states=new WeakHashMap<>();
    public CommentMotion(){}
    private static synchronized CommentMotionRules state(Object view){
        CommentMotionRules s=states.get(view);
        if(s==null){s=new CommentMotionRules();states.put(view,s);}
        return s;
    }
    public static void frame(Object view){
        long nanos=SystemClock.elapsedRealtimeNanos(), millis=nanos/1000000L;
        CommentClock.Sample sample=CommentClock.capture(view,millis);
        int position=sample.position; float rate=sample.rate; boolean playing=sample.playing;
        CommentRate221.pulse(view,millis,playing);
        state(view).frameNanos(nanos,position,rate,playing,CommentSpeed221.enabled(view));
    }
    public static float position(Object view){return state(view).position();}
    public static float relativePosition(Object view){return state(view).relativePosition();}
    public static double relativePositionPrecise(Object view){return state(view).relativePositionPrecise();}
    public static long generation(Object view){return state(view).generation();}
    static boolean synchronizedSpeed(Object view){return state(view).synchronizedSpeed();}
    public static float start(Object view,Object comment,float timestamp){return state(view).start(comment,timestamp);}
    static int configuredFps(SharedPreferences prefs){return configuredFps(prefs,"comment_fps");}
    static int configuredFps(SharedPreferences prefs,String key){
        try{
            String value=prefs.getString(key,"60");
            if("0".equals(value))return 0;
            return Math.max(Math.min(Integer.parseInt(value),120),1);
        }catch(Exception e){return 60;}
    }
    private static int legacyRate(View v){
        try{Display d=v.getDisplay();if(d!=null){int hz=Math.round(d.getRefreshRate());if(hz>=1&&hz<=1000)return hz;}}
        catch(Exception e){}return 60;
    }
    public static int surfaceFps(Object view){
        try{
            View v=(View)view;Context c=v.getContext();SharedPreferences prefs=PreferenceManager.getDefaultSharedPreferences(c);
            int fps=configuredFps(prefs);
            if(c.getClass().getName().contains("ChormecastSenderService")&&prefs.getBoolean("comment_cast_min",true))
                fps=fps==0?30:Math.min(fps,30);
            return fps;
        }catch(Exception e){return 60;}
    }
    public static int fps(Object view){
        try{
            View v=(View)view;int fps=surfaceFps(v);CommentDisplay.request(v,fps);
            if(fps==0&&!(v instanceof TextureView))fps=legacyRate(v);
            return fps;
        }catch(Exception e){return 60;}
    }
    public static void requestSurfaceRate(Object view,int fps){
        try{CommentDisplay.request((View)view,fps);}catch(Exception e){}
    }
    public static boolean adaptiveSurface(Object view){return surfaceFps(view)==0;}
    public static long nowQ16(){long nanos=SystemClock.elapsedRealtimeNanos();return ((nanos/1000000L)<<16)+((nanos%1000000L)*65536L/1000000L);}
    public static void sleepQ16(long interval)throws InterruptedException{
        if(Thread.interrupted())throw new InterruptedException();if(interval<=0)return;
        long nanos=(interval>>16)*1000000L+((interval&0xffffL)*1000000L>>16);
        long deadline=System.nanoTime()+nanos;
        while(nanos>0){LockSupport.parkNanos(nanos);if(Thread.interrupted())throw new InterruptedException();nanos=deadline-System.nanoTime();}
    }
    public static long period(Object view){
        int fps=fps(view);if(fps==0)fps=legacyRate((View)view);return (1000L<<16)/fps;
    }
    public static long surfacePeriod(Object view){return surfacePeriodFor(view,surfaceFps(view));}
    public static long surfacePeriodFor(Object view,int fps){
        if(fps==0){
            try{
                Display d=((View)view).getDisplay();
                if(d!=null){float hz=d.getRefreshRate();if(hz>=1f&&hz<=1000f)return Math.round(65536000.0/(double)hz);}
            }catch(Exception e){}
            return 1092266L;
        }
        return (1000L<<16)/fps;
    }
}
