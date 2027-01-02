package e.e.a;
import android.app.*;
import android.content.*;
import android.preference.PreferenceManager;
import android.os.Build;
import android.os.PowerManager;
import android.view.*;
/** Selected current dialog/Glass methods. The rest of the runtime class is retained. */
public final class UiDialogs {
    // Exact existing signatures required to compile selected methods; not donors.
    static Context owner(Context c){ throw new AssertionError(); }
    public static int accent(Context c){ throw new AssertionError(); }
    public static int surface(Context c){ throw new AssertionError(); }
    static boolean glassTopOwner7(View root,View child,View a,View b){throw new AssertionError();}
    static int actionTextAccent(Context c) {return DialogColors.readableAccent(accent(c),surface(c));}
    private static int choiceMix(int fg,int bg,int alpha) {
        int value=0xff000000;
        for(int shift=0;shift<24;shift+=8) {
            int f=(fg>>>shift)&255;
            int b=(bg>>>shift)&255;
            value|=((f*alpha+b*(255-alpha)+127)/255)<<shift;
        }
        return value;
    }
    private static boolean choiceReadable(int color,int a,int b){
        return (color>>>24)==255 && DialogColors.contrast20(color,a)>=4.5 && DialogColors.contrast20(color,b)>=4.5;
    }
    static boolean drawerHost289(Context c){return PageGlass257.sharedHost(c) || c!=null && c.getClass()==com.sauzask.nicoid.NicoidMylistGroupActivity.class;}
    private static int glassEdge20(boolean dark){return dark?0x97ffffff:0x66000000;}
    static boolean glassEdgeEnabled22(Context c){
        try{return GlassDraft264.bool(PreferenceManager.getDefaultSharedPreferences(c),"nicoid_glass_dialog_edge",true);}catch(ClassCastException e){return true;}
    }
    private static int glassElevated36(Context c) {
        boolean dark=ThemeChoice.isNight(c);
        int base=dark?-986380:-14473427;
        int surfaceColor=surface(c);
        return choiceMix(base,surfaceColor,dark?34:22);
    }
    private static boolean glassEnabled17(Context c){
        try{return GlassDraft264.bool(PreferenceManager.getDefaultSharedPreferences(c),"nicoid_glass_choice_dialogs",false);}catch(RuntimeException e){return false;}
    }
    private static boolean glassFrost17(Context c) {
        try{return "frosted".equals(GlassDraft264.string(PreferenceManager.getDefaultSharedPreferences(c),"nicoid_glass_dialog_style","frosted"));}catch(RuntimeException e){return false;}
    }
    private static boolean glassHome24(Context c) {
        return c instanceof Activity && "com.sauzask.nicoid.NicoidVideoListActivity".equals(c.getClass().getName());
    }
    private static String glassId17(View v){
        int id=v.getId();
        if(id<=0)return "";
        try{return v.getResources().getResourceEntryName(id);}catch(RuntimeException e){return "";}
    }
    public static boolean glassManaged30(View v){
        if(v==null) return false;
        int id=v.getId();
        if(id==0x7f0800de && v.getTag(0x7e02484d)!=null) return true;
        return id==0x7f0800f2 && v.getTag(0x7e024851)!=null;
    }
    static boolean glassMaySample24(Context c) {
        if(Build.VERSION.SDK_INT<31 || !glassFrost17(c) || glassStrength22(c)==0) return false;
        PowerManager pm=(PowerManager)c.getSystemService("power");
        return pm==null || !pm.isPowerSaveMode();
    }
    private static int glassModalAlpha259(int surface,int text,int alpha,int strength){
        if(strength>0) {
            int first=Math.max(alpha-Math.min(strength/2,28),160);
            for(int a=first;a<alpha;a+=8){
                int dark=choiceMix(surface,0xff000000,a),light=choiceMix(surface,0xffffffff,a);
                if(choiceReadable(text,dark,light))return a;
            }
        }
        return alpha;
    }
    private static int glassRadius23(float size,int strength) {
        float f=Math.max(0,Math.min(100,strength))*0.01f;
        return Math.round(size*f*f*f);
    }
    static int glassStrength22(Context c) {
        try{return Math.min(100,Math.max(0,GlassDraft264.integer(PreferenceManager.getDefaultSharedPreferences(c),"nicoid_glass_blur_strength",55)));}catch(ClassCastException e){return 55;}
    }
    private static int glassTint20(boolean dark,boolean frosted){return frosted?(dark?164:178):(dark?198:209);}
    private static int glassTint23(boolean dark,int strength) {
        int solid=glassTint20(dark,false),frost=glassTint20(dark,true);
        return solid-(solid-frost)*Math.max(0,Math.min(100,strength))/100;
    }
    private static boolean glassTopOwner7(View root,View child){return glassTopOwner7(root,child,null,null);}
    public static int primaryAccent(Context c){return DialogColors.primaryFill(accent(c),ThemeChoice.isNight(c));}
    static int splitStrength265(Context c){return glassMaySample24(c)?glassStrength22(c):0;}
}
