package e.e.a;
import android.app.*;
import android.content.*;
import android.preference.PreferenceManager;
import android.os.Build;
import android.os.PowerManager;
import android.view.*;
import android.graphics.Canvas;
import android.graphics.Rect;
import android.graphics.drawable.*;
import android.os.IBinder;
import android.widget.*;
import java.lang.ref.WeakReference;
import androidx.drawerlayout.widget.DrawerLayout;
/** Selected current dialog/Glass methods. The rest of the runtime class is retained. */
public final class UiDialogs {
    // Exact existing signatures required to compile selected methods; not donors.
    static Context owner(Context c){
        for(int n=0;n<12;n++){
            if(!(c instanceof ContextWrapper) || c instanceof Activity) break;
            Context base=((ContextWrapper)c).getBaseContext();
            if(base==null || base==c)break;
            c=base;
        }
        return c;
    }
    public static int accent(Context c){ return ThemeChoice.accent(owner(c)); }
    public static int surface(Context c){ throw new AssertionError(); }
    static boolean glassTopOwner7(View root,View child,View a,View b){throw new AssertionError();}
    private static void glassTrack257(Dialog d){throw new AssertionError();}
    private static void glassDrawerDraw31(Activity a,View v,boolean b,float f){throw new AssertionError();}
    private static Drawable glassCompose258(Context c,View v,int a,int b,int d,int e,int f,int[] info,Rect rect,boolean x,boolean y){throw new AssertionError();}
    private static void glassSearchRows36(View v,int n,int[] budget){throw new AssertionError();}
    static void glassInfoButton35(Button b,boolean enabled){throw new AssertionError();}
    private static View glassNativeMenu24(View v,int depth,int[] budget){throw new AssertionError();}
    private static void secondaryButton233Base(Button b){throw new AssertionError();}
    public static void style(AlertDialog d){throw new AssertionError();}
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

