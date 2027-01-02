package android.view;
import android.content.Context;
/** Compile-only signature projection; Android API35 frame-rate API, guarded in runtime owner. */
public class View {
    public Context getContext(){throw new AssertionError("compile only");}
    public Display getDisplay(){throw new AssertionError("compile only");}
    public int getWidth(){throw new AssertionError("compile only");}
    public int getHeight(){throw new AssertionError("compile only");}
    public boolean isAttachedToWindow(){throw new AssertionError("compile only");}
    public boolean isShown(){throw new AssertionError("compile only");}
    public int getWindowVisibility(){throw new AssertionError("compile only");}
    public void setRequestedFrameRate(float f){throw new AssertionError("compile only");}
    public static final int VISIBLE=0;
}
