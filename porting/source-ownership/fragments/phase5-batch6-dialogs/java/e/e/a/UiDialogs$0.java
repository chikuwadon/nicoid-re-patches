package e.e.a;
import android.app.Activity;
import android.content.Context;
import android.view.View;
import android.view.MotionEvent;
import android.view.PixelCopy;
import android.preference.Preference;
import android.widget.AbsListView;
import android.widget.SeekBar;
import androidx.drawerlayout.widget.DrawerLayout;
import java.lang.ref.WeakReference;
/** Current multifunction listener. The existing synthetic D8 identity and
 * LambdaMethod forwarding metadata are retained on the approved runtime. */
public final class UiDialogs$0 implements Runnable, PixelCopy.OnPixelCopyFinishedListener,
        DrawerLayout.d, Preference.OnPreferenceClickListener, View.OnClickListener,
        View.OnTouchListener, View.OnAttachStateChangeListener, View.OnLayoutChangeListener,
        SeekBar.OnSeekBarChangeListener {
    private boolean dialogCrop261;
    public final AbsListView.OnScrollListener f$0;
    public final AbsListView f$1;
    private Object[] glassCopy38;
    private WeakReference overflow24;
    public UiDialogs$0(){this(null,null);}
    public UiDialogs$0(Activity owner){this();overflow24=new WeakReference(owner);}
    public UiDialogs$0(View view){this();overflow24=new WeakReference(view);}
    public UiDialogs$0(View view,boolean crop){this(view);dialogCrop261=crop;}
    public UiDialogs$0(AbsListView.OnScrollListener listener,AbsListView list){f$0=listener;f$1=list;}
    public UiDialogs$0(Object[] copy){this();glassCopy38=copy;}
    private static void forwardDrawer29(View v,boolean opened) {
        if(v!=null) {
            Context c=UiDialogs.owner(v.getContext());
            if(c instanceof Activity) UiDialogs.glassDrawer27((Activity)c,v,opened);
        }
    }
    public static void installDrawer29(Activity activity) {
        if(activity==null) return;
        try {
            if(!UiDialogs.drawerHost289(activity)) return;
            View found=activity.findViewById(0x7f080084);
            if(!(found instanceof DrawerLayout)) return;
            DrawerLayout drawer=(DrawerLayout)found;
            View view=drawer;
            if(view.getTag(0x7e024850)!=null) return;
            UiDialogs$0 listener=new UiDialogs$0();
            drawer.a(listener);view.setTag(0x7e024850,listener);
            if(UiDialogs.drawerTarget289(activity)) {
                View target=view.findViewById(0x7f0800de);
                if(target!=null) target.addOnLayoutChangeListener(listener);
            }
        } catch(RuntimeException|LinkageError ignored) {}
    }
    public void a(int state){}
    public void a(View view){forwardDrawer29(view,true);}
    public void a(View view,float slide){UiDialogs.glassDrawerSlide31(view,slide);}
    public void b(View view){forwardDrawer29(view,false);}
    public void onClick(View view){UiDialogs.glassControlClick20(view);}
    public void onLayoutChange(View view,int left,int top,int right,int bottom,int oldLeft,int oldTop,int oldRight,int oldBottom) {
        UiDialogs.drawerLayout289(view);UiDialogs.glassCrop22(view);UiDialogs.glassPopupLayout24(view);
        UiDialogs.glassSort33(view,false);UiDialogs.glassSortQueue38(view);
    }
    public void onPixelCopyFinished(int result){UiDialogs.glassSortCopy38(glassCopy38,result);}
    public boolean onPreferenceClick(Preference p){UiDialogs.glassSettings20(p.getContext());return true;}
    public void onProgressChanged(SeekBar bar,int progress,boolean user){UiDialogs.glassSeek22(bar,progress,user,0);}
    public void onStartTrackingTouch(SeekBar bar){UiDialogs.glassSeek22(bar,0,false,1);}
    public void onStopTrackingTouch(SeekBar bar){UiDialogs.glassSeek22(bar,bar.getProgress(),true,2);}
    public boolean onTouch(View v,MotionEvent event){UiDialogs.glassSortTouch33(v,event);return false;}
    public void onViewAttachedToWindow(View view){UiDialogs.glassCrop22(view);UiDialogs.glassSortQueue38(view);}
    public void onViewDetachedFromWindow(View view){UiDialogs.glassDetach21(view);UiDialogs.glassSortUnbind38(view);}
    public final void run(){
        if(overflow24!=null){
            Object owner=overflow24.get();
            if(owner instanceof View) {
                View v=(View)owner;
                if(dialogCrop261) {
                    Object tag=v.getTag(0x7e024830);
                    if(tag instanceof Object[] && ((Object[])tag)[1]==this) UiDialogs.glassCrop22(v);
                    return;
                }
                UiDialogs.glassSortPopup37(v);return;
            }
            UiDialogs.glassFindOverflow24((Activity)owner);return;
        }
        UiDialogs.lambda$inputs$0(f$0,f$1);
    }
}