    public static boolean feedAppOverflowAtBottom259(View v) {
        Rect frame=new Rect();v.getWindowVisibleDisplayFrame(frame);
        if(frame.isEmpty())return false;
        int[] location=new int[2];v.getLocationOnScreen(location);
        int height=v.getHeight();
        if(height<=0)return false;
        int middle=location[1]+height/2;
        return middle<frame.bottom && middle>frame.centerY();
    }
    private static void glassApply17(AlertDialog d,boolean mode){glassApply257(d,mode,null);}
    private static void glassApply257(Dialog d,boolean mode,View source){GlassDraft264.render(d,mode,source);}
    private static void glassApplyStyle281(View view,int id,SharedPreferences.Editor e){
        boolean frost=id==0x7e024828;
        String mode=frost?"frosted":"light";
        e.putString("nicoid_glass_dialog_style",mode).apply();
        View root=view.getRootView();View option=root.findViewById(0x7e024834);
        if(option!=null)option.setEnabled(frost);
        glassRepaint21(root);
    }
    private static Drawable glassBackdrop24(Context c,View v,int a,int b,int d,int e,int f,int[] info,Rect rect){
        return glassBackdrop27(c,v,a,b,d,e,f,info,rect,false);
    }
    private static Drawable glassBackdrop27(Context c,View v,int a,int b,int d,int e,int f,int[] info,Rect rect,boolean x){
        return glassCompose258(c,v,a,b,d,e,f,info,rect,x,false);
    }
    private static Drawable glassBarOriginal27(View v,Drawable d){
        Object tag=v.getTag(0x7e02484e);
        if(tag instanceof Object[] && ((Object[])tag)[1]==d)return (Drawable)((Object[])tag)[0];
        return d;
    }
    private static CompoundButton glassCheck20(Context c,String name,int id,boolean checked){
        CompoundButton b=GestureMaterialSwitch286.optional(c);
        if(b==null)b=new CheckBox(c);
        b.setText(name);b.setId(id);b.setChecked(checked);b.setMinHeight(PanelUi.dp(c,48));return b;
    }
    private static void glassClearPanel257(View v){
        if(v==null)return;
        Drawable d=v.getBackground();
        if(d instanceof GradientDrawable){
            Drawable.ConstantState state=d.getConstantState();
            if(state!=null){
                GradientDrawable clone=(GradientDrawable)state.newDrawable().mutate();
                clone.setColor(0);v.setBackground(clone);
            }
        } else if(d instanceof ColorDrawable)v.setBackgroundColor(0);
    }
    private static boolean glassClip258(Canvas c,View v){
        int left=v.getPaddingLeft(),top=v.getPaddingTop();
        int right=v.getWidth()-v.getPaddingRight();
        int bottom=v.getHeight()-v.getPaddingBottom();
        return c.clipRect(left,top,right,bottom);
    }
    public static void glassCrop22(View v){GlassDraft264.crop(v);}
    public static void glassCustom257(Dialog d,View v){glassApply257(d,false,v);}
    public static void glassDetach21(View v){
        Object tag=v.getTag(0x7e024830);
        if(!(tag instanceof Object[]))return;
        Object[] data=(Object[])tag;v.setTag(0x7e024830,null);
        v.removeOnAttachStateChangeListener((View.OnAttachStateChangeListener)data[1]);
        v.removeOnLayoutChangeListener((View.OnLayoutChangeListener)data[1]);
    }
    public static void glassDialog18(Dialog d){
        if(d instanceof AlertDialog)glassApply17((AlertDialog)d,false);
        else glassTrack257(d);
    }
    private static void glassDialogControls36(View v){
        if(v.findViewById(0x7f080187)!=null && v.findViewById(0x7f080188)!=null && v.findViewById(0x7f080086) instanceof EditText)
            glassSearchRows36(v,0,new int[]{180});
    }
    public static void glassDrawer27(Activity a,View v,boolean enabled){glassDrawerDraw31(a,v,enabled,1.0f);}
    public static Drawable glassDrawerCategory41(View v,int color){
        Context c=v.getContext();
        if(!glassPref27(c,"nicoid_glass_side_menu"))return new ColorDrawable(color);
        boolean dark=ThemeChoice.isNight(c);
        int edge=glassEdgeEnabled22(c)?(dark?0x22ffffff:0x1a000000):0;
        return glassPlate27(color,184,edge,c);
    }
    public static void glassFeedAppOverflow259(PopupWindow p,Activity a){
        if(p==null || !p.isShowing() || !glassEnabled17(a))return;
        View content=p.getContentView();if(content==null)return;
        View menu=glassNativeMenu24(content,0,new int[]{180});
        if(menu==null)menu=content;
        wirePopup262(menu,a);
    }
    public static void glassInfoBind36(Button b){
        if(b==null)return;
        Context c=owner(((View)b).getContext());
        if(glassHome24(c))glassInfoButton35(b,glassPref27(c,"nicoid_glass_main_bars"));
    }
    private static boolean glassInlineChild35(View v,View root){
        for(int depth=0;v!=null&&depth<27;depth++){
            if("nicoid-inline-video-content".equals(v.getTag()))return true;
            if(v==root)return false;
            ViewParent parent=v.getParent();v=parent instanceof View?(View)parent:null;
        }
        return true;
    }
    private static void glassListPadding33(ViewGroup v,int top,int bottom){
        if(v.getPaddingTop()==top&&v.getPaddingBottom()==bottom)return;
        if(v.isPaddingRelative())v.setPaddingRelative(v.getPaddingStart(),top,v.getPaddingEnd(),bottom);
        else v.setPadding(v.getPaddingLeft(),top,v.getPaddingRight(),bottom);
    }
    private static Drawable glassModal258(Context c,View v,int a,int b,int d,int e,int f,int[] info,Rect rect){
        return glassCompose258(c,v,a,b,d,e,f,info,rect,false,true);
    }
    private static Drawable glassModalFace259(Context c,int[] values,Rect rect){
        int a=values[0],b=values[1],d=values[2],f=values[3];
        int ink=DialogColors.ink(ThemeChoice.isNight(c));
        return glassFace17(c,a,glassModalAlpha259(a,ink,b,f),d,rect);
    }
    private static int glassModalRadius258(float size,int intensity) {
        float f=Math.max(0,Math.min(100,intensity))*0.01f;
        return Math.round(size*f*(0.1f*f+0.28f));
    }
    private static Drawable glassPlate27(int color,int alpha,int edge,Context c){
        GradientDrawable g=new GradientDrawable();g.setColor((color&0xffffff)|(alpha<<24));
        if(edge!=0)g.setStroke(Math.max(1,PanelUi.dp(c,1)),edge);
        return g;
    }
    static boolean glassPref27(Context c,String key) {
        if(c==null)return false;
        try{if(GlassDraft264.bool(PreferenceManager.getDefaultSharedPreferences(c),key,false))return true;}catch(RuntimeException ignored){}
        return false;
    }
    private static RadioButton glassRadio20(Context c,String title,int id){
        RadioButton b=new RadioButton(c);b.setText(title);((View)b).setId(id);
        b.setMinHeight(PanelUi.dp(c,48));return b;
    }
    private static int glassSampleDim26(Context c,Window w){
        if(PageGlass257.modalHost(owner(c)))return 64;
        if(w==null)return 0;
        return Math.round(Math.max(0f,Math.min(.75f,w.getAttributes().dimAmount))*255f);
    }
    public static int glassSearchFooter37(AlertDialog d,int bottom){
        Window w=d==null?null:d.getWindow();
        View edit=w==null?null:w.getDecorView().findViewById(0x7f080086);
        if(edit!=null&&edit.getTag(0x7e024863)!=null)bottom=0;
        return bottom;
    }
    private static boolean glassSearchSpinner36(View v){
        int id=v.getId();return id==0x7f080187||id==0x7f080188||id==0x7f080189||id==0x7f08018a;
    }
    public static void glassSeek22(SeekBar b,int p,boolean user,int mode){glassSeekView260(b,p,user,mode);}
    private static void glassSeekLabel22(TextView v,int n){
        Context c=((View)v).getContext();
        v.setText(new StringBuilder(String.valueOf(PanelUi.tr(c,"ぼかしの強さ","Blur strength","模糊強度"))).append("  ").append(n).append("%").toString());
    }
    private static void glassSetView24(View v,Drawable background){
        boolean relative=v.isPaddingRelative();
        int start=relative?v.getPaddingStart():v.getPaddingLeft();
        int end=relative?v.getPaddingEnd():v.getPaddingRight();
        int top=v.getPaddingTop(),bottom=v.getPaddingBottom();
        v.setBackground(background);
        if(relative)v.setPaddingRelative(start,top,end,bottom);
        else v.setPadding(start,top,end,bottom);
    }
    public static void glassSortInstall33(Spinner s){glassSortEnable37(s,false);}
    public static void glassSortQueue38(View v){
        if(v instanceof ListView && v.isAttachedToWindow() && v.getTag(0x7e024865)!=null && v.getTag(0x7e024868)==null){
            UiDialogs$0 task=new UiDialogs$0(v);v.setTag(0x7e024868,task);v.postOnAnimation(task);
        }
    }
    private static Rect glassSortScreenRect253(View v){
        int[] location=new int[2];v.getLocationOnScreen(location);
        return new Rect(location[0],location[1],location[0]+v.getWidth(),location[1]+v.getHeight());
    }
    public static void glassSortTouch33(View v,MotionEvent event){}
    public static void glassStyleChoice281(View v,int id){
        if(v!=null && (id==0x7e024827 || id==0x7e024828))
            glassApplyStyle281(v,id,GlassDraft264.edit(v));
    }
    public static int glassTabSelection36(Context c,int color) {
        if(!glassEnabled17(owner(c))) return color;
        return 0x48000000|(color&0xffffff);
    }
    static int menuBackdropDim263(Context c,Window w,View v){
        return v.getTag(0x7e025782)!=null?0:glassSampleDim26(c,w);
    }
    static void nativeChoice260(Activity a){
        if(a!=null&&!a.isFinishing()&&!a.isDestroyed()&&a.getWindow()!=null) glassOverflow24(a,108);
    }
    static Drawable ownedBackdrop261(View v){
        Object tag=v.getTag(0x7e024818);if(!(tag instanceof Drawable))return null;
        Drawable d=v.getBackground();
        for(int i=0;i<4;i++){
            if(d==tag)return d;
            if(!(d instanceof DrawableWrapper))return null;
            d=((DrawableWrapper)d).getDrawable();
        }
        return null;
    }
    static Drawable popupBackdrop260(Context c,View v,int a,int b,int d,int e,int f,int[] info,Rect rect){
        if(v.getTag(0x7e024871) instanceof WeakReference)return glassBackdrop257(c,v,a,b,d,e,0,info,rect);
        return glassBackdrop24(c,v,a,b,d,e,f,info,rect);
    }
    static IBinder popupToken260(View v){
        ViewGroup.LayoutParams lp=v.getLayoutParams();
        return lp instanceof WindowManager.LayoutParams?((WindowManager.LayoutParams)lp).token:null;
    }
    static boolean preserveColors(View v){
        if(v==null)return false;
        Object tag=v.getTag();if("nicoid-placement-preview".equals(tag)) return true;
        return "nicoid-dialog-action".equals(tag);
    }
    static void releaseGlassCornerAmbient253(View v,AmbientCard217.Panel panel) {
        Drawable d=v.getBackground();
        if(d instanceof AmbientCard217.Card){
            AmbientCard217.Card card=(AmbientCard217.Card)d;
            if(card.tabUnderlay253 && card.panel==panel) {
                Object tag=v.getTag(0x7e02484e);
                if(tag instanceof Object[] && ((Object[])tag)[1]==card){
                    Drawable base=card.base;glassSetView24(v,base);((Object[])tag)[1]=base;
                }
            }
        }
    }
    static void reportMenu263(Activity a,View v,View source){
        if(a!=null && v!=null && source!=null && !a.isFinishing() && !a.isDestroyed() && glassEnabled17(a)){
            v.setTag(0x7e025782,new WeakReference<>(source));wirePopup262(v,a);
        }
    }
    public static void secondaryButton(Button b){secondaryButton233Base(b);FlatUi191.button233(b);}
    public static void show(AlertDialog d){d.show();PlaybackSession.styleDialog(d);style(d);AuxButtonsD4.shown(d);}
    public static AlertDialog showBuilder(AlertDialog.Builder b){AlertDialog d=b.create();show(d);return d;}
    static boolean splitCanRead265(Context c){
        c=owner(c);if(c instanceof Activity)return mayUseWindow260(((Activity)c).getWindow(),c);return false;
    }
    static boolean splitRead265(View v){if(!PageGlass257.allowed(v))return false;return glassStatic24(v,0,new int[]{768});}
    static void splitRestoreLegacy265(Button b){glassInfoButton35(b,false);}
    static Rect splitScreenRect265(View v){return glassSortScreenRect253(v);}
    private static void wirePopup262(View v,Activity a){
        if(v.getTag(0x7e024848)!=null)return;
        if(v.getTag(0x7e024849)==null){
            v.setTag(0x7e024849,new WeakReference<>(a));
            UiDialogs$0 listener=new UiDialogs$0();v.addOnLayoutChangeListener(listener);v.setTag(0x7e02484a,listener);
        }
        glassPopupLayout24(v);
    }
    static void lambda$inputs$0(AbsListView.OnScrollListener listener,AbsListView list){
        listener.onScroll(list,0,list.getChildCount(),list.getCount());
    }

