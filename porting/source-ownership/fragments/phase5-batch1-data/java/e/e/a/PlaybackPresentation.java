package e.e.a;
import android.graphics.Rect;
import android.view.View;
import java.lang.ref.WeakReference;
/** Current portrait state and exact geometry fragment, no enclosing donor. */
final class PlaybackPresentation {
    private static final class PortraitMode {
        final int[] ambientPosition, framePosition;
        Rect bounds;
        WeakReference<View> button=new WeakReference<>(null);
        boolean compact,fullscreen,tracking,windowFullscreen;
        int details,orientation,systemUi,tabs;
        final WeakReference<View> frame;
        float ratio,startX,startY;
        PortraitMode(View source) {
            framePosition=new int[2];ambientPosition=new int[2];frame=new WeakReference<>(source);
        }
    }
    static void fitBounds(Rect out,int x,int y,int w,int h,float ratio) {
        int width=Math.min(w,Math.round(h/ratio));
        int height=Math.min(h,Math.round(w*ratio));
        x+=(w-width)/2;
        y+=(h-height)/2;
        out.set(x,y,x+width,y+height);
    }
}
