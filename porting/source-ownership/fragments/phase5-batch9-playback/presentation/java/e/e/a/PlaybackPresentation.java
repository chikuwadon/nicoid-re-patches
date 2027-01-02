package e.e.a;
import android.graphics.*;
import android.app.Activity;
import android.view.ViewParent;
import android.view.ViewGroup;
import android.widget.*;
import java.util.WeakHashMap;
import android.view.View;
import android.view.MotionEvent;
import java.lang.ref.WeakReference;
/** Current portrait state and exact geometry fragment, no enclosing donor. */
final class PlaybackPresentation {
    private static final float LANDSCAPE_HEIGHT_PER_WIDTH=.5625f;
    private static final WeakHashMap<View,Integer> originalHeights=new WeakHashMap<>();
    private static final WeakHashMap<View,Boolean> portraitSurfaces=new WeakHashMap<>();
    private static final WeakHashMap<Activity,PortraitMode> modes=new WeakHashMap<>();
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
    static int ambientChildIndex(ViewGroup group,View child){
        while(child!=null&&child!=group){ViewParent parent=child.getParent();if(parent==group)return group.indexOfChild(child);child=parent instanceof View?(View)parent:null;}return -1;
    }
    private static void fit(View v){ViewGroup.LayoutParams p=v.getLayoutParams();if(p!=null&&(p.width!=-1||p.height!=-1)){p.width=-1;p.height=-1;v.setLayoutParams(p);}}
    private static void fitComments(View v){ViewGroup.LayoutParams p=v.getLayoutParams();if(p instanceof ViewGroup.MarginLayoutParams){ViewGroup.MarginLayoutParams m=(ViewGroup.MarginLayoutParams)p;if(m.leftMargin!=0||m.rightMargin!=0){m.leftMargin=0;m.rightMargin=0;v.setLayoutParams(m);}}fit(v);}
    static float miniRatio(Object state){Object video=null;if(state instanceof MiniSession225.Session)video=PlaybackSession.get(((MiniSession225.Session)state).owner,"a0");else if(state instanceof DirectBackground235.State){android.app.Service service=((DirectBackground235.State)state).service;if(service!=null)video=PlaybackSession.get(service,"e");}float ratio=ratioOf(video);return ratio>1f?ratio:LANDSCAPE_HEIGHT_PER_WIDTH;}
    static float ratioOf(Object candidate){if(!(candidate instanceof View))return 0;try{Media3VideoPlayer p=Dev139.player((View)candidate);return p==null?0:p.presentationRatio();}catch(ReflectiveOperationException|RuntimeException ignored){return 0;}}
    private static PortraitMode modeFor(Activity a){return modes.get(a);}
    private static void restoreHeight(View v){Integer h=originalHeights.remove(v);if(h==null||v==null)return;ViewGroup.LayoutParams p=v.getLayoutParams();if(p!=null&&p.height!=h){p.height=h;v.setLayoutParams(p);}}
    static void shortsHeader(Activity a,LinearLayout bar){View b=ShortsChrome274.button(a,"back");String text=PanelUi.tr(a,"戻る","Back","返回");b.setContentDescription(text);ControlChrome270.tooltip(b,text);b.setOnClickListener(v->a.finish());int side=PanelUi.dp(a,48);bar.addView(b,new LinearLayout.LayoutParams(side,side));PressFeedback.apply(b);}
    static void shortsRanking(Activity a,ModernShorts.State s,ModernShorts.Home h,View view){if(!(view.getParent() instanceof FrameLayout))return;FrameLayout parent=(FrameLayout)view.getParent();String text=PanelUi.tr(a,"取得済みショート","Loaded Shorts","已載入的短片");View b=ShortsChrome274.button(a,"ranking");b.setContentDescription(text);ControlChrome270.tooltip(b,text);b.setOnClickListener(v->ShortsBrowser.showOrder(a,s,h));int side=PanelUi.dp(a,48);parent.addView(b,new FrameLayout.LayoutParams(side,side,0x800013));PressFeedback.apply(b);}
    static void shortsSearch(EditText e){ShortsChrome274.prepareQuery(e);e.setHint(PanelUi.tr(((View)e).getContext(),"ショート動画を検索","Search Shorts","搜尋短影片"));}
    private static void show(View root,String name){View v=PortraitTimeline213.find(root,name);if(v!=null&&v.getVisibility()!=View.VISIBLE)v.setVisibility(View.VISIBLE);}
    private static final class RankingButton extends View {
        private final Paint paint=new Paint(1);
        RankingButton(Activity a){super(a);paint.setColor(UiDialogs.accent(a));paint.setStyle(Paint.Style.STROKE);paint.setStrokeWidth(PanelUi.dp(a,2));}
        @Override protected void onDraw(Canvas canvas){int unit=PanelUi.dp(getContext(),6);float left=getWidth()/2f-unit*2;float bottom=getHeight()/2f+unit*2;
            canvas.drawRect(left,bottom-unit*2,left+unit,bottom,paint);
            canvas.drawRect(left+1.5f*unit,bottom-unit*4,left+2.5f*unit,bottom,paint);
            canvas.drawRect(left+unit*3,bottom-unit*3,left+unit*4,bottom,paint);
        }
    }

