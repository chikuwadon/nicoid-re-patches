package e.e.a;
import android.graphics.Paint;
import android.graphics.Typeface;
import android.content.SharedPreferences;
/** Partial settings/paint selector projection. Existing rendering path stays authoritative. */
public final class CommentStyle {
    static final class Entry {
        Typeface base,original,result;
        int weight;
        Entry(Typeface t){original=t;base=t;}
    }
    static boolean applyFont(Paint paint,int value,Typeface selected){return set(paint,value,selected);}
    static boolean applyWeight(Paint paint,int value){return set(paint,value,null);}
    static int weight(SharedPreferences p){
        int fallback=p.getBoolean("comment_bold",false)?700:400;
        int value=Math.round(p.getInt("comment_font_weight",fallback)/100f)*100;
        return Math.max(200,Math.min(700,value));
    }
    private static boolean set(Paint p,int w,Typeface t){throw new AssertionError("compile only; existing runtime retained");}
}