    private static void glassPane24(View v,Activity a){throw new AssertionError();}
    public static void glassSort33(View v,boolean enabled){throw new AssertionError();}
    private static void glassSortReset253(View v){throw new AssertionError();}
    static boolean modalAudit260(Context c){throw new AssertionError();}
    private static boolean glassNative17(Window w,int radius){throw new AssertionError();}
    private static void blackPanels(View v){
        if(preserveColors(v))return;
        if(v instanceof ViewGroup){
            v.setBackgroundColor(0xff000000);ViewGroup g=(ViewGroup)v;
            for(int i=0;i<g.getChildCount();i++)blackPanels(g.getChildAt(i));
        }
    }
    public static AlertDialog.Builder builder(Context c) {
        Context themed=UiTheme191.context(c);
        if(themed!=null && Build.VERSION.SDK_INT>=31 && glassEnabled17(c) && glassFrost17(c)){
            String name=ThemeChoice.isAmoled(c)?"NicoidDialogAMOLED":ThemeChoice.isNight(c)?"NicoidDialogDark":"NicoidDialogLight";
            int id=themed.getResources().getIdentifier(name,"style",themed.getPackageName());
            if(id!=0)return new AlertDialog.Builder(themed,id);
        }
        return new AlertDialog.Builder(themed);
    }
    static void drawerLayout289(View v){
        if(v==null || v.getId()!=0x7f0800de)return;
        try {
            ViewParent parent=v.getParent();
            if(!(parent instanceof DrawerLayout))return;
            DrawerLayout drawer=(DrawerLayout)parent;
            Context c=owner(v.getContext());
            if(!(c instanceof Activity))return;
            Activity a=(Activity)c;
            if(drawerTarget289(a)&&!a.isFinishing()&&!a.isDestroyed()&&drawer==a.findViewById(0x7f080084)&&drawer.e(0x800003))
                glassDrawer27(a,v,true);
        }catch(RuntimeException|LinkageError ignored){}
    }
    static boolean drawerTarget289(Activity a){
        if(a==null)return false;
        try{
            Class<?> cls=a.getClass();
            if(cls==com.sauzask.nicoid.NicoidMylistGroupActivity.class)return true;
            if(cls==com.sauzask.nicoid.NicoidVideoListActivity.class){
                Intent in=a.getIntent();if(in==null)return false;
                int type=in.getIntExtra("type",-1);
                if(type==5)return true;
                if(type==9)return "deflist".equals(in.getDataString());
            }else if(cls==com.sauzask.nicoid.NicoidNicorepoActivity.class){
                Intent in=a.getIntent();if(in!=null)return in.getBooleanExtra("nicoid_local_playlists",false);
            }
        }catch(RuntimeException|LinkageError ignored){}
        return false;
    }
    private static void glassAmbientClear37(View v){
        if(!(v.getTag(0x7e02485e) instanceof int[]))return;
        v.setTag(0x7e02485e,null);
        Object gradient=v.getTag(0x7e02485d),tag=v.getTag(0x7e02484e);
        if(gradient instanceof GradientDrawable && tag instanceof Object[]){
            Object[] data=(Object[])tag;
            if(data[1]==v.getBackground()){
                int[] values=(int[])data[2];
                ((GradientDrawable)gradient).setColor((values[1]<<24)|(values[0]&0xffffff));
            }
        }
    }
    private static Drawable glassBackdrop257(Context c,View v,int x,int y,int width,int height,int f,int[] info,Rect rect){
        Object tag=v.getTag(0x7e024871);
        if(tag==null)return glassBackdrop24(c,v,x,y,width,height,f,info,rect);
        if(tag instanceof WeakReference){
            Object w=((WeakReference<?>)tag).get();
            if(w instanceof Window && (((Window)w).getAttributes().flags&0x2000)==0
                    && glassStatic24(v,0,new int[]{512}) && info[3]>0 && glassOverlap258(v,x,y,width,height))
                return glassModal258(c,v,x,y,width,height,f,info,rect);
        }
        return glassFace17(c,info[0],info[1],info[2],rect);
    }
    private static Drawable glassFace17(Context c,int color,int alpha,int edge,Rect padding){
        GradientDrawable d=PanelUi.round(c,(alpha<<24)|(color&0xffffff),24);
        if(edge!=0)d.setStroke(Math.max(1,PanelUi.dp(c,1)),edge);
        if((padding.left|padding.top|padding.right|padding.bottom)==0)return d;
        return new InsetDrawable(d,padding.left,padding.top,padding.right,padding.bottom);
    }
    private static void glassLose257(View v,Window w,int[] info,Rect rect) {
        glassDetach21(v);
        if(v.getTag(0x7e024818)==v.getBackground()){
            try{
                Drawable d=glassFace17(v.getContext(),info[0],info[1],info[2],rect);
                DialogShellPilot287.round(w,d);w.setBackgroundDrawable(d);v.setTag(0x7e024818,d);
            }catch(RuntimeException|LinkageError ignored){}
        }
    }
    public static void glassOverflow24(Activity a,int item){
        if(Build.VERSION.SDK_INT<29 || (item!=8&&item!=108) || !modalAudit260(a)||!glassEnabled17(a))return;
        View view=a.getWindow().getDecorView();
        view.postDelayed(new UiDialogs$0(a),40L);view.postDelayed(new UiDialogs$0(a),125L);
    }
    private static boolean glassOverlap258(View v,int x,int y,int width,int height){
        if(width<=0||height<=0)return false;
        int left=v.getPaddingLeft(),top=v.getPaddingTop();
        int right=v.getWidth()-v.getPaddingRight(),bottom=v.getHeight()-v.getPaddingBottom();
        return left<right&&top<bottom&&x<right&&y<bottom&&x>left-width&&y>top-height;
    }
    private static void glassPlain36(View v){
        if(v==null)return;
        Drawable bg=v.getBackground();
        if(!(bg instanceof ColorDrawable)&&!(bg instanceof GradientDrawable))return;
        int l=v.getPaddingLeft(),t=v.getPaddingTop(),r=v.getPaddingRight(),b=v.getPaddingBottom();
        if(bg instanceof GradientDrawable||((ColorDrawable)bg).getColor()!=0){
            v.setBackgroundColor(0);v.setPadding(l,t,r,b);
        }
    }
    private static boolean glassSafe17(View v,int depth,int[] remaining){
        if(v.getVisibility()!=0)return true;
        if(depth>24||--remaining[0]<0||v instanceof android.webkit.WebView)return false;
        if(v instanceof ViewGroup){
            ViewGroup g=(ViewGroup)v;
            for(int i=0;i<g.getChildCount();i++)if(!glassSafe17(g.getChildAt(i),depth+1,remaining))return false;
        }
        return true;
    }
    static boolean glassStatic24(View v,int depth,int[] remaining){
        if(v.getVisibility()!=0)return true;
        if(depth>24||--remaining[0]<0||v instanceof SurfaceView||v instanceof TextureView||v instanceof android.webkit.WebView)return false;
        if(v instanceof ViewGroup){
            ViewGroup g=(ViewGroup)v;
            for(int i=0;i<g.getChildCount();i++)if(!glassStatic24(g.getChildAt(i),depth+1,remaining))return false;
        }
        return true;
    }
    public static void glassPopup24(PopupWindow p,View source){
        if(p==null||source==null||!p.isShowing())return;
        Context c=owner(source.getContext());View v=p.getContentView();if(v==null)return;
        if(!modalAudit260(c))c=owner(v.getContext());
        if(modalAudit260(c)&&glassEnabled17(c))reportMenu263((Activity)c,v,source);
    }
    public static void glassPopupLayout24(View v){
        Object ref=v.getTag(0x7e024849);
        if(!(ref instanceof WeakReference)||v.getWidth()<24||v.getHeight()<24||!v.isAttachedToWindow())return;
        v.setTag(0x7e024849,null);
        Object listener=v.getTag(0x7e02484a);v.setTag(0x7e02484a,null);
        if(listener instanceof View.OnLayoutChangeListener)v.removeOnLayoutChangeListener((View.OnLayoutChangeListener)listener);
        Object a=((WeakReference<?>)ref).get();
        if(a instanceof Activity)glassPane24(v,(Activity)a);
    }
    private static void glassRepaint21(View v){
        Object ref=v.getTag(0x7e024832);
        if(!(ref instanceof WeakReference))return;
        Object owner=((WeakReference<?>)ref).get();
        if(!(owner instanceof AlertDialog))return;
        AlertDialog d=(AlertDialog)owner;Window w=d.getWindow();
        if(w!=null&&d.isShowing()){
            glassDetach21(v);glassNative17(w,0);v.setTag(0x7e024818,null);style(d);
        }
    }
    public static void glassScreenSort36(Activity a,View root){
        if(a==null||root==null||!glassEnabled17(a))return;
        View v=root.findViewById(0x7f080183);if(v instanceof Spinner)glassSortInstall33((Spinner)v);
        v=root.findViewById(0x7f080187);if(v instanceof Spinner)glassSortInstall33((Spinner)v);
        v=root.findViewById(0x7f080188);if(v instanceof Spinner)glassSortInstall33((Spinner)v);
    }
    public static void glassSeekView260(View v,int progress,boolean user,int mode){
        View root=GlassDraft264.controlRoot(v);
        if(mode==1){v.setTag(0x7e024835,Boolean.TRUE);return;}
        if(mode==2)v.setTag(0x7e024835,null);
        if(mode==2 || user&&v.getTag(0x7e024835)==null){
            SharedPreferences.Editor e=GlassDraft264.edit(v);
            int p=Math.max(0,Math.min(100,progress));
            e.putInt("nicoid_glass_blur_strength",p).apply();glassRepaint21(root);
        }
        Object label=v.getTag(0x7e024836);
        if(label instanceof TextView)glassSeekLabel22((TextView)label,progress);
    }
    public static void glassSortEnable37(Spinner s,boolean enabled){
        if(s==null || !glassEnabled17(owner(s.getContext())))return;
        if(s.getTag(0x7e02485a)==null){
            UiDialogs$0 listener=new UiDialogs$0();
            s.setTag(0x7e02485a,listener);s.addOnLayoutChangeListener(listener);
        }
        if(enabled||"nicoid_history_sort".equals(s.getTag())||glassSearchSpinner36(s)||s.getId()==0x7f080183)ThemeChoice.glassWrapSort38(s);
        if(s.isAttachedToWindow())glassSort33(s,false);
    }
    private static boolean glassSortSameGeometry253(Object[] a,Object[] b){
        if(a==null||b==null)return false;
        for(int i=0;i<4;i++)if(a[i]!=b[i])return false;
        for(int i=4;i<a.length;i++)if(!a[i].equals(b[i]))return false;
        return true;
    }
    public static void glassSortUnbind38(View v){
        if(v==null)return;
        Object ref=v.getTag(0x7e024866);
        if(!(ref instanceof UiDialogs$0))return;
        UiDialogs$0 listener=(UiDialogs$0)ref;
        v.removeOnLayoutChangeListener(listener);v.removeOnAttachStateChangeListener(listener);
        v.setTag(0x7e024865,null);v.setTag(0x7e024866,null);
        Object task=v.getTag(0x7e024868);
        if(task instanceof Runnable)v.removeCallbacks((Runnable)task);
        v.setTag(0x7e024868,null);v.setTag(0x7e024869,null);glassSortReset253(v);
    }
    public static void insetContent(View v){DialogInsets263.body(v);}
    static boolean mayUseWindow260(Window w,Context c){
        if(w==null||(w.getAttributes().flags&0x2000)!=0)return false;
        c=owner(c);
        if(c instanceof Activity){
            Activity a=(Activity)c;Window parent=a.getWindow();
            if(parent==null||a.isFinishing()||a.isDestroyed()||(parent.getAttributes().flags&0x2000)!=0)return false;
        }
        return true;
    }
    static boolean menuAdapter262(ListView list){
        ListAdapter a=list.getAdapter();if(a instanceof HeaderViewListAdapter)a=((HeaderViewListAdapter)a).getWrappedAdapter();
        if(a==null)return false;
        String name=a.getClass().getName();
        return name.equals("com.android.internal.view.menu.MenuAdapter")||name.equals("androidx.appcompat.view.menu.MenuAdapter")||name.equals("d.b.p.i.f");
    }
}