    static ViewGroup ambientHost(View root,View child,ViewGroup fallback){PortraitMode m=normalPortraitMode(root);View f=m==null?null:m.frame.get();if(!(f instanceof ViewGroup))return fallback;ViewGroup g=(ViewGroup)f;return ambientChildIndex(g,child)<0?fallback:g;}
    static boolean back(Activity a){PortraitMode m=modes.get(a);if(m==null||!m.fullscreen)return false;toggleFullscreen(a,m,a.findViewById(0x1020002));return true;}
    // Compiler-only signatures: existing high-risk portrait and fullscreen methods retained at runtime.
    private static PortraitMode normalPortraitMode(View root){android.content.Context ctx=root.getContext();while(!(ctx instanceof Activity)&&ctx instanceof android.content.ContextWrapper){android.content.Context next=((android.content.ContextWrapper)ctx).getBaseContext();if(next==ctx)return null;ctx=next;}if(!(ctx instanceof Activity))return null;Activity a=(Activity)ctx;PortraitMode mode=modes.get(a);View f=mode==null?null:mode.frame.get();return f!=null&&!(mode.ratio<=1f)&&f.isShown()&&a.getResources().getConfiguration().orientation==1&&!ModernShorts.active(a)?mode:null;}
    private static void toggleFullscreen(Activity a,PortraitMode m,View root){
        if(m==null)return;boolean fullscreen=!m.fullscreen;View decor=a.getWindow().getDecorView();View tabs=PortraitTimeline213.find(root,"tabinfo"),details=PortraitTimeline213.find(root,"info");
        if(fullscreen){m.systemUi=decor.getSystemUiVisibility();m.orientation=a.getRequestedOrientation();m.windowFullscreen=(a.getWindow().getAttributes().flags&1024)!=0;m.tabs=tabs==null?8:tabs.getVisibility();m.details=details==null?8:details.getVisibility();if(tabs!=null)tabs.setVisibility(8);if(details!=null)details.setVisibility(8);a.setRequestedOrientation(1);a.getWindow().addFlags(1024);decor.setSystemUiVisibility(m.systemUi|4096|2|4);}
        else{if(tabs!=null)tabs.setVisibility(m.tabs);if(details!=null)details.setVisibility(m.details);if(!m.windowFullscreen)a.getWindow().clearFlags(1024);decor.setSystemUiVisibility(m.systemUi);a.setRequestedOrientation(m.orientation);}
        m.fullscreen=fullscreen;Object o=PlayerGestures219.owner(a);if(o!=null)update(o,a,root);
    }

    static boolean pictureBounds(View root,Rect out){PortraitMode mode=normalPortraitMode(root);View frame=mode==null?null:mode.frame.get();if(frame==null||!(root.getParent() instanceof View))return false;View parent=(View)root.getParent();frame.getLocationOnScreen(mode.framePosition);parent.getLocationOnScreen(mode.ambientPosition);fitBounds(out,mode.framePosition[0]-mode.ambientPosition[0],mode.framePosition[1]-mode.ambientPosition[1],frame.getWidth(),frame.getHeight(),mode.ratio);return !out.isEmpty();}
    static void normalShort(Activity a,ModernShorts.State s){s.normalPresentation=true;View root=a.findViewById(0x1020002);if(s.controlsListener!=null){root.getViewTreeObserver().removeOnPreDrawListener(s.controlsListener);s.controlsListener=null;}if(s.listener!=null){root.getViewTreeObserver().removeOnGlobalLayoutListener(s.listener);s.listener=null;}ShortsPlayer276.exit(a);if(s.bar!=null)s.bar.setVisibility(8);show(root,"tabinfo");show(root,"statuslay");View video=PortraitTimeline213.find(root,"videoLayout");if(video!=null&&video.getLayoutParams()!=null&&video.getLayoutParams().height==-1){video.getLayoutParams().height=Math.round(root.getWidth()*9f/16f);video.requestLayout();}View controller=PortraitTimeline213.find(root,"controller");if(controller!=null&&controller.getLayoutParams() instanceof ViewGroup.MarginLayoutParams){ViewGroup.MarginLayoutParams p=(ViewGroup.MarginLayoutParams)controller.getLayoutParams();p.bottomMargin=0;controller.setLayoutParams(p);}Object o=PlayerGestures219.owner(a);if(o!=null)update(o,a,root);}

