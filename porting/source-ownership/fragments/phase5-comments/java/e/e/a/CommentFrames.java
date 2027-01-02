package e.e.a;
import android.view.Display;
import android.view.TextureView;
/** Partial owner proof; unchanged callback/render/lifecycle methods excluded. */
public final class CommentFrames {
    private long callbacks117,earlySkips117,lastCallback117,maxCallbackGap117,maxLate117,nextDueNs;
    private final TextureView view;
    private CommentFrames(TextureView view){this.view=view;}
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
