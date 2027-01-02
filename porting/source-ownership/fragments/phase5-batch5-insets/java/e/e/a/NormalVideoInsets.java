package e.e.a;

import android.content.res.Configuration;
import android.graphics.Rect;
import android.graphics.drawable.Drawable;
import android.graphics.drawable.ColorDrawable;
import android.app.Activity;
import android.content.SharedPreferences;
import com.sauzask.nicoid.NicoidVideoFragment;
import java.lang.ref.WeakReference;
import android.os.Build;
import android.view.View;
import android.view.ViewGroup;
import android.view.ViewTreeObserver;
import android.view.WindowInsets;
import java.util.WeakHashMap;

public final class NormalVideoInsets { public NormalVideoInsets() {}
    private static final WeakHashMap<View, Alignment> ACTIVE = new WeakHashMap<>();

    public static void schedule(View root) {
        if (root == null || !root.isAttachedToWindow()) return;
        if (root.getResources().getConfiguration().orientation != Configuration.ORIENTATION_LANDSCAPE) return;
        if (ACTIVE.containsKey(root)) return;
        Alignment alignment = new Alignment(root);
        ACTIVE.put(root, alignment);
        root.addOnAttachStateChangeListener(alignment);
        root.getViewTreeObserver().addOnPreDrawListener(alignment);
        root.requestApplyInsets();
    }

    public static void clear(View root) {
        Alignment alignment = ACTIVE.remove(root);
        if (alignment != null) alignment.remove(root);
    }

    static int requiredMargin(int baseline, int current, int top, int statusBottom) {
        return baseline + Math.max(0, statusBottom - (top - (current - baseline)));
    }


    private static void addGlassPanel253(View view) {
        if (!(view instanceof ViewGroup) || ownedGlass253(view)!=null) return;
        Drawable bg=view.getBackground();
        if (!(bg instanceof ColorDrawable) || (((ColorDrawable)bg).getColor()>>>24)==0) return;
        ViewGroup group=(ViewGroup)view;
        FullscreenViewport209.Band band=new FullscreenViewport209.Band(group,true);
        view.setTag(0x7e02486a,new Object[]{bg,band});
        view.setBackground(band);
    }
    private static void applyPanels276(View root) {
        View title=Revision201.find(root,"titlebar");
        View menu=Revision201.find(root,"topmenulay");
        if (menu!=null) {
            menu=PlayerButtons192.host(menu);
            if(menu==title) menu=null;
        }
        View controller=Revision201.find(root,"controller");
        Object existing=root.getTag(0x7e02486a);
        if(existing instanceof View[]) {
            View[] panels=(View[])existing;
            if(title!=panels[0] || menu!=panels[1] || controller!=panels[2]) {
                restoreGlass253(root);
                root.setTag(0x7e02486a,new View[]{title,menu,controller});
            }
        } else root.setTag(0x7e02486a,new View[]{title,menu,controller});
        addGlassPanel253(title);addGlassPanel253(menu);addGlassPanel253(controller);
    }
    static void applyShortGlass276(View root,boolean enabled) {
        if(enabled) applyPanels276(root); else restoreGlass253(root);
    }
    static void bindGlass255(View root,Object owner) {
        if(root==null || !(owner instanceof NicoidVideoFragment)) return;
        NicoidVideoFragment fragment=(NicoidVideoFragment)owner;
        if(fragment.x1!=root) return;
        Object data=root.getTag(0x7e02486c);
        if(!(data instanceof Object[]) || ((WeakReference<?>)((Object[])data)[0]).get()!=fragment) {
            WeakReference<?> ref=new WeakReference<>(fragment);
            Boolean disabled=Boolean.FALSE;
            root.setTag(0x7e02486c,new Object[]{ref,disabled});
        }
        glassPreferenceChanged255(root);
    }
    static void clearShortPanel276(View view) { removeGlassPanel253(view); }
    static void glassAfterLayout255(View root) {
        Object tag=root.getTag(0x7e02486c);
        if(!(tag instanceof Object[])) return;
        Object[] toggles=(Object[])tag;
        if(toggles[1]!=Boolean.TRUE) return;
        Object owner=((WeakReference<?>)toggles[0]).get();
        if(owner!=null) {
            NicoidVideoFragment f=(NicoidVideoFragment)owner;
            if(root==f.x1 && !f.B0 && !MiniSession225.owns(f) && !DirectBackground235.owns(f)) {
                Activity a=f.A1;
                if(a!=null && (Build.VERSION.SDK_INT<26 || !a.isInPictureInPictureMode())) {
                    Object o=root.getTag(0x7e02486a);
                    if(!(o instanceof View[])) { updateGlass253(root,f); return; }
                    View[] panels=(View[])o;
                    for(int i=0;i<panels.length;i++) addGlassPanel253(panels[i]);
                    return;
                }
            }
        }
        restoreGlass253(root);
    }
    static void glassPreferenceChanged255(View root) {
        if(root==null) return;
        Object tag=root.getTag(0x7e02486c);
        if(!(tag instanceof Object[])) return;
        Object[] data=(Object[])tag;
        Object owner=((WeakReference<?>)data[0]).get();
        boolean enabled=false;
        if(owner!=null) {
            NicoidVideoFragment f=(NicoidVideoFragment)owner;
            SharedPreferences p=f.H1;
            if(p!=null) enabled=PlaybackPreferences.booleanValue(p,"nicoid_glass_normal_controls",false);
        }
        data[1]=Boolean.valueOf(enabled);
        if(enabled) updateGlass253(root,owner); else restoreGlass253(root);
    }
    static Drawable nativeBackground253(View view) {
        Object[] data=ownedGlass253(view);
        return data!=null?(Drawable)data[0]:view.getBackground();
    }
    static void nativeColor253(View view,int color) {
        Object[] data=ownedGlass253(view);
        if(data!=null) {
            if((color>>>24)!=0) {
                if(((ColorDrawable)data[0]).getColor()!=color) data[0]=new ColorDrawable(color);
                return;
            }
            removeGlassPanel253(view);
        }
        view.setBackgroundColor(color);
    }
    static void nativeDrawable253(View view,Drawable drawable) {
        Object[] data=ownedGlass253(view);
        if(data!=null) {
            if(drawable instanceof ColorDrawable && (((ColorDrawable)drawable).getColor()>>>24)!=0) {
                data[0]=drawable;return;
            }
            removeGlassPanel253(view);
        }
        view.setBackground(drawable);
    }
    static View nativeShortRoot276(Object owner) {
        return owner instanceof NicoidVideoFragment?((NicoidVideoFragment)owner).x1:null;
    }
    private static Object[] ownedGlass253(View view) {
        if(view==null) return null;
        Object tag=view.getTag(0x7e02486a);
        if(!(tag instanceof Object[])) return null;
        Object[] data=(Object[])tag;
        Object band=data[1];
        if(band instanceof FullscreenViewport209.Band && band==view.getBackground()) return data;
        return null;
    }
    private static void removeGlassPanel253(View view) {
        if(view==null) return;
        Object[] data=ownedGlass253(view);
        view.setTag(0x7e02486a,null);
        if(data!=null) view.setBackground((Drawable)data[0]);
    }
    static void restoreGlass253(View root) {
        if(root==null) return;
        Object tag=root.getTag(0x7e02486a);
        if(tag instanceof View[]) {
            root.setTag(0x7e02486a,null);
            View[] panels=(View[])tag;
            for(int i=0;i<panels.length;i++) removeGlassPanel253(panels[i]);
        }
    }
    static void syncShortPanel276(View target,View source) {
        if(target==null || source==null) return;
        Drawable from=nativeBackground253(source);
        if(!(from instanceof ColorDrawable)) return;
        int color=((ColorDrawable)from).getColor();
        Drawable to=nativeBackground253(target);
        if(!(to instanceof ColorDrawable) || color!=((ColorDrawable)to).getColor())
            nativeColor253(target,color);
        if(ownedGlass253(source)!=null) addGlassPanel253(target);
        else if(ownedGlass253(target)!=null) removeGlassPanel253(target);
    }
    static void updateGlass253(View root,Object owner) {
        if(root==null) return;
        if(owner instanceof NicoidVideoFragment) {
            NicoidVideoFragment f=(NicoidVideoFragment)owner;
            if(!f.B0 && !MiniSession225.owns(owner) && !DirectBackground235.owns(owner)) {
                Activity a=f.A1;
                if(a!=null) {
                    SharedPreferences p=f.H1;
                    if(p!=null && PlaybackPreferences.booleanValue(p,"nicoid_glass_normal_controls",false)
                       && (Build.VERSION.SDK_INT<26 || !a.isInPictureInPictureMode())) {
                        applyPanels276(root);return;
                    }
                }
            }
        }
        restoreGlass253(root);
    }

