package e.e.a;
import android.app.*;
import android.content.*;
import android.preference.PreferenceManager;
import android.os.Build;
import android.os.PowerManager;
import android.view.*;
import android.graphics.*;
import android.graphics.drawable.*;
import android.os.IBinder;
import android.widget.*;
import java.lang.ref.WeakReference;
import androidx.drawerlayout.widget.DrawerLayout;
/** Selected current dialog/Glass methods; unproved ABI shells excluded from proof and product. */
public final class UiDialogs {
    private static java.util.ArrayList glassStack257;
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



    private static void glassDrawerDraw31(Activity a,View v,boolean enabled,float slide){
        if(!drawerHost289(a)||v==null||v.getId()!=0x7f0800de)return;
        try{
            Object tag=v.getTag(0x7e02484d);
            View layer=v.findViewById(0x7f0800f2);
            if(!enabled){
                DrawerGlassD4.detach(v);
                glassClearLayer30(layer,false);
                if(tag instanceof Object[]){
                    Object[] data=(Object[])tag;
                    if(v.getBackground()==data[1])glassSetView24(v,(Drawable)data[0]);
                    v.setTag(0x7e02484d,null);
                }
                return;
            }
            if(drawerTarget289(a)){
                if(!glassPref27(a,"nicoid_glass_side_menu")){
                    if(tag!=null)glassDrawerDraw31(a,v,false,0f);
                    return;
                }
                if(tag instanceof Object[]){
                    Object[] data=(Object[])tag;
                    if(data[1]==v.getBackground()&&(data.length!=3||data[2]!=Boolean.FALSE||!(slide>=1f)))return;
                    glassDrawerDraw31(a,v,false,0f);
                    tag=null;
                }
            }
            if(tag!=null||!glassPref27(a,"nicoid_glass_side_menu")||v.getWidth()<24||v.getHeight()<24||!v.isAttachedToWindow())return;
            boolean dark=ThemeChoice.isNight(a);
            int color=surface(a),ink=DialogColors.ink(dark);
            int edge=glassEdgeEnabled22(a)?glassEdge20(dark):0;
            int strength=glassStrength22(a);
            View source=null;
            if(strength>0&&glassMaySample24(a)){
                source=a.findViewById(0x7f0800dd);
                if(source!=null&&!glassStatic24(source,0,new int[]{1000})){
                    View list=glassVisibleList25(source,0,new int[]{1000},new Rect());
                    source=PageGlass257.mixed(source,list);
                }
                if(source!=null&&(!source.isAttachedToWindow()||!source.isHardwareAccelerated()))source=null;
            }
            if(source!=null&&drawerTarget289(a)&&(PageGlass257.secure(a)||!PageGlass257.allowed(source)||!source.isShown()||source.getRootView()!=v.getRootView()))source=null;
            int alpha=glassTint23(dark,source==null?0:strength);
            if(!choiceReadable(ink,choiceMix(color,0xff000000,alpha),choiceMix(color,-1,alpha)))alpha=249;
            Drawable plate=glassPlate27(color,alpha,edge,a);
            if(source!=null){
                int dim=glassSampleDim26(a,null);
                plate=DrawerGlassD4.create(a,v,source,plate,new int[]{color,alpha,edge,strength},dim);
            }
            Drawable original=v.getBackground();
            glassSetView24(v,plate);
            Object[] data;
            if(drawerTarget289(a)){
                Boolean flag=Boolean.TRUE;
                if(source==null&&!(slide>=1f)&&glassMaySample24(a)&&!PageGlass257.secure(a))flag=Boolean.FALSE;
                data=new Object[]{original,plate,flag};
            }else data=new Object[]{original,plate};
            v.setTag(0x7e02484d,data);
            glassClearLayer30(layer,true);
            ModernDebug.record(source==null?"glass side menu: tint":"glass side menu: sampled");
        }catch(RuntimeException|LinkageError ex){}
    }


    static void glassInfoButton35(Button b,boolean enabled){
        if(InfoSplitGlass265.isManaged(b)||b==null)return;
        Drawable bg=b.getBackground();
        Object tag=((View)b).getTag(0x7e024858);
        Object[] data=tag instanceof Object[]?(Object[])tag:null;
        if(!enabled){
            if(data!=null){
                if(data[1]==bg){
                    glassSetView24(b,(Drawable)data[0]);
                    ((View)b).setBackgroundTintList((android.content.res.ColorStateList)data[2]);
                }
                ((View)b).setTag(0x7e024858,null);
            }
            return;
        }
        Context c=((View)b).getContext();
        boolean dark=ThemeChoice.isNight(c);
        int ink=b.getCurrentTextColor();
        int color=glassElevated36(c);
        if(!choiceReadable(ink,color,color))color=dark?-0xd6d4d1:-0x100f0e;
        if(!choiceReadable(ink,color,color))return;
        int alpha=dark?156:181;
        if(!choiceReadable(ink,choiceMix(color,0xff000000,alpha),choiceMix(color,-1,alpha)))alpha=239;
        int edge=glassEdgeEnabled22(c)?glassEdge20(dark):0;
        if(data!=null&&data[1]==bg&&((Integer)data[3]).intValue()==color&&((Integer)data[4]).intValue()==edge)return;
        Drawable original=data!=null&&data[1]==bg?(Drawable)data[0]:bg;
        android.content.res.ColorStateList tint=data!=null&&data[1]==bg?(android.content.res.ColorStateList)data[2]:b.getBackgroundTintList();
        Drawable face=glassFace17(c,color,alpha,edge,new Rect());
        int ripple=dark?0x30ffffff:0x30000000;
        RippleDrawable d=new RippleDrawable(android.content.res.ColorStateList.valueOf(ripple),face,glassFace17(c,color,255,0,new Rect()));
        ((View)b).setBackgroundTintList(null);
        glassSetView24(b,d);
        ((View)b).setTag(0x7e024858,new Object[]{original,d,tint,Integer.valueOf(color),Integer.valueOf(edge)});
    }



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

    private static void glassPane24(View v,Activity a){
        if(!v.isAttachedToWindow()||v.getWidth()<24||v.getHeight()<24||v.getTag(0x7e024848)!=null||!glassEnabled17(a))return;
        View root=v.getRootView();
        if(root==a.getWindow().getDecorView())return;
        try{
            boolean dark=ThemeChoice.isNight(a);
            int color=surface(a),ink=DialogColors.ink(dark);
            View source=popupSource260(a,v);
            int strength=source==null?0:glassStrength22(a);
            int alpha=glassTint23(dark,strength);
            if(source==null&&v.getTag(0x7e025782)!=null)alpha=255;
            if(!choiceReadable(ink,choiceMix(color,0xff000000,alpha),choiceMix(color,-1,alpha))){
                alpha=249;
                if(!choiceReadable(ink,choiceMix(color,0xff000000,alpha),choiceMix(color,-1,alpha)))return;
            }
            int edge=glassEdgeEnabled22(a)?glassEdge20(dark):0;
            Rect padding=new Rect();
            Drawable face;
            try{
                if(source!=null&&strength>0){
                    int[] xy=new int[2],src=new int[2];
                    v.getLocationOnScreen(xy);source.getLocationOnScreen(src);
                    int x=xy[0]-src[0],y=xy[1]-src[1];
                    int width=v.getWidth(),height=v.getHeight();
                    int dim=menuBackdropDim263(a,null,v);
                    face=popupBackdrop260(a,source,x,y,width,height,dim,new int[]{color,alpha,edge,strength},padding);
                    if(face instanceof GradientDrawable&&v.getTag(0x7e025782)!=null)face=glassFace17(a,color,255,edge,padding);
                }else face=glassFace17(a,color,alpha,edge,padding);
            }catch(RuntimeException|LinkageError ex){
                int fallback=glassTint20(dark,false);
                if(v.getTag(0x7e025782)!=null)fallback=255;
                face=glassFace17(a,color,fallback,edge,padding);
            }
            ViewParent parent=v.getParent();
            for(int i=0;i<5&&parent instanceof View;i++){
                View pane=(View)parent;
                if(pane.getClass().getName().startsWith("android.widget.PopupWindow$"))glassSetView24(pane,new ColorDrawable(0));
                if(pane==root)break;
                parent=pane.getParent();
            }
            if(v instanceof ListView)((ListView)v).setCacheColorHint(0);
            glassSetView24(v,face);v.setTag(0x7e024848,Boolean.TRUE);
        }catch(RuntimeException|LinkageError ex){}
    }

