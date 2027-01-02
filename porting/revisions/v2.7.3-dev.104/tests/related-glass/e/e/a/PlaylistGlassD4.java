package e.e.a;import android.app.Activity;import android.view.*;public class PlaylistGlassD4 {
 public static ViewGroup prepare(Activity a,View host,int m,int h){return a.glass&&host!=null&&h>0?a.playlistSource:null;}
 public static boolean owned(View v,View decor){return v!=null&&v==decor.getTag(0x7e0262d4);}
 public static int extra(ViewGroup v,View decor){return owned(v,decor)?2:0;}}