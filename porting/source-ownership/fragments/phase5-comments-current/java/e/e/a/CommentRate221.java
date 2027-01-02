package e.e.a;
import android.os.Handler;
import android.os.Looper;
import android.os.Build;
import android.os.SystemClock;
import android.app.Activity;
import android.content.Context;
import android.content.ContextWrapper;
import android.view.View;
import android.view.Window;
import android.view.WindowManager;
import android.view.Display;
import android.util.Log;
import java.lang.ref.WeakReference;
import java.util.WeakHashMap;
import java.util.Map;
import java.util.Collections;
import java.util.concurrent.atomic.AtomicBoolean;
/** Current rate-hint owner; immutable existing runtime retained. */
public final class CommentRate221 implements Runnable {
    private static final Map states=Collections.synchronizedMap(new WeakHashMap<>());
    private static final WeakHashMap owners=new WeakHashMap<>();
    private static final Handler main=new Handler(Looper.getMainLooper());
    public static void pulse(Object view,long now,boolean active){CommentRate221 s=(CommentRate221)states.get(view);if(s!=null)s.beat(now,active);}
    private volatile int desired,requestGeneration;
    private volatile long lastActive,nextStart;
    private int applied,appliedGeneration,appliedMode,oldMode;
    private float appliedRate,oldRate;
    private long lastRequest;
    private final WeakReference view;
    private WeakReference window;
    private final AtomicBoolean posted;
    private CommentRate221(View v){view=new WeakReference<>(v);posted=new AtomicBoolean();}
    public static void configure(View v,int fps){synchronized(CommentRate221.class){configureLocked(v,fps);}}
    private static void configureLocked(View v,int fps){
        Map map=states;
        CommentRate221 rate=(CommentRate221)map.get(v);
        if(rate==null){rate=new CommentRate221(v);map.put(v,rate);}
        rate.setDesired(fps);
    }
    private static void log(View v,int fps){
        StringBuilder b=new StringBuilder("Refresh hint fps=");b.append(fps);
        Display d=v.getDisplay();if(d!=null){b.append(" displayHz=");b.append(d.getRefreshRate());}
        b.append(" view=");b.append(v.getWidth());b.append("x");b.append(v.getHeight());Log.i("nicoid-comments",b.toString());
    }
    private static void viewHint(View v,int fps){
        if(Build.VERSION.SDK_INT>=35){try{v.setRequestedFrameRate(fps>0?(float)fps:Float.NaN);}catch(RuntimeException|LinkageError ignored){}}
    }
    private static Window window(View v){
        if(Build.VERSION.SDK_INT>=23){
            Context c=v.getContext();int n=0;
            for(;;){if(c instanceof Activity)return ((Activity)c).getWindow();
                if(!(c instanceof ContextWrapper)||n>=12)break;
                Context b=((ContextWrapper)c).getBaseContext();if(c==b)break;c=b;n++;
            }
        }
        return null;
    }
    private void release(View v){
        if(applied<=0)return;
        applied=0;if(v!=null){viewHint(v,0);CommentDisplay.surfaceOnly(v,0);}
        WeakReference ref=window;
        if(ref==null)return;
        Window w=(Window)ref.get();if(w==null)return;
        WeakHashMap map=owners;
        if(map.get(w)!=this)return;
        map.remove(w);
        WindowManager.LayoutParams a=w.getAttributes();
        if(a.preferredDisplayModeId==appliedMode&&a.preferredRefreshRate==appliedRate){
            a.preferredDisplayModeId=oldMode;a.preferredRefreshRate=oldRate;w.setAttributes(a);
        }
    }
    private void apply(View v,int fps){
        Window w=window(v);
        boolean allow=false;
        if(fps>60&&w!=null){
            WindowManager.LayoutParams a=w.getAttributes();CommentRate221 prev=(CommentRate221)owners.get(w);
            if(prev==null){allow=a.preferredDisplayModeId==0 && a.preferredRefreshRate==0f;}
            else allow=a.preferredDisplayModeId==prev.appliedMode && a.preferredRefreshRate==prev.appliedRate;
        }
        if(!allow){release(v);viewHint(v,fps);CommentDisplay.surfaceOnly(v,fps);applied=fps;return;}
        if(w!=null){
            WeakReference ref=window;
            if(ref!=null&&ref.get()!=w)release(v);
            window=new WeakReference<>(w);
            WeakHashMap map=owners;
            CommentRate221 prev=(CommentRate221)map.get(w);
            if(prev!=this){
                if(prev!=null){oldMode=prev.oldMode;oldRate=prev.oldRate;}
                else{WindowManager.LayoutParams a=w.getAttributes();oldMode=a.preferredDisplayModeId;oldRate=a.preferredRefreshRate;}
                map.put(w,this);
            }
        }
        viewHint(v,fps);CommentDisplay.lambda$0(v,fps);
        if(w!=null){WindowManager.LayoutParams a=w.getAttributes();appliedMode=a.preferredDisplayModeId;appliedRate=a.preferredRefreshRate;}
        applied=fps;
    }
    private void setDesired(int value){desired=value;requestGeneration++;}
    private void beat(long now,boolean active){
        if(active){lastActive=now;if(now>=nextStart){AtomicBoolean p=posted;if(p.compareAndSet(false,true)&&!main.post(this))p.set(false);}}
        else lastActive=0L;
    }
    public void run(){
        View v=(View)view.get();
        try{
            long now=SystemClock.elapsedRealtime();nextStart=now+2000L;
            long active;
            if(v!=null&&(active=lastActive)>0L&&now-active<=2500L&&v.isAttachedToWindow()&&v.isShown()&&v.getWindowVisibility()==View.VISIBLE){
                int gen=requestGeneration;int fps=desired;
                if(fps>0){
                    boolean applyNew=fps!=applied;
                    if(!applyNew){
                        if(appliedGeneration!=gen){CommentDisplay.surfaceOnly(v,fps);appliedGeneration=gen;}
                        if(fps>60&&now-lastRequest>=10000L){Display d=v.getDisplay();if(d!=null&&d.getRefreshRate()+1f<fps)applyNew=true;}
                    }
                    if(applyNew){apply(v,fps);appliedGeneration=gen;lastRequest=now;log(v,fps);}
                    if(!main.postDelayed(this,2000L))posted.set(false);
                    return;
                }
            }
            release(v);posted.set(false);
        }catch(RuntimeException ignored){posted.set(false);Log.i("nicoid-comments","Refresh hint update unavailable");}
    }
}