    private static void glassSortReset253(View v) {
        Object state=v.getTag(0x7e024867);if(!(state instanceof Object[]))return;
        Object[] a=(Object[])state;v.setTag(0x7e024867,null);
        if(a[4]!=null&&v.getBackground()==a[4])glassSetView24(v,(Drawable)a[5]);
        Object[] parents=(Object[])a[6];if(parents==null)return;
        for(int i=0;i<parents.length;i+=2)if(parents[i] instanceof View&&parents[i+1] instanceof Drawable){
            View p=(View)parents[i];if(p.getBackground()==null)glassSetView24(p,(Drawable)parents[i+1]);
        }
    }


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
    private static void inputs(View v,int accent,boolean dark) {
        if(preserveColors(v))return;
        if(v instanceof AbsListView) {
            AbsListView list=(AbsListView)v;list.setBackgroundColor(surface(owner(v.getContext())));
            AbsListView.OnScrollListener listener=new UiDialogs$1(accent,dark);
            list.setOnScrollListener(listener);list.post(new UiDialogs$0(listener,list));
        }
        if(v instanceof TextView&&!"nicoid_duration".equals(v.getTag()))((TextView)v).setTextColor(
            v instanceof Button&&!(v instanceof CompoundButton)&&!"nicoid-range-control".equals(v.getTag())?accent:dark?0xffeeeeee:0xff202124);
        String name="";try{if(v.getId()!=-1)name=ResourceNames110.entry(v.getResources(),v.getId());}catch(Exception ignored){}
        if(name.equals("mainlay")&&v instanceof LinearLayout){
            LinearLayout form=(LinearLayout)v;
            if(form.getChildCount()==2&&form.getChildAt(0) instanceof Spinner&&form.getChildAt(1) instanceof EditText){insetContent(form);DialogInputs.pad(form);}
        }
        if(name.equals("parentPanel")||name.equals("topPanel")||name.equals("contentPanel")||name.equals("buttonPanel")||name.equals("customPanel"))v.setBackgroundColor(0);
        if(v instanceof Spinner)ThemeChoice.spinner((Spinner)v);
        ThemeChoice.controlsOne(v);
        if(v instanceof EditText){
            EditText e=(EditText)v;e.setTextColor(dark?0xffeeeeee:0xff202124);e.setHintTextColor(dark?0xffb7bac3:0xff666a73);
            if(!"nicoid-managed-input".equals(v.getTag()))UiControls194.apply(e);
            if(Build.VERSION.SDK_INT>=29){Drawable cursor=e.getTextCursorDrawable();if(cursor!=null){cursor=cursor.mutate();cursor.setTint(accent);e.setTextCursorDrawable(cursor);}}
        }
        if(v instanceof ViewGroup){ViewGroup g=(ViewGroup)v;for(int i=0;i<g.getChildCount();i++)inputs(g.getChildAt(i),accent,dark);}
    }
    public static int glassTabInset33(Activity a,View root,int placement,int height){
        View sourceRoot=root;
        if(!PageGlass257.host(a,true))sourceRoot=null;
        try{
            View decor=a.getWindow().getDecorView();
            Object tag=decor.getTag(0x7e024854);
            ViewGroup prior=null;int[] old=null;
            if(tag instanceof Object[]){
                Object[] data=(Object[])tag;
                prior=(ViewGroup)((WeakReference)data[0]).get();
                old=(int[])data[1];
            }
            View target=PlaylistGlassD4.prepare(a,sourceRoot,placement,height);
            if(target==null&&sourceRoot!=null&&height>0&&glassPref27(a,"nicoid_glass_main_bars")){
                if(PageGlass257.playback(a)){
                    Button button=VideoTabInlineController248.infoGlassButton35(a);
                    if(button==null){
                        Object active=VideoTabInlineController248.activeList263(a);
                        if(active instanceof com.sauzask.nicoid.NicoidVideoListFragment){
                            target=RelatedTabGlass280.visible(((com.sauzask.nicoid.NicoidVideoListFragment)active).b0,root);
                        }else if(MultiTabPlacement.tabAtBottom(placement))target=PlaybackTabGlass316.visible(root);
                    }else{
                        ViewParent parent=InfoSplitLayout265.row(button).getParent();
                        View found=parent instanceof View?((View)parent).findViewById(0x7f0800d3):null;
                        if(found instanceof ScrollView&&found.isAttachedToWindow()&&found.isShown()&&found.getHeight()>height*2)target=(ScrollView)found;
                    }
                }else{
                    View found=sourceRoot.findViewById(0x7f0800e5);
                    if(!(found instanceof ListView)||!found.isShown()||!found.isAttachedToWindow()||!found.getGlobalVisibleRect(new Rect()))
                        found=glassVisibleList25(sourceRoot,0,new int[]{350},new Rect());
                    if(found instanceof ListView&&found.getId()==0x7f0800e5&&found.isAttachedToWindow()&&!glassInlineChild35(found,sourceRoot))target=(ListView)found;
                }
            }
            boolean bottom=placement==2||placement==4||placement==5;
            int top=bottom?0:height, low=bottom?height:0;
            Button raise=target instanceof ScrollView?VideoTabInlineController248.infoGlassButton35(a):null;
            if(!bottom)raise=null;
            int raised=glassInfoRaise37(decor,raise,height);
            if(bottom&&target instanceof ScrollView){
                if(raised>0)low+=raised;
                else if(!PlaylistGlassD4.owned(target,decor)&&!PlaybackTabGlass316.isPlaybackScroll(target))target=null;
            }
            ViewGroup group=(ViewGroup)target;
            if(group!=null&&height>=group.getHeight()/2)group=null;
            int inset=0;
            if(SelectionSurface263.selected(group)&&!PlaylistGlassD4.owned(group,decor)){inset=height;top=0;low=0;}
            if(!MultiTabPlacement.tabAtBottom(placement)&&!PlaylistGlassD4.owned(group,decor)&&!glassTopOwner7(root,group)){inset=height;top=0;}
            if(prior!=group)SelectionSurface263.restore(prior);
            low+=PlaylistGlassD4.extra(group,decor);
            top+=SelectionSurface263.reserve(group,false);
            low+=SelectionSurface263.reserve(group,true);
            if(top==0&&low==0&&inset!=0)group=null;
            if(prior!=null&&prior==group&&old!=null&&old[3]==top&&old[4]==low&&group.getPaddingTop()==old[0]+top&&group.getPaddingBottom()==old[1]+low&&!group.getClipToPadding())return inset;
            if(prior!=null&&old!=null&&prior.getPaddingTop()==old[0]+old[3]&&prior.getPaddingBottom()==old[1]+old[4]){
                glassListPadding33(prior,old[0],old[1]);prior.setClipToPadding(old[2]!=0);
            }
            if(tag!=null)decor.setTag(0x7e024854,null);
            if(group!=null&&height<group.getHeight()/2){
                int pt=group.getPaddingTop(),pb=group.getPaddingBottom(),clip=group.getClipToPadding()?1:0;
                glassListPadding33(group,pt+top,pb+low);group.setClipToPadding(false);
                WeakReference ref=new WeakReference(group);
                int[] saved={pt,pb,clip,top,low};
                decor.setTag(0x7e024854,new Object[]{ref,saved});
                return inset;
            }
            return height;
        }catch(RuntimeException|LinkageError e){return height;}
    }
    public static void glassNav27(Activity a,boolean enabled,int color){
        if(!PageGlass257.sharedHost(a))return;
        try{
            Window w=a.getWindow();
            View decor=w.getDecorView();
            Object tag=decor.getTag(0x7e02484f);
            int current=w.getNavigationBarColor();
            int original=current;
            if(tag instanceof int[]){int[] saved=(int[])tag;if(current==saved[1])original=saved[0];}
            if(!enabled){
                if(original!=current)w.setNavigationBarColor(original);
                if(tag!=null)decor.setTag(0x7e02484f,null);
                return;
            }
            if(original>>>24!=255)return;
            boolean light=(decor.getSystemUiVisibility()&16)!=0;
            if(Build.VERSION.SDK_INT>=30){
                try {
                    Object controller=Window.class.getMethod("getInsetsController",new Class[0]).invoke(w,new Object[0]);
                    if(controller!=null)
                        light=(((Integer)Class.forName("android.view.WindowInsetsController").getMethod("getSystemBarsAppearance",new Class[0]).invoke(controller,new Object[0])).intValue()&16)!=0;
                }catch(Exception|LinkageError ex){}
            }
            color|=0xff000000;
            int ink=light?0xff000000:-1;
            if(!choiceReadable(ink,color,color)){
                color=choiceMix(original,color,214);
                if(!choiceReadable(ink,color,color))return;
            }
            if(color==current)return;
            w.setNavigationBarColor(color);
            if(w.getNavigationBarColor()==color)decor.setTag(0x7e02484f,new int[]{original,color});
        }catch(RuntimeException|LinkageError ex){}
    }
    private static int glassRadius17(Window w,Context c){
        if(Build.VERSION.SDK_INT<31||!glassFrost17(c)||!w.isFloating())return 0;
        try {
            if(!mayUseWindow260(w,c)||!glassMaySample24(c))return 0;
            android.content.res.TypedArray ar=w.getContext().obtainStyledAttributes(new int[]{0x1010058});
            boolean translucent;
            try {translucent=ar.getBoolean(0,false);}finally{ar.recycle();}
            if(!translucent)return 0;
            if(!Boolean.TRUE.equals(WindowManager.class.getMethod("isCrossWindowBlurEnabled",new Class[0]).invoke(w.getWindowManager(),new Object[0])))return 0;
            return glassRadius23((float)Math.min(80,PanelUi.dp(c,34)),glassStrength22(c));
        }catch(Exception|LinkageError ex){return 0;}
    }
    static void access$000(View v,int accent,boolean dark){inputs(v,accent,dark);}
    static Drawable splitFrost265(Context c,View v,int x,int y,int w,int h,int radius,int color){
        if(!glassOverlap258(v,x,y,w,h))return null;
        int rgb=color&0xffffff,alpha=color>>>24;
        if(alpha==255)return null;
        int opaque=rgb|0xff000000;int[] data=new int[]{opaque,alpha,0,radius};
        return glassBackdrop24(c,v,x,y,w,h,0,data,new Rect());
    }
    private static RippleDrawable ripple233(Context c,Drawable d,android.content.res.ColorStateList colors){
        Drawable mask=null;
        if(d instanceof InsetDrawable){
            colors=android.content.res.ColorStateList.valueOf((DialogColors.onAccent(primaryAccent(c))&0xffffff)|0x33000000);
        }else if(d instanceof ColorDrawable && ((ColorDrawable)d).getColor()>>>24==0){
            mask=PanelUi.round(c,-1,22);
            colors=android.content.res.ColorStateList.valueOf((actionTextAccent(c)&0xffffff)|0x33000000);
        }
        return new RippleDrawable(colors,d,mask);
    }
    private static View pickGlassSlider260(SeekBar seek){
        if(Build.VERSION.SDK_INT>=24)try{
            Class target=Class.forName("e.e.a.GlassMaterialSlider260");Class parameter=SeekBar.class;
            Object obj=target.getMethod("create",parameter).invoke(null,seek);
            if(obj instanceof View){View v=(View)obj;if(v.getParent()==null&&v.getId()==((View)seek).getId())return v;}
        }catch(Exception|LinkageError e){android.util.Log.w("nicoid-glass","Optional Expressive blur slider is unavailable",e);}
        return seek;
    }
    private static View pickGlassSegments281(RadioGroup group){
        if(Build.VERSION.SDK_INT>=24)try{
            Class target=Class.forName("e.e.a.GlassMaterialSegments281");Class parameter=RadioGroup.class;
            Object obj=target.getMethod("create",parameter).invoke(null,group);
            if(obj instanceof ViewGroup){ViewGroup v=(ViewGroup)obj;
                if(((View)v).getParent()==null&&v.getChildCount()==2&&((View)v).findViewById(0x7e024827)!=null&&((View)v).findViewById(0x7e024828)!=null)return v;
            }
        }catch(Exception|LinkageError e){android.util.Log.w("nicoid-glass","Optional Expressive glass style control is unavailable",e);}
        return group;
    }
    public static void glassPreview17(Context c){
        if(c==null)return;
        AlertDialog d=builder(c).setTitle(PanelUi.tr(c,"ガラス風表示のプレビュー","Glass appearance preview","玻璃風格預覽"))
            .setMessage(PanelUi.tr(c,"背景のぼかしと、縁の見え方を確認できます。","Compare the background blur and the edge.","確認背景模糊和邊緣效果。"))
            .setNegativeButton(PanelUi.tr(c,"閉じる","Close","關閉"),null).create();
        show(d);if(!glassEnabled17(c))glassApply17(d,true);
    }
    static boolean plainCoords263(View v,View root){
        for(int i=0;v!=null&&i<16;i++){
            if(v.getRotation()!=0f||v.getRotationX()!=0f||v.getRotationY()!=0f||v.getScaleX()!=1f||v.getScaleY()!=1f)return false;
            if(v==root)return true;
            ViewParent parent=v.getParent();v=parent instanceof View?(View)parent:null;
        }
        return false;
    }
    private static void glassClearLayer30(View v,boolean enabled){
        if(v==null)return;
        Drawable bg=v.getBackground();Object tag=v.getTag(0x7e024851);
        if(enabled){
            if(tag instanceof Object[]&&((Object[])tag)[1]==bg)return;
            Drawable clear=new ColorDrawable(0);glassSetView24(v,clear);v.setTag(0x7e024851,new Object[]{bg,clear});
        }else if(tag instanceof Object[]){
            Object[] a=(Object[])tag;if(bg==a[1])glassSetView24(v,(Drawable)a[0]);v.setTag(0x7e024851,null);
        }
    }
    public static void glassSearchBind36(Context c,View root){
        if(root==null)return;
        View text=root.findViewById(0x7f080086);if(text instanceof EditText)text.setTag(0x7e024863,Boolean.TRUE);
        if(!glassEnabled17(owner(c)))return;
        int[] ids={0x7f080187,0x7f080188,0x7f080189,0x7f08018a};
        for(int i=0;i<4;i++){
            View v=root.findViewById(ids[i]);if(v instanceof Spinner){Spinner s=(Spinner)v;s.setTag(0x7e02485b,Boolean.TRUE);ThemeChoice.spinner(s);glassSortInstall33(s);}
        }
    }
    static Window tokenDialog260(Activity a,IBinder token){
        if(token==null||glassStack257==null)return null;
        for(int i=glassStack257.size()-1;i>=0;i--){
            Dialog d=(Dialog)((WeakReference)glassStack257.get(i)).get();
            if(d==null||!d.isShowing()||owner(d.getContext())!=a)continue;
            Window w=d.getWindow();View v=w==null?null:w.peekDecorView();
            if(v!=null&&v.isAttachedToWindow()&&token==v.getWindowToken())return w;
        }
        return null;
    }
    static View glassCornerAmbient253(View v,AmbientCard217.Panel panel){
        Context c=owner(v.getContext());
        if(!glassHome24(c)||!glassPref27(c,"nicoid_glass_main_bars"))return null;
        View tab=VideoTabInlineController248.ambientTab37((Activity)c,v);
        if(tab==null||!tab.isShown())return null;
        Object t=tab.getTag(0x7e02484e);if(!(t instanceof Object[]))return null;
        Object[] info=(Object[])t;Object old=info[1];Drawable bg=tab.getBackground();
        if(bg!=old||bg==null)return null;
        if(bg instanceof AmbientCard217.Card){
            AmbientCard217.Card card=(AmbientCard217.Card)bg;if(!card.tabUnderlay253)return null;
            if(card.panel==panel){card.invalidateSelf();return tab;}
            bg=card.base;if(bg==null)return null;
        }
        AmbientCard217.Card card=new AmbientCard217.Card(tab,panel,bg,true,false);
        card.tabUnderlay253=true;glassSetView24(tab,card);bg.setCallback(card);info[1]=card;return tab;
    }
    public static void idSearchFooter297(AlertDialog d){
        if(d==null)return;
        try{
            if(!d.isShowing())return;Window w=d.getWindow();if(w==null)return;View root=w.peekDecorView();if(root==null)return;
            Button a=d.getButton(-1),b=d.getButton(-2);if(a==null||b==null||a==b)return;
            ViewParent p=((View)a).getParent(),q=((View)b).getParent();if(p!=q||!(p instanceof ViewGroup))return;
            ViewGroup g=(ViewGroup)p;if(g==root||g.getRootView()!=root||root.getBackground()==null)return;
            Drawable bg=g.getBackground();if(!(bg instanceof ColorDrawable))return;
            ColorDrawable color=(ColorDrawable)bg;int expected=DynamicTheme.dialogFooterColor(((View)a).getContext());
            if(color.getColor()==expected)((ColorDrawable)color.mutate()).setColor(0);
        }catch(RuntimeException|LinkageError e){}
    }
    public static int surface(Context context){
        int custom=CustomSurface119.color(context);if(custom!=0)return custom;
        Context c=owner(context);if(ThemeChoice.isAmoled(c))return 0xff000000;
        boolean dark=ThemeChoice.isNight(c);if(dark)return -0xe6e4e0;
        if(Build.VERSION.SDK_INT>=31&&PreferenceManager.getDefaultSharedPreferences(c).getBoolean("material_you_mode",false)){
            int id=c.getResources().getIdentifier(dark?"system_neutral1_900":"system_neutral1_50","color","android");
            if(id!=0)return c.getResources().getColor(id,c.getTheme());
        }
        return dark?-0xe6e4e0:-0x50506;
    }
    static boolean modalAudit260(Context c){
        if(!(c instanceof Activity))return false;
        String n=c.getClass().getName();
        return n.equals("com.sauzask.nicoid.NicoidVideoListActivity")||n.equals("com.sauzask.nicoid.NicoidVideoActivity")||
            n.equals("com.sauzask.nicoid.NicoidNicorepoActivity")||n.equals("com.sauzask.nicoid.NicoidVideoInfoActivity")||
            n.equals("com.sauzask.nicoid.NicoidUserVideoListActivity")||n.equals("com.sauzask.nicoid.NicoidRankingActivity")||
            n.equals("com.sauzask.nicoid.NicoidMylistGroupActivity")||n.equals("com.sauzask.nicoid.NicoidFavUserActivity")||
            n.equals("com.sauzask.nicoid.NicoidCacheManagerActivity")||n.equals("com.sauzask.nicoid.NicoidSetting")||n.equals("e.e.a.NicoliveActivity");
    }
    static int[] splitColors265(Context c,int text){
        boolean dark=ThemeChoice.isNight(c);int base=surface(c),alpha=dark?185:206;
        int b=choiceMix(base,0xff000000,alpha),w=choiceMix(base,-1,alpha);
        if(!choiceReadable(text,b,w)){
            alpha=239;b=choiceMix(base,0xff000000,alpha);w=choiceMix(base,-1,alpha);
            if(!choiceReadable(text,b,w)){alpha=255;if(!choiceReadable(text,base,base))base=choiceReadable(text,0xff000000,0xff000000)?0xff000000:-1;}
        }
        int min=dark?235:239;
        if(alpha<min){b=choiceMix(base,0xff000000,min);w=choiceMix(base,-1,min);if(choiceReadable(text,b,w))alpha=min;}
        int color=(base&0xffffff)|(alpha<<24);return new int[]{color,glassEdgeEnabled22(c)?glassEdge20(dark):0};
    }
    private static void glassTrack257(Dialog d){
        if(d==null||!d.isShowing())return;Window window=d.getWindow();if(window==null||!window.isFloating())return;
        Context c=owner(d.getContext());if(!(c instanceof Activity)||!glassEnabled17(c))return;
        java.util.ArrayList stack=glassStack257;if(stack==null){stack=new java.util.ArrayList();glassStack257=stack;}
        boolean existing=false;
        for(int i=stack.size()-1;i>=0;i--){
            Dialog old=(Dialog)((WeakReference)stack.get(i)).get();
            if(old==null||!old.isShowing())stack.remove(i);else if(old==d)existing=true;
        }
        if(!existing){if(stack.size()>=16)stack.remove(0);stack.add(new WeakReference(d));}
        View decor=window.getDecorView();if(decor.getTag(0x7e024871)==null)decor.setTag(0x7e024871,new WeakReference(window));
    }
    private static void glassSearchRows36(View v,int depth,int[] budget){
        if(depth>20||--budget[0]<0)return;
        String id=glassId17(v);
        if(("buttonPanel".equals(id)||"buttonPanelContainer".equals(id)||"buttonBarLayout".equals(id)||"buttonBar".equals(id)||"buttonPanelLayout".equals(id))
            &&v instanceof ViewGroup&&v.getBackground()!=null)glassSetView24(v,null);
        if(v instanceof Spinner&&glassSearchSpinner36(v)){glassSortInstall33((Spinner)v);glassSort33(v,false);return;}
        if(v instanceof ViewGroup&&!(v instanceof ListView)){ViewGroup g=(ViewGroup)v;for(int i=0;i<g.getChildCount();i++)glassSearchRows36(g.getChildAt(i),depth+1,budget);}
    }
    public static void glassControlClick20(View v){
        if(!(v instanceof CompoundButton))return;
        int id=v.getId();SharedPreferences.Editor e=GlassDraft264.edit(v);boolean checked=((CompoundButton)v).isChecked();
        if(id==0x7e02486b){e.putBoolean("nicoid_glass_normal_controls",checked).apply();return;}
        if(id==0x7e024825)e.putBoolean("nicoid_glass_fullscreen_controls",checked).apply();
        else if(id==0x7e024833){e.putBoolean("nicoid_glass_dialog_edge",checked).apply();glassRepaint21(GlassDraft264.controlRoot(v));}
        else if(id==0x7e024826){e.putBoolean("nicoid_glass_choice_dialogs",checked).apply();glassRepaint21(GlassDraft264.controlRoot(v));}
        else if(id==0x7e02484b||id==0x7e02484c)e.putBoolean(id==0x7e02484b?"nicoid_glass_side_menu":"nicoid_glass_main_bars",checked).apply();
        else if(checked&&(id==0x7e024827||id==0x7e024828))glassApplyStyle281(v,id,e);
    }
    private static View glassSettingList21(Context c,View root){
        if(!(c instanceof Activity)||!glassMaySample24(c))return null;
        Activity a=(Activity)c;if(a.isFinishing()||a.isDestroyed())return null;View v;
        if(c instanceof android.preference.PreferenceActivity&&"com.sauzask.nicoid.NicoidSetting".equals(c.getClass().getName()))v=((android.preference.PreferenceActivity)c).getListView();
        else{
            if(!modalAudit260(c))return null;v=a.findViewById(0x1020002);if(v==null)return null;
            if(!glassStatic24(v,0,new int[]{1000}))v=PageGlass257.mixed(v,glassVisibleList25(v,0,new int[]{1000},new Rect()));
        }
        return v!=null&&v.getRootView()!=root&&v.isAttachedToWindow()&&v.isHardwareAccelerated()?v:null;
    }
    private static void glassClear17(View v,int depth){
        if(depth>24||v.getVisibility()!=0)return;
        String id=glassId17(v);boolean list=v instanceof ListView;if(list)((ListView)v).setCacheColorHint(0);
        if(list||"content".equals(id)||"parentPanel".equals(id)||"topPanel".equals(id)||"contentPanel".equals(id)||"buttonPanel".equals(id)||"customPanel".equals(id)||"custom".equals(id)){
            Drawable bg=v.getBackground();if(bg instanceof ColorDrawable)v.setBackgroundColor(0);
            else if(bg instanceof GradientDrawable)((GradientDrawable)bg.mutate()).setColor(0);
        }
        if(v instanceof ViewGroup&&!list){ViewGroup g=(ViewGroup)v;for(int i=0;i<g.getChildCount();i++)glassClear17(g.getChildAt(i),depth+1);}
    }
    private static void secondaryButton233Base(Button b){
        Context c=((View)b).getContext();boolean dark=ThemeChoice.isNight(owner(c));int color=DialogColors.secondary(surface(c),dark);
        GradientDrawable background=new GradientDrawable();background.setColor(color);background.setCornerRadius(2*c.getResources().getDisplayMetrics().density);
        ((View)b).setTag("nicoid-range-control");((View)b).setBackgroundTintList(null);
        ((View)b).setBackground(new RippleDrawable(android.content.res.ColorStateList.valueOf((accent(c)&0xffffff)|0x33000000),new InsetDrawable(background,
            Math.round(3*c.getResources().getDisplayMetrics().density),Math.round(4*c.getResources().getDisplayMetrics().density),
            Math.round(3*c.getResources().getDisplayMetrics().density),Math.round(4*c.getResources().getDisplayMetrics().density)),null));
        ((View)b).setElevation(0f);b.setAllCaps(false);b.setTextColor(dark?-0x111112:-0xdfdedc);b.setTextSize(14f);
        int pad=Math.round(12*c.getResources().getDisplayMetrics().density),vert=Math.round(8*c.getResources().getDisplayMetrics().density);
        ((View)b).setPadding(pad,vert,pad,vert);b.setMinWidth(0);((View)b).setMinimumWidth(0);
        b.setMinHeight(Math.round(48*c.getResources().getDisplayMetrics().density));((View)b).setMinimumHeight(Math.round(48*c.getResources().getDisplayMetrics().density));
        b.setGravity(17);b.setIncludeFontPadding(true);b.setSingleLine(false);
    }
    public static void style(AlertDialog dialog){
        DialogInsets263.apply(dialog);if(glassAlready18(dialog))return;PressFeedback.dialog(dialog);
        if(dialog.getWindow()==null){CustomTheme119.dialog(dialog);return;}
        Context c=owner(dialog.getContext());int ac=accent(c);
        GradientDrawable background=new GradientDrawable();background.setColor(surface(c));background.setCornerRadius(24*c.getResources().getDisplayMetrics().density);
        Window w=dialog.getWindow();DialogShellPilot287.round(w,background);w.setBackgroundDrawable(background);
        int[] ids={-1,-2,-3};
        for(int i=0;i<3;i++){int id=ids[i];if(dialog.getButton(id)!=null)dialog.getButton(id).setTextColor(ac);}
        boolean dark=ThemeChoice.isNight(owner(c));
        UiTheme191.surface(dialog.getWindow().getDecorView());inputs(dialog.getWindow().getDecorView(),ac,dark);ListDividers191.tree(dialog.getWindow().getDecorView());
        int[] second={-1,-2,-3};
        for(int i=0;i<3;i++){int id=second[i];if(dialog.getButton(id)!=null){Button b=dialog.getButton(id);actionButton(b,id==-1);PressFeedback.force(b);}}
        DialogActions194.watch(dialog);FlatUi191.window(dialog);CustomTheme119.dialog(dialog);glassApply17(dialog,false);
    }
    public static void actionButton(Button b,boolean primary) {
        Context c=((View)b).getContext();int pad=PanelUi.dp(c,16);
        ((View)b).setTag("nicoid-dialog-action");b.setAllCaps(false);b.setTextSize(14f);b.setSingleLine(true);b.setGravity(17);b.setIncludeFontPadding(false);
        b.setMinWidth(PanelUi.dp(c,80));((View)b).setMinimumWidth(PanelUi.dp(c,80));b.setMinHeight(PanelUi.dp(c,48));((View)b).setMinimumHeight(PanelUi.dp(c,48));
        ((View)b).setPadding(pad,0,pad,0);((View)b).setElevation(0f);((View)b).setBackgroundTintList(null);
        Drawable bg=primary?new InsetDrawable(PanelUi.round(c,primaryAccent(c),22),0,PanelUi.dp(c,2),0,PanelUi.dp(c,2)):new ColorDrawable(0);
        ((View)b).setBackground(ripple233(c,bg,android.content.res.ColorStateList.valueOf((accent(c)&0xffffff)|0x33000000)));
        int[] empty;int[][] states;
        // All three allocations are non-null on successful completion; preserve
        // the exact original allocation/store order inside the constructor arguments.
        android.content.res.ColorStateList colors=new android.content.res.ColorStateList(
            (empty=new int[0])!=null&&(states=new int[2][])!=null&&(states[0]=new int[]{-0x101009e})!=null&&(states[1]=empty)!=null?states:null,
            new int[]{0xff75787f,primary?DialogColors.onAccent(primaryAccent(c)):actionTextAccent(c)});
        b.setTextColor(colors);
        ViewGroup.LayoutParams lp=((View)b).getLayoutParams();if(lp!=null){
            lp.height=PanelUi.dp(c,48);lp.width=primary?Math.max(PanelUi.dp(c,80),(int)b.getPaint().measureText(b.getText().toString())+pad*2):-2;
            if(lp instanceof LinearLayout.LayoutParams){LinearLayout.LayoutParams l=(LinearLayout.LayoutParams)lp;l.weight=0f;l.gravity=16;l.leftMargin=PanelUi.dp(c,4);}
            ((View)b).setLayoutParams(lp);
        }
        if(((View)b).getParent() instanceof LinearLayout)((LinearLayout)((View)b).getParent()).setGravity(0x800015);
    }

