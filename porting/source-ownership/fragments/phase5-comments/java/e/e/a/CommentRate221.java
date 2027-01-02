package e.e.a;
import android.os.Handler;
import java.util.concurrent.atomic.AtomicBoolean;
/** Partial rate ownership proof; no View/Window request code or lifecycle donor. */
public final class CommentRate221 implements Runnable {
    private static final Handler main=new Handler(android.os.Looper.getMainLooper());
    private static final java.util.Map<Object,CommentRate221> states=new java.util.WeakHashMap<>();
    public static void pulse(Object view,long now,boolean active){CommentRate221 s=states.get(view);if(s!=null)s.beat(now,active);}
    private volatile int desired,requestGeneration;
    private volatile long lastActive,nextStart;
    private final AtomicBoolean posted=new AtomicBoolean();
    private void setDesired(int value){desired=value;requestGeneration++;}
    private void beat(long now,boolean active){
        if(active){lastActive=now;if(now>=nextStart){AtomicBoolean p=posted;if(p.compareAndSet(false,true)&&!main.post(this))p.set(false);}}
        else lastActive=0L;
    }
    public void run(){throw new AssertionError("compile only; existing runtime retained");}
}