    static boolean touch(Activity a,MotionEvent e){
        PortraitMode mode=modes.get(a);View frame=mode==null?null:mode.frame.get();
        if(frame==null||!frame.isShown()||mode.fullscreen||ModernShorts.active(a))return false;
        switch(e.getActionMasked()){
            case MotionEvent.ACTION_DOWN:
                if(mode.bounds==null)mode.bounds=new Rect();
                mode.tracking=frame.getGlobalVisibleRect(mode.bounds)&&mode.bounds.contains((int)e.getRawX(),(int)e.getRawY())
                        &&e.getRawY()>mode.bounds.top+PanelUi.dp(a,56)&&e.getRawY()<mode.bounds.bottom-PanelUi.dp(a,56);
                mode.startX=e.getRawX();mode.startY=e.getRawY();return false;
            case MotionEvent.ACTION_UP:
                if(!mode.tracking)return false;
                mode.tracking=false;float dy=e.getRawY()-mode.startY;
                if(Math.abs(dy)<PanelUi.dp(a,72)||Math.abs(dy)<Math.abs(e.getRawX()-mode.startX)*1.5f||mode.compact==(dy<0))return false;
                mode.compact=dy<0;Object owner=PlayerGestures219.owner(a);if(owner!=null)update(owner,a,a.findViewById(0x1020002));return true;
            case MotionEvent.ACTION_CANCEL:case MotionEvent.ACTION_POINTER_DOWN:mode.tracking=false;return false;
            default:return false;
        }
    }
    static void update(Object owner,Activity a,View root){
        boolean portrait=root.getResources().getConfiguration().orientation==1;
        View frame=PortraitTimeline213.find(root,"videoLayout");
        if(!portrait||ModernShorts.active(a)||PlayerGestures219.flag(owner,"x0")){
            modes.remove(a);originalHeights.remove(frame);return;
        }
        if(CastControls218.current(owner)){
            modes.remove(a);restoreHeight(frame);show(root,"statuslay");show(root,"viewctrllay");show(root,"viewbutton");show(root,"controller");return;
        }
        float ratio=ratioOf(PlaybackSession.get(owner,"a0"));
        if(ratio<=1f){if(ratio>0){modes.remove(a);restoreHeight(frame);}return;}
        if(frame==null||!(frame.getParent() instanceof View))return;
        View parent=(View)frame.getParent();int width=parent.getWidth(),height=parent.getHeight();if(width<=0||height<=0)return;
        PortraitMode mode=modes.get(a);if(mode==null||mode.frame.get()!=frame){mode=new PortraitMode(frame);modes.put(a,mode);}
        mode.ratio=ratio;
        if(!mode.fullscreen){if(mode.compact)height=Math.round(width*LANDSCAPE_HEIGHT_PER_WIDTH);else height=Math.min(Math.round(width*ratio),Math.round(height*.7f));}
        ViewGroup.LayoutParams lp=frame.getLayoutParams();if(lp!=null&&height>0&&lp.height!=height){if(!originalHeights.containsKey(frame))originalHeights.put(frame,lp.height);lp.height=height;frame.setLayoutParams(lp);}
        View comments=PortraitTimeline213.find(frame,"commentlay");if(comments!=null){fitComments(comments);CommentVisuals.fullViewport(comments);}
        View button=PortraitTimeline213.find(root,"fullscbutton");
        if(button!=null&&mode.button.get()!=button){mode.button=new WeakReference<>(button);button.setOnClickListener(ignored->toggleFullscreen(a,modeFor(a),root));}
        View video=PortraitTimeline213.find(frame,"video_view");
        if(video!=null&&video.getParent() instanceof View){
            fit((View)video.getParent());fit(video);
            if(portraitSurfaces.put(video,Boolean.TRUE)==null)try{
                java.lang.reflect.Method m=video.getClass().getMethod("setMeasureBasedOnAspectRatioEnabled",boolean.class);
                Object[] args=new Object[1];args[0]=Boolean.valueOf(false);m.invoke(video,args);
            }catch(ReflectiveOperationException ignored){}
        }
    }
}