    public static void glassLiveRestore43(LinearLayout parent){
        if(parent==null)return;Object tag=((View)parent).getTag(0x7e02485f);if(!(tag instanceof Object[]))return;Object[] t=(Object[])tag;
        ((View)parent).setTag(0x7e02485f,null);
        FrameLayout frame=(FrameLayout)t[0];LinearLayout wrap=(LinearLayout)t[1];View[] nodes=(View[])t[2];LinearLayout.LayoutParams[] lp=(LinearLayout.LayoutParams[])t[3];ListView list=(ListView)t[4];View bar=(View)t[5];int[] info=(int[])t[6];Drawable[] draws=(Drawable[])t[7];
        frame.removeView(wrap);
        for(int i=0;i<nodes.length;i++){wrap.removeView(nodes[i]);parent.addView(nodes[i],info[0]+i,lp[i]);}
        View last=nodes[nodes.length-1];if(last.getBackground()==draws[2])glassSetView24(last,draws[0]);
        if(bar.getBackground()==draws[3])glassSetView24(bar,draws[1]);
        FrameLayout.LayoutParams bp=(FrameLayout.LayoutParams)bar.getLayoutParams();bp.bottomMargin=info[2];bar.setLayoutParams(bp);
        ((View)list).setPadding(((View)list).getPaddingLeft(),((View)list).getPaddingTop(),((View)list).getPaddingRight(),info[1]);
    }
    private static void glassUnderlines34(View outer,boolean enabled){
        if(!(outer instanceof LinearLayout))return;View a=((LinearLayout)outer).getChildAt(0);if(!(a instanceof HorizontalScrollView))return;
        View b=((HorizontalScrollView)a).getChildAt(0);if(!(b instanceof LinearLayout))return;LinearLayout row=(LinearLayout)b;
        int count=row.getChildCount(),delta=enabled?PanelUi.dp(outer.getContext(),4):0;
        Object tag=((View)row).getTag(0x7e024856);
        if(tag instanceof int[]){int[] t=(int[])tag;if(t[0]==count&&t[1]==delta)return;}else if(!enabled)return;
        for(int i=0;i<count;i++){
            View line=row.getChildAt(i).findViewWithTag("tab-underline");if(line==null)continue;
            Object old=line.getTag(0x7e024857);float y=line.getTranslationY(),base=old instanceof float[]&&y==((float[])old)[1]?((float[])old)[0]:y;
            float target=base-delta;if(target!=y)line.setTranslationY(target);
            line.setTag(0x7e024857,enabled?new float[]{base,target}:null);
        }
        ((View)row).setTag(0x7e024856,enabled?new int[]{count,delta}:null);
    }
    public static boolean glassAlready18(Dialog d) {
        try {
            if (!(d instanceof Dialog) || !d.isShowing()) return false;
            Window w = d.getWindow();
            if (w == null) return false;
            View v = w.getDecorView();
            Object tag = v.getTag(0x7e024818);
            return tag != null && tag == v.getBackground();
        } catch (RuntimeException | LinkageError ex) {return false;}
    }
    public static void glassDrawerSlide31(View v,float position) {
        if (v == null || v.getId() != 0x7f0800de || Float.isNaN(position)) return;
        boolean moved = position > 0f;
        boolean has = v.getTag(0x7e02484d) != null;
        if (moved == has) {
            if (moved) DrawerGlassD4.moved(v);
            return;
        }
        Context c=owner(v.getContext());
        if (c instanceof Activity) glassDrawerDraw31((Activity)c,v,moved,Math.min(1f,position));
    }
    public static boolean glassManagesAnimation18(Dialog d) {
        if (!(d instanceof AlertDialog) || !d.isShowing()) return false;
        try {
            Context c = owner(d.getContext());
            Window w = d.getWindow();
            if (c==null || w==null || !w.isFloating() || !glassEnabled17(c)) return false;
            View v = w.getDecorView().findViewById(0x1020002);
            return v != null && glassSafe17(v,0,new int[]{512});
        } catch (RuntimeException | LinkageError ex) {return false;}
    }
    private static boolean glassNative17(Window w,int radius) {
        if (Build.VERSION.SDK_INT<31) return false;
        try {
            java.lang.reflect.Method m=Window.class.getMethod("setBackgroundBlurRadius",new Class[]{Integer.TYPE});
            Integer boxed=Integer.valueOf(radius);
            m.invoke(w,new Object[]{boxed});
            return true;
        } catch (Exception | LinkageError ex) {return false;}
    }
    private static View glassNativeMenu24(View v,int depth,int[] budget) {
        if(depth>12||--budget[0]<0||v.getVisibility()!=0)return null;
        String name=v.getClass().getName();
        if(v instanceof ListView && (name.equals("android.widget.MenuPopupWindow$MenuDropDownListView")
                || name.equals("androidx.appcompat.widget.MenuPopupWindow$MenuDropDownListView")
                || name.equals("d.b.q.w$a") || menuAdapter262((ListView)v)))return v;
        if(v instanceof ViewGroup) {
            ViewGroup g=(ViewGroup)v;
            for(int i=0;i<g.getChildCount();i++){
                View found=glassNativeMenu24(g.getChildAt(i),depth+1,budget);
                if(found!=null)return found;
            }
        }
        return null;
    }
    private static View glassParent257(Dialog d) {
        java.util.ArrayList list=glassStack257;
        if(list!=null){
            Context c=owner(d.getContext());
            boolean after=false;
            for(int i=list.size()+(-1);i>=0;i--){
                Dialog dialog=(Dialog)((WeakReference)list.get(i)).get();
                if(dialog==null)continue;
                if(dialog==d){after=true;continue;}
                if(!after||!dialog.isShowing()||c!=owner(dialog.getContext()))continue;
                Window w=dialog.getWindow();
                if(w==null)continue;
                View v=w.getDecorView();
                if(v.getVisibility()==0)return v;
            }
        }
        return null;
    }
    static boolean glassTopOwner7(View root,View child,View a,View b){
        if(root==null||child==null)return false;
        int depth=24, budget=256;
        while(root!=child){
            if(--depth<=0)return false;
            ViewParent p=child.getParent();
            if(!(p instanceof ViewGroup))return false;
            ViewGroup g=(ViewGroup)p;
            int count;
            if(g instanceof LinearLayout&&((LinearLayout)g).getOrientation()==1){
                count=g.indexOfChild(child);
                if(count<0)return false;
            }else count=g.getChildCount();
            for(int i=0;i<count;i++){
                if(--budget<=0)return false;
                View v=g.getChildAt(i);
                if(v==null||v==child||v==a||v==b||v.getVisibility()!=0)continue;
                Object t=v.getTag();
                if(!"nicoid-tab-layout-spacer".equals(t)&&!"nicoid-video-tabs".equals(t))return false;
            }
            child=g;
        }
        return true;
    }
    static View glassVisibleList25(View v,int depth,int[] budget,Rect rect) {
        if(depth>24||--budget[0]<0||!v.isShown()||v.getAlpha()<=0f||!v.getGlobalVisibleRect(rect))return null;
        if(v instanceof ListView && (v.getId()==0x7f0800e5||"com.sauzask.nicoid.NicoidListView".equals(v.getClass().getName())) && glassStatic24(v,0,new int[]{550}))return v;
        if(v instanceof ViewGroup){
            ViewGroup g=(ViewGroup)v;
            for(int i=g.getChildCount()-1;i>=0;i--){
                View found=glassVisibleList25(g.getChildAt(i),depth+1,budget,rect);
                if(found!=null)return found;
            }
        }
        return null;
    }
    static boolean ownedPopup262(View popup,View content,Activity a){
        if(popup==null||popup==content||!popup.isAttachedToWindow()||!popup.isShown())return false;
        String name=popup.getClass().getName();
        if(!name.equals("android.widget.PopupWindow$PopupDecorView")&&!name.equals("android.widget.PopupWindow$PopupBackgroundView")&&!name.equals("android.widget.PopupWindow$PopupViewContainer"))return false;
        if(content==null||!content.isAttachedToWindow())return false;
        Display d=content.getDisplay(),p=popup.getDisplay();
        if(d==null||p==null||d.getDisplayId()!=p.getDisplayId())return false;
        IBinder at=content.getApplicationWindowToken(), wt=content.getWindowToken();
        if(at==null&&wt==null)return false;
        IBinder t=popup.getApplicationWindowToken();
        if(t!=null&&(t==at||t==wt))return true;
        ViewGroup.LayoutParams lp=popup.getLayoutParams();
        if(!(lp instanceof WindowManager.LayoutParams))return false;
        t=((WindowManager.LayoutParams)lp).token;
        return t!=null&&(t==at||t==wt||tokenDialog260(a,t)!=null);
    }
    static View popupSource260(Activity a,View v){
        Object tag=v.getTag(0x7e025782);
        if(tag!=null)return anchoredSource263(a,v,tag);
        View root=v.getRootView();
        Window w=tokenDialog260(a,popupToken260(root));
        if(w==null)return glassSettingList21(a,root);
        if(!glassMaySample24(a)||!mayUseWindow260(w,a))return null;
        View decor=w.peekDecorView();
        if(decor==null||decor==root||!decor.isShown()||!decor.isHardwareAccelerated())return null;
        Display d=decor.getDisplay(),vd=v.getDisplay();
        if(d==null||vd==null||d.getDisplayId()!=vd.getDisplayId()||d.getRotation()!=vd.getRotation())return null;
        Rect dr=glassSortScreenRect253(decor),vr=glassSortScreenRect253(v),vis=new Rect();
        decor.getWindowVisibleDisplayFrame(vis);
        if(vr.isEmpty()||!dr.contains(vr)||!vis.contains(vr))return null;
        return decor;
    }
    static View anchoredSource263(Activity a,View v,Object tag){
        if(!(tag instanceof WeakReference)||!glassMaySample24(a))return null;
        Object obj=((WeakReference)tag).get();
        if(!(obj instanceof View))return null;
        View source=(View)obj;
        Window w=a.getWindow();
        if(w==null)return null;
        View root=source.getRootView();
        if(root!=w.peekDecorView()){
            w=tokenDialog260(a,root.getWindowToken());
            if(w==null)return null;
        }
        if(!mayUseWindow260(w,a))return null;
        View decor=w.peekDecorView();
        if(decor==null||source.getRootView()!=decor||!source.isAttachedToWindow()||!source.isShown()||!decor.isHardwareAccelerated())return null;
        View popup=v.getRootView();
        if(!ownedPopup262(popup,decor,a))return null;
        Display d=decor.getDisplay(),vd=v.getDisplay();
        if(d==null||vd==null||d.getDisplayId()!=vd.getDisplayId()||d.getRotation()!=vd.getRotation())return null;
        if(!plainCoords263(decor,decor)||!plainCoords263(v,popup))return null;
        Rect vr=glassSortScreenRect253(v),dr=glassSortScreenRect253(decor),vis=new Rect();
        decor.getWindowVisibleDisplayFrame(vis);
        if(vr.isEmpty()||!dr.contains(vr)||!vis.contains(vr))return null;
        return glassStatic24(decor,0,new int[]{1000})?decor:null;
    }
    private static int glassDrawerX31(View v,int x,float slide){
        int offset=Math.round(v.getWidth()*(1f-slide));
        ViewGroup.LayoutParams lp=v.getLayoutParams();
        if(!(lp instanceof DrawerLayout.LayoutParams))return x;
        boolean right=(Gravity.getAbsoluteGravity(((DrawerLayout.LayoutParams)lp).a,v.getLayoutDirection())&7)==5;
        if(right)offset=-offset;
        return x+offset;
    }
    private static void glassBar27(View v,boolean enabled,int color,int alpha,int edge,int kind){
        if(v==null)return;
        Drawable background=v.getBackground(),original=glassBarOriginal27(v,background);
        Object tag=v.getTag(0x7e02484e);
        if(!enabled){
            if(tag instanceof Object[]){
                if(background!=original)glassSetView24(v,original);
                v.setTag(0x7e02484e,null);v.setTag(0x7e02485d,null);v.setTag(0x7e02485e,null);
            }
            return;
        }
        if(tag instanceof Object[]){
            Object[] data=(Object[])tag;
            int[] colors=(int[])data[2];
            if(data[1]==background&&colors[0]==color&&colors[1]==alpha&&colors[2]==edge&&colors[3]==kind)return;
        }
        GradientDrawable bg=new GradientDrawable();
        bg.setColor((alpha<<24)|(color&0xffffff));
        int radius=PanelUi.dp(v.getContext(),13);
        float top=kind==1?0:radius,bottom=kind==2?0:radius;
        bg.setCornerRadii(new float[]{top,top,top,top,bottom,bottom,bottom,bottom});
        if(edge!=0)bg.setStroke(Math.max(1,PanelUi.dp(v.getContext(),1)),edge);
        int inset=kind==0?PanelUi.dp(v.getContext(),4):0;
        Drawable chosen=inset==0?bg:new InsetDrawable(bg,inset,0,inset,0);
        chosen=SelectionSurface263.wrap(v,chosen);
        glassSetView24(v,chosen);
        v.setTag(0x7e02485d,bg);v.setTag(0x7e02485e,null);
        v.setTag(0x7e02484e,new Object[]{original,chosen,new int[]{color,alpha,edge,kind}});
    }
    public static void glassBars27(Activity a,View unused,View tabs){
        boolean shared=PageGlass257.sharedHost(a);
        if(tabs==null||!shared&&(!"nicoid-video-tabs".equals(tabs.getTag())||!PageGlass257.host(a,true)))return;
        try{
            boolean enabled=glassPref27(a,"nicoid_glass_main_bars");
            int color=0,alpha=0,edge=0,kind=0;
            boolean playback=false;
            if(enabled){
                boolean dark=ThemeChoice.isNight(a);
                color=surface(a);
                int ink=DialogColors.ink(dark);
                alpha=dark?185:206;
                if(!choiceReadable(ink,choiceMix(color,0xff000000,alpha),choiceMix(color,-1,alpha)))alpha=222;
                edge=glassEdgeEnabled22(a)?(dark?0x35ffffff:0x26000000):0;
                int place=enabled?MultiTabPlacement.layout(MultiTabPlacement.prefs(a)):-1;
                kind=(place==0||place==4)?1:(place==1||place==5)?2:0;
                playback=enabled&&PageGlass257.playback(a);
                if(playback){
                    color=surface(a);
                    alpha=dark?155:183;
                    if(!choiceReadable(ink,choiceMix(color,0xff000000,alpha),choiceMix(color,-1,alpha)))alpha=dark?175:207;
                }
            }
            glassBar27(tabs,enabled,color,alpha,edge,kind);
            Button button=VideoTabInlineController248.infoGlassButton35(a);
            if(!playback||button==null)glassAmbientClear37(tabs);
            glassUnderlines34(tabs,enabled);
            glassInfoButton35(button,enabled);
        }catch(RuntimeException|LinkageError ex){}
    }
    public static void glassDrawerInset35(Activity a,View first,View second,int kind){
        if(!PageGlass257.sharedHost(a))return;
        try {
            View v=a.findViewById(0x7f0800f2);
            if(!(v instanceof ListView)||v.getHeight()<=0)return;
            ListView list=(ListView)v;
            Object tag=((View)list).getTag(0x7e024859);
            int[] data=tag instanceof int[]?(int[])tag:null;
            int original=data!=null&&((View)list).getPaddingTop()==data[1]?data[0]:((View)list).getPaddingTop();
            if(kind==1&&first!=null&&second!=null&&first.isShown()&&second.isShown()){
                int[] xy=new int[2],f=new int[2],s=new int[2];
                v.getLocationOnScreen(xy);first.getLocationOnScreen(f);second.getLocationOnScreen(s);
                int limit=Math.min(Math.max(0,Math.max(f[1]+first.getHeight(),s[1]+second.getHeight())-xy[1]),first.getHeight()+second.getHeight());
                int top=limit+original;
                if(top==((View)list).getPaddingTop()&&data==null)return;
                if(data!=null&&data[1]==top&&top==((View)list).getPaddingTop()&&list.getClipToPadding())return;
                glassListPadding33(list,top,((View)list).getPaddingBottom());
                int clip=data!=null?data[2]:(list.getClipToPadding()?1:0);
                list.setClipToPadding(true);
                ((View)list).setTag(0x7e024859,new int[]{original,top,clip});
            }else if(data!=null){
                glassListPadding33(list,original,((View)list).getPaddingBottom());
                list.setClipToPadding(data[2]!=0);
                ((View)list).setTag(0x7e024859,null);
            }
        }catch(RuntimeException|LinkageError ex){}
    }
    static boolean cropGeometry261(View decor,View source,Drawable owned,Rect pad,int[] geo,int[] prev) {
        if(!source.isAttachedToWindow()||!source.isShown()||!source.isHardwareAccelerated()||source==decor)return false;
        Display a=decor.getDisplay(),b=source.getDisplay();
        if(a==null||b==null||a.getDisplayId()!=b.getDisplayId()||a.getRotation()!=b.getRotation())return false;
        Rect bounds=owned.getBounds();
        int w=decor.getWidth(),h=decor.getHeight(),x=0,y=0;
        if(!bounds.isEmpty()){
            x=bounds.left;y=bounds.top;w=bounds.right;h=bounds.bottom;
            if(x<0||y<0||w>decor.getWidth()||h>decor.getHeight())return false;
        }else if(prev[2]>=24){x=prev[5];y=prev[6];w-=prev[7];h-=prev[8];}
        geo[5]=x;geo[6]=y;geo[7]=decor.getWidth()-w;geo[8]=decor.getHeight()-h;
        geo[2]=w-x-pad.left-pad.right;geo[3]=h-y-pad.top-pad.bottom;
        if(geo[2]<24||geo[3]<24)return false;
        decor.getLocationOnScreen(geo);int ox=geo[0],oy=geo[1];
        source.getLocationOnScreen(geo);
        geo[0]=ox-geo[0]+x+pad.left;
        geo[1]=oy-geo[1]+y+pad.top;
        geo[4]=a.getRotation();
        return geo[0]<source.getWidth()&&geo[1]<source.getHeight()&&geo[0]>-geo[2]&&geo[1]>-geo[3];
    }
    static void glassBlend23(int[] pixels,int[] original,int strength) {
        if(strength>=100)return;
        if(strength<=0){System.arraycopy(original,0,pixels,0,pixels.length);return;}
        int inverse=100-strength;
        for(int i=0;i<pixels.length;i++){
            int a=pixels[i],b=original[i];
            int r=(((a>>>16)&255)*strength+((b>>>16)&255)*inverse+50)/100;
            int g=(((a>>>8)&255)*strength+((b>>>8)&255)*inverse+50)/100;
            int blue=((a&255)*strength+(b&255)*inverse+50)/100;
            pixels[i]=0xff000000|(r<<16)|(g<<8)|blue;
        }
    }
    private static void glassBox22(int[] src,int[] dst,int width,int height,int radius,boolean horizontal) {
        int rows=horizontal?height:width;
        int cols=horizontal?width:height;
        int stride=horizontal?1:width;
        int kernel=radius*2+1;
        for(int row=0;row<rows;row++){
            int base=horizontal?row*width:row;
            int r=0,g=0,b=0;
            for(int i=-radius;i<=radius;i++){
                int value=src[Math.min(cols-1,Math.max(0,i))*stride+base];
                r+=(value>>>16)&255;g+=(value>>>8)&255;b+=value&255;
            }
            for(int i=0;i<cols;i++){
                dst[i*stride+base]=0xff000000|((r/kernel)<<16)|((g/kernel)<<8)|(b/kernel);
                int old=src[Math.max(0,i-radius)*stride+base];
                int next=src[Math.min(cols-1,i+radius+1)*stride+base];
                r+=((next>>>16)&255)-((old>>>16)&255);
                g+=((next>>>8)&255)-((old>>>8)&255);
                b+=(next&255)-(old&255);
            }
        }
    }
    private static Drawable glassCompose258(Context context,View source,int x,int y,int width,int height,int dim,int[] info,Rect padding,boolean bar,boolean modal) {
        Context c=owner(context);
        int max=Math.max(width,height);
        if(modalAudit260(c)){android.util.DisplayMetrics metrics=c.getResources().getDisplayMetrics();max=Math.max(max,Math.max(metrics.widthPixels,metrics.heightPixels));}
        float scale=Math.min(1f,416f/max);
        float size=PanelUi.dp(context,34)*scale*.6f;
        int strength=info[3];
        int radius=Math.min(22,Math.max(1,modal?glassModalRadius258(size,strength):glassRadius23(size,strength)));
        int border=radius*2;
        int w=(int)Math.ceil(width*scale)+border*2,h=(int)Math.ceil(height*scale)+border*2;
        Bitmap bitmap=Bitmap.createBitmap(w,h,Bitmap.Config.ARGB_8888);
        Canvas canvas=new Canvas(bitmap);
        canvas.drawColor(info[0]|0xff000000);
        int saved=canvas.save();canvas.translate(border-x*scale,border-y*scale);canvas.scale(scale,scale);
        if(!modal||glassClip258(canvas,source))PageGlass257.drawSource(source,canvas);
        canvas.restoreToCount(saved);
        if(!modal)canvas.drawColor(dim<<24);
        int[] pixels=new int[w*h],scratch=new int[w*h];
        bitmap.getPixels(pixels,0,w,0,0,w,h);
        glassBox22(pixels,scratch,w,h,radius,true);
        glassBox22(scratch,pixels,w,h,radius,false);
        glassBox22(pixels,scratch,w,h,radius,true);
        glassBox22(scratch,pixels,w,h,radius,false);
        if(!modal&&info[3]<100){bitmap.getPixels(scratch,0,w,0,0,w,h);glassBlend23(pixels,scratch,info[3]);}
        bitmap.setPixels(pixels,0,w,0,0,w,h);
        BitmapShader shader=new BitmapShader(bitmap,Shader.TileMode.CLAMP,Shader.TileMode.CLAMP);
        Matrix matrix=new Matrix();float inv=1f/scale;matrix.setScale(inv,inv);float shift=-border/scale;matrix.postTranslate(shift,shift);shader.setLocalMatrix(matrix);
        PaintDrawable layer=new PaintDrawable();layer.setCornerRadius(bar?0:PanelUi.dp(context,24));layer.getPaint().setFilterBitmap(true);layer.getPaint().setShader(shader);
        Drawable face;
        if(bar)face=glassPlate27(info[0],info[1],info[2],context);
        else {int color=info[0],alpha=info[1],edge=info[2];Rect empty=new Rect();face=modal?glassModalFace259(context,info,empty):glassFace17(context,color,alpha,edge,empty);}
        LayerDrawable result=new LayerDrawable(new Drawable[]{layer,face});
        if((padding.left|padding.top|padding.right|padding.bottom)!=0)return new InsetDrawable(result,padding.left,padding.top,padding.right,padding.bottom);
        return result;
    }
    public static void glassSort33(View v,boolean ignored) {
        if(!(v instanceof Spinner)||v.getTag(0x7e02485a)==null)return;
        Spinner spinner=(Spinner)v;
        try {
            Context c=owner(spinner.getContext());
            if(!(c instanceof Activity)||spinner.getWidth()<24||!spinner.isAttachedToWindow())return;
            Drawable current=spinner.getPopupBackground();
            Object tag=spinner.getTag(0x7e024855);
            Object[] state=tag instanceof Object[]?(Object[])tag:null;
            Drawable original=state!=null&&state[1]==current?(Drawable)state[0]:current;
            if(!glassEnabled17(c)){
                if(original!=current)spinner.setPopupBackgroundDrawable(original);
                if(tag!=null)spinner.setTag(0x7e024855,null);
                return;
            }
            if(spinner.getTag(0x7e02485b)!=null)glassPlain36(spinner.getSelectedView());
            boolean dark=ThemeChoice.isNight(c);
            int edge=glassEdgeEnabled22(c)?glassEdge20(dark):0;
            if(state!=null&&state[1]==current&&((Integer)state[2]).intValue()==edge)return;
            Rect pad=new Rect();
            if(original!=null) original.getPadding(pad);
            Drawable replacement=glassFace17(c,surface(c),glassTint23(dark,0),edge,pad);
            spinner.setPopupBackgroundDrawable(replacement);
            if(spinner.getPopupBackground()==replacement)spinner.setTag(0x7e024855,new Object[]{original,replacement,Integer.valueOf(edge)});
        }catch(RuntimeException|LinkageError e){}
    }
    private static Bitmap glassSortCrop253(Bitmap bitmap,Rect whole,Rect crop,float scale) {
        int width=Math.max(1,(int)Math.ceil(crop.width()*scale));
        int height=Math.max(1,(int)Math.ceil(crop.height()*scale));
        Bitmap out=Bitmap.createBitmap(width,height,Bitmap.Config.ARGB_8888);
        try {
            float sx=(float)bitmap.getWidth()/whole.width(),sy=(float)bitmap.getHeight()/whole.height();
            float dx=(float)width/(crop.width()*sx),dy=(float)height/(crop.height()*sy);
            Matrix matrix=new Matrix();
            matrix.setScale(dx,dy);
            matrix.postTranslate(-(crop.left-whole.left)*sx*dx,-(crop.top-whole.top)*sy*dy);
            new Canvas(out).drawBitmap(bitmap,matrix,new Paint(2));
            return out;
        } catch(Throwable t) {out.recycle();throw t;}
    }
    private static Object[] glassSortGeometry253(View list) {
        if(!(list instanceof ListView)||!list.isAttachedToWindow()||!list.isShown())return null;
        Object tag=list.getTag(0x7e024865);
        Object ref=tag instanceof WeakReference?((WeakReference)tag).get():null;
        if(!(ref instanceof Spinner))return null;
        View spinner=(View)ref;
        Context c=owner(spinner.getContext());
        if(!(c instanceof Activity)||!spinner.isAttachedToWindow()||!spinner.isShown()||!glassEnabled17(c)||!glassMaySample24(c))return null;
        return SortPopupGeometry287.resolve(list,spinner,(Activity)c,glassStrength22(c));
    }
    public static void glassSortPane38(ViewGroup group,Spinner spinner) {
        if(!(group instanceof ListView)||spinner==null)return;
        Context c=owner(spinner.getContext());
        if(!(c instanceof Activity)||!glassEnabled17(c)||!glassMaySample24(c))return;
        if(group.getTag(0x7e024865)!=null)return;
        group.setTag(0x7e024865,new WeakReference<Spinner>(spinner));
        UiDialogs$0 hook=new UiDialogs$0();
        group.setTag(0x7e024866,hook);
        group.addOnLayoutChangeListener(hook);
        group.addOnAttachStateChangeListener(hook);
        glassSortQueue38(group);
    }
    public static void glassAmbient37(View v,int[] samples) {
        if(v==null)return;
        Context c=owner(v.getContext());
        if(!glassHome24(c)||!glassPref27(c,"nicoid_glass_main_bars"))return;
        v=VideoTabInlineController248.ambientTab37((Activity)c,v);if(v==null)return;
        if(samples==null||samples.length<2){glassAmbientClear37(v);return;}
        if(!v.isShown())return;
        Object g=v.getTag(0x7e02485d),state=v.getTag(0x7e02484e);
        if(!(g instanceof GradientDrawable)||!(state instanceof Object[]))return;
        Object[] a=(Object[])state;if(a[1]!=v.getBackground())return;
        int[] base=(int[])a[2];boolean night=ThemeChoice.isNight(c);int weight=night?76:50;
        int first=samples[0],last=samples[samples.length-1];if((first|last)==0)return;
        int left=choiceMix(first&0xf8f8f8,base[0],weight),right=choiceMix(last&0xf8f8f8,base[0],weight);
        if(!choiceReadable(DialogColors.ink(night),left,right))return;
        int alpha=base[1]<<24;left=(left&0xffffff)|alpha;right=(right&0xffffff)|alpha;
        Object prev=v.getTag(0x7e02485e);
        if(prev instanceof int[]&&((int[])prev)[0]==left&&((int[])prev)[1]==right)return;
        int[] colors={left,right};GradientDrawable d=(GradientDrawable)g;
        GradientDrawable.Orientation orientation=GradientDrawable.Orientation.LEFT_RIGHT;
        if(d.getOrientation()!=orientation)d.setOrientation(orientation);
        d.setColors(colors);v.setTag(0x7e02485e,colors);
    }
    static void glassUndoHud263(LinearLayout row,TextView action) {
        if(row==null||action==null)return;
        if(Build.VERSION.SDK_INT<26)return;
        try{
            Context c=((View)row).getContext();if(!glassPref27(c,"nicoid_glass_main_bars"))return;
            View child=row.getChildAt(0);if(!(child instanceof TextView))return;
            TextView message=(TextView)child;
            int ink=message.getCurrentTextColor(),actionInk=action.getCurrentTextColor(),base=surface(c)|0xff000000;
            boolean night=ThemeChoice.isNight(c);int alpha=night?185:206;
            int lo=choiceMix(base,0xff000000,alpha),hi=choiceMix(base,-1,alpha);
            if(!choiceReadable(ink,lo,hi)||!choiceReadable(actionInk,lo,hi)){
                int l=choiceMix(base,0xff000000,221),h=choiceMix(base,-1,221);
                if(choiceReadable(ink,l,h)&&choiceReadable(actionInk,l,h)){lo=l;hi=h;alpha=221;}
            }
            if(!choiceReadable(ink,lo,hi)){
                ink=night?-1:0xff000000;int alt=night?0xff000000:-1;
                if(!choiceReadable(ink,lo,hi)){
                    if(choiceReadable(alt,lo,hi))ink=alt;
                    else{if(!choiceReadable(ink,base,base))ink=alt;alpha=255;lo=base;hi=lo;}
                }
            }
            if(!choiceReadable(actionInk,lo,hi))actionInk=ink;
            GradientDrawable d=PanelUi.round(c,(alpha<<24)|(base&0xffffff),12);
            if(glassEdgeEnabled22(c))d.setStroke(Math.max(1,PanelUi.dp(c,1)),glassEdge20(night));
            glassSetView24(row,d);
            if(ink!=message.getCurrentTextColor())message.setTextColor(ink);
            if(actionInk!=action.getCurrentTextColor())action.setTextColor(actionInk);
        }catch(RuntimeException x){}catch(LinkageError x){}
    }
    static void cropGlass264(View v) {
        Object t=v.getTag(0x7e024830);if(!(t instanceof Object[])||!v.isAttachedToWindow())return;
        Object[] a=(Object[])t;if(a.length!=9)return;
        Dialog dialog=(Dialog)((WeakReference)a[5]).get();Window w=(Window)a[2];
        if(dialog==null||!dialog.isShowing()||w!=dialog.getWindow()||w.peekDecorView()!=v)return;
        try {
            Drawable owned=ownedBackdrop261(v);
            if(owned==null){glassDetach21(v);return;}
            Rect padding=(Rect)a[3];int[] kinds=(int[])a[4],prior=(int[])a[6],next=(int[])a[8];
            View src=(View)((WeakReference)a[0]).get();Context c=v.getContext();
            boolean stale=src==null||!src.isAttachedToWindow();
            boolean allowed=!stale&&mayUseWindow260(w,c)&&glassMaySample24(c);
            if(allowed&&a[7] instanceof WeakReference){Object parent=((WeakReference)a[7]).get();allowed=parent instanceof Window&&mayUseWindow260((Window)parent,c);}
            Drawable bg;
            if(allowed&&cropGeometry261(v,src,owned,padding,next,prior)) {
                if(next[0]==prior[0]&&next[1]==prior[1]&&next[2]==prior[2]&&next[3]==prior[3]&&next[4]==prior[4])return;
                bg=glassBackdrop257(c,src,next[0],next[1],next[2],next[3],glassSampleDim26(c,w),kinds,padding);
                Rect check=new Rect();bg.getPadding(check);if(!padding.equals(check))return;
                System.arraycopy(next,0,prior,0,9);
            } else {
                if(stale)glassDetach21(v);
                if(prior[2]<24)return;
                bg=glassFace17(c,kinds[0],kinds[1],kinds[2],padding);prior[2]=0;
            }
            DialogShellPilot287.round(w,bg);w.setBackgroundDrawable(bg);v.setTag(0x7e024818,bg);
        }catch(RuntimeException x){}catch(LinkageError x){}
    }
    public static void glassSortPopup37(View v) {
        if(!(v instanceof ListView))return;v.setTag(0x7e024868,null);
        Bitmap bitmap=null;Object[] state=null;
        try {
            Object[] geometry=glassSortGeometry253(v);Object tag=v.getTag(0x7e024867);
            Object[] prior=tag instanceof Object[]?(Object[])tag:null;
            if(geometry!=null&&prior!=null&&glassSortSameGeometry253((Object[])prior[2],geometry)
                &&(prior[4]==null||prior[4]==v.getBackground()))return;
            glassSortReset253(v);if(geometry==null)return;
            Rect rect=(Rect)geometry[4];float scale=Math.min(1f,416f/Math.max(rect.width(),rect.height()));
            bitmap=Bitmap.createBitmap(Math.max(1,(int)Math.ceil(rect.width()*scale)),Math.max(1,(int)Math.ceil(rect.height()*scale)),Bitmap.Config.ARGB_8888);
            Object[] items=new Object[7];items[0]=new WeakReference(v);items[1]=bitmap;items[2]=geometry;items[3]=Float.valueOf(scale);items[5]=v.getBackground();
            state=items;v.setTag(0x7e024867,state);
            SortPopupGeometry287.copy(geometry,bitmap,new UiDialogs$0(state),new android.os.Handler(android.os.Looper.getMainLooper()));
        }catch(RuntimeException|LinkageError ignored){
            if(bitmap!=null)bitmap.recycle();if(state!=null&&v.getTag(0x7e024867)==state)glassSortReset253(v);
        }
    }
    static void paintGlass264(Dialog dialog,boolean force,View panel) {
        if(dialog==null||Build.VERSION.SDK_INT<26||!dialog.isShowing()||glassAlready18(dialog))return;
        try {
            Context c=owner(dialog.getContext());if(c==null||!force&&!glassEnabled17(c))return;
            Window w=dialog.getWindow();if(w==null||!w.isFloating())return;
            glassTrack257(dialog);View decor=w.getDecorView();View root=decor.findViewById(0x1020002);
            if(root==null||!glassSafe17(root,0,new int[]{512}))return;
            decor.setTag(0x7e024864,new WeakReference(w));
            Drawable original=decor.getBackground();if(original==null)return;
            Rect padding=new Rect();original.getPadding(padding);
            if((padding.left|padding.top|padding.right|padding.bottom)<0)return;
            boolean night=ThemeChoice.isNight(c);int base=surface(c);int ink=DialogColors.ink(night);
            View source=null;boolean parent=false;
            if(mayUseWindow260(w,c)) {
                source=glassParent257(dialog);
                if(source==null)source=glassSettingList21(c,decor);
                else{parent=true;if(!glassMaySample24(c))source=null;}
            }
            int strength=glassStrength22(c);int radius;
            if(parent||source!=null&&!PageGlass257.preferNative(source)&&modalAudit260(c))radius=0;
            else radius=glassRadius17(w,c);
            boolean sample=radius==0&&source!=null&&strength>0;
            int tint=glassTint23(night,radius>0||sample?strength:0);
            int lo=choiceMix(base,0xff000000,tint),hi=choiceMix(base,-1,tint);
            if(!choiceReadable(ink,lo,hi)){
                tint=249;lo=choiceMix(base,0xff000000,tint);hi=choiceMix(base,-1,tint);
                if(!choiceReadable(ink,lo,hi))return;
            }
            int edge=glassEdgeEnabled22(c)?glassEdge20(night):0;
            Drawable bg=glassFace17(c,base,tint,edge,padding);
            Rect check=new Rect();bg.getPadding(check);if(!padding.equals(check))return;
            if(!modalAudit260(c)&&(original.getMinimumWidth()!=bg.getMinimumWidth()||original.getMinimumHeight()!=bg.getMinimumHeight()))return;
            if(radius>0&&!glassNative17(w,radius)){
                sample=source!=null&&strength>0;
                if(!sample)bg=glassFace17(c,base,Math.max(tint,glassTint20(night,false)),edge,padding);
            }
            DialogShellPilot287.round(w,bg);w.setBackgroundDrawable(bg);decor.setTag(0x7e024818,bg);
            if(panel!=null)glassClearPanel257(panel);
            else{glassClear17(root,0);glassDialogControls36(root);}
            if(sample)glassBind22(dialog,w,decor,source,padding,base,tint,edge,strength);
        }catch(RuntimeException ignored){}catch(LinkageError ignored){}
    }
    private static void glassBind22(Dialog dialog,Window w,View target,View source,Rect rect,int a,int b,int c,int d){
        glassDetach21(target);
        UiDialogs$0 listener=new UiDialogs$0(target,true);
        int[] values=new int[]{a,b,c,d};
        WeakReference dialogRef=new WeakReference(dialog);
        Object[] data=new Object[9];
        data[0]=new WeakReference(source);
        data[7]=source.getTag(0x7e024871);
        data[1]=listener;
        data[2]=w;
        data[3]=rect;
        data[4]=values;
        data[5]=dialogRef;
        data[6]=new int[9];
        data[8]=new int[9];
        target.setTag(0x7e024830,data);
        target.addOnAttachStateChangeListener(listener);
        target.addOnLayoutChangeListener(listener);
        glassCrop22(target);
        target.postDelayed(listener,64L);
    }
    public static void glassFindOverflow24(Activity a){
        if(a==null||a.isFinishing()||a.isDestroyed())return;
        try{
            View root=a.getWindow().getDecorView();
            Object views=Class.forName("android.view.inspector.WindowInspector").getMethod("getGlobalWindowViews",new Class[0]).invoke(null,new Object[0]);
            if(!(views instanceof java.util.List))return;
            for(Object item:(java.util.List)views){
                if(!(item instanceof View))continue;
                View v=(View)item;
                if(!ownedPopup262(v,root,a))continue;
                View menu=glassNativeMenu24(v,0,new int[]{180});
                if(menu!=null)wirePopup262(menu,a);
            }
        }catch(Exception|LinkageError ex){}
    }
    private static int glassInfoRaise37(View decor,Button button,int height){
        View row=InfoSplitLayout265.row(button);
        Object tag=decor.getTag(0x7e02485c);
        Object[] data=tag instanceof Object[]?(Object[])tag:null;
        View prior=data!=null?(View)((WeakReference)data[0]).get():null;
        if(row!=null&&(!row.isAttachedToWindow()||row.getHeight()<=0||!(row.getLayoutParams() instanceof LinearLayout.LayoutParams)))row=null;
        if(prior!=null&&prior!=row&&prior.getLayoutParams() instanceof LinearLayout.LayoutParams){
            LinearLayout.LayoutParams lp=(LinearLayout.LayoutParams)prior.getLayoutParams();
            int[] saved=(int[])data[1];
            if(lp.topMargin==saved[1]){
                lp.topMargin=saved[0];prior.setLayoutParams(lp);
            }
            prior.setTranslationY(((Float)data[2]).floatValue());
            data=null;
        }
        if(row!=null&&height>0){
            LinearLayout.LayoutParams lp=(LinearLayout.LayoutParams)row.getLayoutParams();
            boolean same=data!=null&&prior==row;
            int[] values=same?(int[])data[1]:null;
            int original=same&&lp.topMargin==values[1]?values[0]:lp.topMargin;
            float oldTranslation=same?((Float)data[2]).floatValue():row.getTranslationY();
            int h=row.getHeight();
            int top=original-h;
            if(lp.topMargin!=top){lp.topMargin=top;row.setLayoutParams(lp);}
            if(row.getTranslationY()!=oldTranslation-height)row.setTranslationY(oldTranslation-height);
            if(!same||values[1]!=top)decor.setTag(0x7e02485c,new Object[]{new WeakReference(row),new int[]{original,top},Float.valueOf(oldTranslation)});
            return h;
        }
        if(tag!=null)decor.setTag(0x7e02485c,null);
        return 0;
    }
    public static Activity feedAppOverflowOwner259(View v){
        if(!(v instanceof androidx.appcompat.widget.ActionMenuPresenter$d)||Build.VERSION.SDK_INT<19||!v.isAttachedToWindow())return null;
        Object c=owner(v.getContext());
        if(!(c instanceof Activity))c=TabRoutes228.foreground.get();
        if(!(c instanceof com.sauzask.nicoid.NicoidNicorepoActivity))return null;
        Activity a=(Activity)c;
        if(a.isFinishing()||a.isDestroyed())return null;
        Intent intent=a.getIntent();
        if(intent==null||intent.getBooleanExtra("nicoid_custom_rankings",false))return null;
        View root=v.getRootView();
        Window w=a.getWindow();
        if(w==null||root!=w.getDecorView())return null;
        return a;
    }
    public static void glassSettings20(Context context){
        if(context==null)return;
        AlertDialog.Builder builder=builder(context);
        Context c=builder.getContext();
        LinearLayout content=new LinearLayout(c);
        content.setOrientation(1);
        int horizontal=PanelUi.dp(c,18),bottom=PanelUi.dp(c,8);
        ((View)content).setPadding(horizontal,0,horizontal,bottom);
        ScrollView scroll=new ScrollView(c);
        scroll.addView(content);
        SharedPreferences prefs=PreferenceManager.getDefaultSharedPreferences(context);
        boolean fullscreen=false;
        try{fullscreen=prefs.getBoolean("nicoid_glass_fullscreen_controls",false);}catch(ClassCastException ex){}
        UiDialogs$0 listener=new UiDialogs$0();
        CompoundButton full=glassCheck20(c,PanelUi.tr(c,"全画面の操作バー","Fullscreen controls","全螢幕控制列"),0x7e024825,fullscreen);
        CompoundButton dialog=glassCheck20(c,PanelUi.tr(c,"ダイアログ","Dialogs","對話框"),0x7e024826,glassEnabled17(context));
        content.addView(full);content.addView(dialog);GlassSwitch288.bind(full,listener);GlassSwitch288.bind(dialog,listener);
        CompoundButton normal=glassCheck20(c,PanelUi.tr(c,"通常再生の操作バー","Normal playback controls","一般播放控制列"),0x7e02486b,glassPref27(context,"nicoid_glass_normal_controls"));
        content.addView(normal,1);GlassSwitch288.bind(normal,listener);
        CompoundButton side=glassCheck20(c,PanelUi.tr(c,"サイドメニュー","Side menu","側邊選單"),0x7e02484b,glassPref27(context,"nicoid_glass_side_menu"));
        CompoundButton tabs=glassCheck20(c,PanelUi.tr(c,"タブバー","Tab bar","分頁列"),0x7e02484c,glassPref27(context,"nicoid_glass_main_bars"));
        content.addView(side);content.addView(tabs);GlassSwitch288.bind(side,listener);GlassSwitch288.bind(tabs,listener);
        TextView subtitle=new TextView(c);
        subtitle.setText(PanelUi.tr(c,"ダイアログ・サイドメニューの表示効果","Dialog and side menu effect","對話框與側邊選單效果"));
        content.addView(subtitle);
        RadioGroup radio=new RadioGroup(c);
        RadioButton lite=glassRadio20(c,PanelUi.tr(c,"軽量","Lightweight","輕量"),0x7e024827);
        RadioButton frosted=glassRadio20(c,PanelUi.tr(c,"すりガラス","Frosted glass","磨砂玻璃"),0x7e024828);
        radio.addView(lite);radio.addView(frosted);
        boolean frost=glassFrost17(context);
        radio.check(frost?((View)frosted).getId():((View)lite).getId());
        ((View)lite).setOnClickListener(listener);((View)frosted).setOnClickListener(listener);
        content.addView(pickGlassSegments281(radio));
        CompoundButton edge=glassCheck20(c,PanelUi.tr(c,"ガラスの縁取り","Glass edge","玻璃邊緣"),0x7e024833,glassEdgeEnabled22(context));
        content.addView(edge);GlassSwitch288.bind(edge,listener);
        TextView label=new TextView(c);
        SeekBar strength=new SeekBar(c);
        strength.setId(0x7e024834);
        strength.setMax(100);strength.setProgress(glassStrength22(context));strength.setEnabled(frost);
        strength.setMinimumHeight(PanelUi.dp(c,48));
        strength.setContentDescription(PanelUi.tr(c,"ぼかしの強さ","Blur strength","模糊強度"));
        strength.setTag(0x7e024836,label);
        strength.setOnSeekBarChangeListener(listener);
        glassSeekLabel22(label,strength.getProgress());content.addView(label);
        content.addView(SliderCompat277.decorateDefault(pickGlassSlider260(strength),listener,55));
        TextView note=new TextView(c);
        note.setText(PanelUi.tr(c,"タブバーは一覧が透ける半透明表示です。ぼかしはダイアログ・サイドメニューに適用されます。","The list shows through the tab bar. Blur applies to dialogs and the side menu.","分頁列採透明顯示，模糊套用於對話框與側邊選單。"));
        content.addView(note);
        builder.setTitle(PanelUi.tr(c,"ガラス風表示","Glass appearance","玻璃風格"));
        builder.setView(scroll);
        AlertDialog d=GlassDraft264.finish(builder);
        show(d);
        if(d.getWindow()!=null)d.getWindow().getDecorView().setTag(0x7e024832,new WeakReference(d));
    }
    public static void glassLiveNav41(LinearLayout root,ListView list){
        if(root==null||list==null||!(((View)list).getParent() instanceof FrameLayout))return;
        FrameLayout frame=(FrameLayout)((View)list).getParent();
        if(((View)frame).getParent()!=root||((View)root).getTag(0x7e02485f)!=null)return;
        Context c=((View)root).getContext();
        if(!glassPref27(c,"nicoid_glass_main_bars"))return;
        View nav=root.findViewWithTag("nicoid-live-navigation");
        View refresh=frame.findViewWithTag("nicoid-live-bottom-refresh");
        if(nav==null||nav.getParent()!=root||refresh==null||refresh.getParent()!=frame||!(refresh.getLayoutParams() instanceof FrameLayout.LayoutParams))return;
        int start=root.indexOfChild(frame)+1;
        int count=root.indexOfChild(nav)-start+1;
        if(start<=0||count<1||count>2)return;
        View[] views=new View[count];
        LinearLayout.LayoutParams[] params=new LinearLayout.LayoutParams[count];
        int total=0;
        for(int i=0;i<count;i++){
            View v=root.getChildAt(start+i);
            if(!(v.getLayoutParams() instanceof LinearLayout.LayoutParams)||v.getVisibility()!=0)return;
            LinearLayout.LayoutParams lp=(LinearLayout.LayoutParams)v.getLayoutParams();
            if(lp.height<=0||lp.weight!=0f||lp.topMargin<0||lp.bottomMargin<0)return;
            views[i]=v;params[i]=lp;
            total+=lp.height+lp.topMargin+lp.bottomMargin;
        }
        FrameLayout.LayoutParams refreshParams=(FrameLayout.LayoutParams)refresh.getLayoutParams();
        int oldBottom=((View)list).getPaddingBottom();
        int oldMargin=refreshParams.bottomMargin;
        Drawable oldNav=nav.getBackground(),oldRefresh=refresh.getBackground();
        boolean dark=ThemeChoice.isNight(c);
        int alpha=dark?185:206;
        int color=surface(c),ink=DialogColors.ink(dark);
        if(!choiceReadable(ink,choiceMix(color,0xff000000,alpha),choiceMix(color,-1,alpha)))alpha=222;
        int fill=(alpha<<24)|(color&0xffffff);
        int edge=dark?0x35ffffff:0x26000000;
        GradientDrawable navBg=PanelUi.round(c,fill,10);
        GradientDrawable refreshBg=new GradientDrawable();
        refreshBg.setShape(1);refreshBg.setColor(fill);
        if(glassEdgeEnabled22(c)){
            int stroke=Math.max(1,PanelUi.dp(c,1));
            navBg.setStroke(stroke,edge);refreshBg.setStroke(stroke,edge);
        }
        LinearLayout overlay=new LinearLayout(c);
        overlay.setOrientation(1);
        for(int i=0;i<count;i++){
            root.removeView(views[i]);overlay.addView(views[i],new LinearLayout.LayoutParams(params[i]));
        }
        frame.addView(overlay,new FrameLayout.LayoutParams(-1,-2,80));
        refreshParams.bottomMargin=oldMargin+total;
        refresh.setLayoutParams(refreshParams);
        ((View)list).setPadding(((View)list).getPaddingLeft(),((View)list).getPaddingTop(),((View)list).getPaddingRight(),oldBottom+total);
        glassSetView24(nav,navBg);glassSetView24(refresh,refreshBg);
        ((View)root).setTag(0x7e02485f,new Object[]{frame,overlay,views,params,list,refresh,new int[]{start,oldBottom,oldMargin},new Drawable[]{oldNav,oldRefresh,navBg,refreshBg}});
    }
    public static void glassSortCopy38(Object[] state,int result){
        if(state==null)return;
        Bitmap original=(Bitmap)state[1];
        Object owner=((WeakReference)state[0]).get();
        Bitmap image=null;
        boolean installed=false;
        try{
            if(!(owner instanceof ListView))return;
            ListView list=(ListView)owner;
            if(((View)list).getTag(0x7e024867)!=state)return;
            Object[] old=(Object[])state[2];
            Object[] geometry=glassSortGeometry253(list);
            if(result!=0||!glassSortSameGeometry253(old,geometry)||list.getBackground()!=state[5]){
                glassSortReset253(list);
                if(geometry!=null&&((View)list).getTag(0x7e024869)==null){
                    ((View)list).setTag(0x7e024869,Boolean.TRUE);glassSortQueue38(list);
                }
                return;
            }
            Context context=(Context)geometry[0];
            Rect whole=(Rect)geometry[4],crop=(Rect)geometry[5];
            float scale=((Float)state[3]).floatValue();
            int strength=((Integer)geometry[9]).intValue();
            image=glassSortCrop253(original,whole,crop,scale);
            int width=image.getWidth(),height=image.getHeight();
            int radius=Math.min(22,Math.max(1,glassRadius23(scale*PanelUi.dp(context,34)*0.6f,strength)));
            int size=width*height;
            int[] pixels=new int[size],work=new int[size];
            image.getPixels(pixels,0,width,0,0,width,height);
            glassBox22(pixels,work,width,height,radius,true);glassBox22(work,pixels,width,height,radius,false);
            glassBox22(pixels,work,width,height,radius,true);glassBox22(work,pixels,width,height,radius,false);
            if(strength<100){image.getPixels(work,0,width,0,0,width,height);glassBlend23(pixels,work,strength);}
            image.setPixels(pixels,0,width,0,0,width,height);
            Matrix matrix=new Matrix();matrix.setScale((float)crop.width()/width,(float)crop.height()/height);
            BitmapShader shader=new BitmapShader(image,Shader.TileMode.CLAMP,Shader.TileMode.CLAMP);shader.setLocalMatrix(matrix);
            PaintDrawable paint=new PaintDrawable();paint.setCornerRadius(PanelUi.dp(context,24));
            paint.getPaint().setFilterBitmap(true);paint.getPaint().setShader(shader);
            boolean dark=ThemeChoice.isNight(context);
            int color=surface(context),alpha=glassTint23(dark,strength);
            if(!choiceReadable(DialogColors.ink(dark),choiceMix(color,0xff000000,alpha),choiceMix(color,-1,alpha)))alpha=249;
            int edge=glassEdgeEnabled22(context)?glassEdge20(dark):0;
            LayerDrawable layer=new LayerDrawable(new Drawable[]{paint,glassFace17(context,color,alpha,edge,new Rect())});
            ViewParent parent=((View)list).getParent();
            Object[] parents=new Object[10];state[6]=parents;
            for(int i=0;i<5&&parent instanceof View;i++){
                View view=(View)parent;
                Drawable bg=view.getBackground();
                if(SortPopupGeometry287.clearParent(list,view,bg)){
                    int idx=i*2;parents[idx]=view;parents[idx+1]=bg;glassSetView24(view,null);
                }
                parent=view.getParent();
            }
            list.setCacheColorHint(0);state[4]=layer;glassSetView24(list,layer);
            installed=list.getBackground()==layer;
        }catch(RuntimeException|LinkageError e){}finally{
            original.recycle();
            if(!installed&&image!=null)image.recycle();
            if(!installed&&owner instanceof View&&((View)owner).getTag(0x7e024867)==state)glassSortReset253((View)owner);
        }
    }

}
