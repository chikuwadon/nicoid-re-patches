package e.e.a;
import android.view.View;
import android.graphics.drawable.Drawable;
final class IconMotion265 {
 public static final int PREVIOUS, OVERFLOW, SEARCH, CLOSE_ICON, POPUP, FULLSCREEN, SEND, COMMENTS;
 static {PREVIOUS=27;OVERFLOW=35;SEARCH=34;CLOSE_ICON=30;POPUP=4;FULLSCREEN=20;SEND=12;COMMENTS=18;}
 public static native Drawable wrap(View view,Drawable d,int mode);
 public static native void state(View v,int mode,int state);
}
