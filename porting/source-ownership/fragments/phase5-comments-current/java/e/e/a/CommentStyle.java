package e.e.a;
import android.graphics.Paint;
import android.graphics.Typeface;
import android.content.SharedPreferences;
import android.content.Context;
import android.view.View;
import android.preference.PreferenceManager;
import android.os.Build;
import android.util.Log;
import java.util.Map;
import java.util.WeakHashMap;
import java.util.Collections;
/** Current paint configuration. */
public final class CommentStyle {
    private static final Map<Paint,Entry> PAINTS=Collections.synchronizedMap(new WeakHashMap<>());
    private static final Map<Object,Paint> RENDERERS=Collections.synchronizedMap(new WeakHashMap<>());
    private static final Map<Typeface,Typeface[]> FONTS=new WeakHashMap<>();
    private static Context app;
    private static volatile SharedPreferences preferences;
    private static volatile Typeface selected;
    private static volatile int weight=400;
    private static final SharedPreferences.OnSharedPreferenceChangeListener LISTENER=(prefs,key)->{
        if(key==null||"comment_fps".equals(key)||"comment_cast_min".equals(key)){CommentFrames.refreshActiveFps();return;}
        if("comment_font_weight".equals(key)||"comment_bold".equals(key))weight=weight(prefs);
        if(FontSelection195.isFontKey(key))selected=CommentFonts194.current(app);
    };
    public CommentStyle(){}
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
    public static boolean apply(Paint p,Context c){if(preferences==null)initialize(c);return set(p,weight,selected);}
    public static void bind(View renderer){
        try {
            Paint p=(Paint)renderer.getClass().getField("e.e.a.u".equals(renderer.getClass().getName())?"r0":"s0").get(renderer);
            RENDERERS.put(renderer,p);apply(p,renderer.getContext());
        }catch(Exception e){Log.w("nicoid-comment-style","Could not configure comment font",e);}
    }
    private static synchronized void initialize(Context context){
        if(preferences!=null)return;
        app=context.getApplicationContext();SharedPreferences prefs=PreferenceManager.getDefaultSharedPreferences(app);
        weight=weight(prefs);selected=CommentFonts194.current(app);
        prefs.registerOnSharedPreferenceChangeListener(LISTENER);preferences=prefs;
    }
    public static void refresh(Object o){Paint p=RENDERERS.get(o);if(p!=null&&o instanceof View)apply(p,((View)o).getContext());}
    private static boolean set(Paint p,int w,Typeface t){
        synchronized(PAINTS){
            Entry e=PAINTS.get(p);
            if(e==null){e=new Entry(p.getTypeface());PAINTS.put(p,e);}
            else if(p.getTypeface()!=e.result){e.original=p.getTypeface();e.weight=0;}
            if(t==null)t=e.original;
            if(e.weight==w&&e.base==t&&p.getTypeface()==e.result)return false;
            e.base=t;
            int n=Math.max(0,Math.min(5,w/100-2));
            synchronized(FONTS){
                Typeface[] ts=FONTS.get(t);
                if(ts==null){ts=new Typeface[6];FONTS.put(t,ts);}
                if(ts[n]==null)ts[n]=Build.VERSION.SDK_INT>=28?Typeface.create(t,n*100+200,false):Typeface.create(t,w>=600?Typeface.BOLD:Typeface.NORMAL);
                e.result=ts[n];
            }
            p.setTypeface(e.result);p.setFakeBoldText(false);e.weight=w;return true;
        }
    }
}
