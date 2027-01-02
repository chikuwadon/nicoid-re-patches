package e.e.a;

import android.os.Handler;
import android.os.Looper;
import android.util.Log;
import android.view.Choreographer;
import android.view.Display;
import android.view.TextureView;
import android.view.View;
import java.util.IdentityHashMap;

/** Drive TextureView comment rendering from display VSYNC, API 28+. */
public final class CommentFrames implements Runnable, Choreographer.FrameCallback {
    private static final Handler MAIN = new Handler(Looper.getMainLooper());
    private static final IdentityHashMap<TextureView, CommentFrames> ACTIVE = new IdentityHashMap<>();
    private static final long EARLY_TOLERANCE_NS = 500_000L;
    private final TextureView view;
    private final Runnable draw;
    private long periodNs;
    private Choreographer choreographer;
    private long nextDueNs;
    private long statsStartNs, drawCount, totalDrawNs, maxDrawNs;
    private long callbacks117,earlySkips117,lastCallback117,maxCallbackGap117,maxLate117;

    private CommentFrames(TextureView view, Runnable draw, int fps) {
        this.view = view;
        this.draw = draw;
        periodNs = fps == 0 ? 0L : 1_000_000_000L / Math.max(1, Math.min(120, fps));
    }

    public static void start(TextureView view, Runnable draw, int fps) {
        if (view == null || draw == null) return;
        CommentFrames replacement = new CommentFrames(view, draw, fps);
        synchronized (ACTIVE) {
            cancel(ACTIVE.put(view, replacement));
            if (!MAIN.post(replacement)) ACTIVE.remove(view);
        }
    }

    public static void stop(TextureView view) {
        synchronized (ACTIVE) {
            cancel(ACTIVE.remove(view));
        }
    }

    private static void cancel(CommentFrames frame) {
        if (frame == null) return;
        MAIN.removeCallbacks(frame);
        if (frame.choreographer != null) frame.choreographer.removeFrameCallback(frame);
    }

    private void stopIfCurrent() {
        synchronized (ACTIVE) {
            if (ACTIVE.get(view) == this) cancel(ACTIVE.remove(view));
        }
    }

    private boolean isCurrent() {
        synchronized (ACTIVE) { return ACTIVE.get(view) == this; }
    }

    @Override public void run() {
        if (!isCurrent()) return;
        if (!view.isAttachedToWindow() || !view.isAvailable()) {
            stopIfCurrent();
            return;
        }
        synchronized (ACTIVE) {
            if (ACTIVE.get(view) != this) return;
            choreographer = Choreographer.getInstance();
            choreographer.postFrameCallback(this);
        }
    }

    @Override public void doFrame(long frameTimeNanos) {
        if (!isCurrent()) return;
        if (!view.isAttachedToWindow() || !view.isAvailable()) {
            stopIfCurrent();
            return;
        }
        sampleCallback117(frameTimeNanos);
        if(nextDueNs != 0L && frameTimeNanos + EARLY_TOLERANCE_NS < nextDueNs) {
            earlySkip117();
        } else {
            TextureView t=view;
            if(t.getWindowVisibility()==View.VISIBLE && t.isShown())drawAndMeasure();
            else {statsStartNs=drawCount=totalDrawNs=maxDrawNs=0L;resetTiming117();}
            nextDueNs=nextDeadline279(nextDueNs,frameTimeNanos,periodNs,this);
        }
        synchronized (ACTIVE) {
            if (ACTIVE.get(view) == this) choreographer.postFrameCallback(this);
        }
    }

    private void drawAndMeasure() {
        long start = System.nanoTime();
        draw.run();
        long end = System.nanoTime();
        if (statsStartNs == 0L) statsStartNs = start;
        long duration = end - start;
        drawCount++;
        totalDrawNs += duration;
        maxDrawNs = Math.max(maxDrawNs, duration);
        long elapsed = end - statsStartNs;
        if(elapsed>=2_000_000_000L){
            StringBuilder b=new StringBuilder().append("drawsPerSec=").append(drawCount/(elapsed/1_000_000_000f))
                .append(" drawWholeAvgMs=").append(totalDrawNs/(drawCount*1_000_000f))
                .append(" drawWholeMaxMs=").append(maxDrawNs/1_000_000f);
            appendTiming117(b);b.append(" windowMs=");b.append((end-statsStartNs)/1_000_000f);
            b.append(" draws=");b.append(drawCount);
            Log.i("nicoid-frame-total",b.toString());
            statsStartNs=end;drawCount=totalDrawNs=maxDrawNs=0L;resetTiming117();
        }
    }

    static void refreshActiveFps(){
        IdentityHashMap<TextureView,CommentFrames> active=ACTIVE;
        synchronized(active){
            for(CommentFrames f:active.values()){
                TextureView v=f.view;
                int fps=CommentMotion.surfaceFps(v);
                long period=fps==0?0L:1_000_000_000L/fps;
                if(period!=f.periodNs){f.periodNs=period;f.nextDueNs=0L;CommentDisplay.request(v,fps);}
            }
        }
    }
    static long nextDeadline(long deadline,long current,long period){
        if(period<=0)return 0;
        if(deadline==0L)return current+period;
        long periods=Math.max(0L,(current-deadline)/period)+1L;
        long next=deadline+periods*period;
        return next>current?next:current+period;
    }
    private static long nextDeadline279(long deadline,long current,long period,CommentFrames owner){
        long next=nextDeadline(deadline,current,period);
        if(period==16666666L&&next-current<12500000L){
            Display display=owner.view.getDisplay();
            if(display!=null){
                float hz=display.getRefreshRate();
                if(hz>=119f&&hz<=121f)next=current+period;
            }
        }
        return next;
    }
    private void earlySkip117(){earlySkips117++;}
    private void resetTiming117(){callbacks117=0L;earlySkips117=0L;lastCallback117=0L;maxCallbackGap117=0L;maxLate117=0L;}
    private void sampleCallback117(long t){
        callbacks117++;
        long last=lastCallback117;if(last!=0L)maxCallbackGap117=Math.max(t-last,maxCallbackGap117);
        lastCallback117=t;
        long due=nextDueNs;if(due!=0L)maxLate117=Math.max(t-due,maxLate117);
    }
    private void appendTiming117(StringBuilder b){
        b.append(" callbacks=");b.append(callbacks117);
        b.append(" earlySkips=");b.append(earlySkips117);
        b.append(" maxCallbackGapMs=");b.append(maxCallbackGap117/1000000f);
        b.append(" maxDeadlineLateMs=");b.append(maxLate117/1000000f);
    }
}