    private static final class Alignment implements ViewTreeObserver.OnPreDrawListener, View.OnAttachStateChangeListener {
        final java.lang.ref.WeakReference<View> target;
        final Rect visible = new Rect();
        final int[] point = new int[2];
        ViewGroup.MarginLayoutParams adjusted;
        int baseline;

        Alignment(View root) { target = new java.lang.ref.WeakReference<>(root); }

        @Override public boolean onPreDraw() {
            View root = target.get();
            if (root == null || !root.isAttachedToWindow()) return true;
            if (root.getResources().getConfiguration().orientation != Configuration.ORIENTATION_LANDSCAPE) {
                clear(root);
                return true;
            }
            if (!(root.getLayoutParams() instanceof ViewGroup.MarginLayoutParams)) return true;
            ViewGroup.MarginLayoutParams margins = (ViewGroup.MarginLayoutParams) root.getLayoutParams();
            if (adjusted != margins) {
                adjusted = margins;
                baseline = margins.topMargin;
            }
            WindowInsets insets = root.getRootWindowInsets();
            int status = 0;
            if (insets != null) {
                if (Build.VERSION.SDK_INT >= 30) {
                    status = insets.getInsets(WindowInsets.Type.statusBars()).top;
                } else {
                    status = insets.getSystemWindowInsetTop();
                }
            }
            root.getWindowVisibleDisplayFrame(visible);
            root.getRootView().getLocationOnScreen(point);
            int statusBottom = Math.max(visible.top, point[1] + status);
            root.getLocationOnScreen(point);
            int margin = requiredMargin(baseline, margins.topMargin, point[1], statusBottom);
            if (margin == margins.topMargin) return true;
            margins.topMargin = margin;
            root.setLayoutParams(margins);
            return false;
        }

        void remove(View root) {
            ViewTreeObserver observer = root.getViewTreeObserver();
            if (observer.isAlive()) observer.removeOnPreDrawListener(this);
            root.removeOnAttachStateChangeListener(this);
            if (adjusted != null && root.getLayoutParams() == adjusted && adjusted.topMargin != baseline) {
                adjusted.topMargin = baseline;
                root.setLayoutParams(adjusted);
            }
        }

        @Override public void onViewAttachedToWindow(View view) {}
        @Override public void onViewDetachedFromWindow(View view) { clear(view); }
    }
}
