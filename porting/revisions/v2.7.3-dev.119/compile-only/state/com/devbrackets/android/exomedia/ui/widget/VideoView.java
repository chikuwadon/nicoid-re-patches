package com.devbrackets.android.exomedia.ui.widget;
/** Compile-only actual native ABI, never emitted to runtime. */
public class VideoView extends android.widget.RelativeLayout {
 public boolean releaseOnDetachFromWindow;
 public android.net.Uri videoUri;
 public com.devbrackets.android.exomedia.core.api.VideoViewApi videoViewImpl;
 public VideoView(android.content.Context c){super(c);}
 public void release(){throw new AssertionError();}
 public void setReleaseOnDetachFromWindow(boolean release){throw new AssertionError();}
}
