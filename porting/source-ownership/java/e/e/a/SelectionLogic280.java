package e.e.a;

import android.app.Activity;
import android.view.View;
import android.view.ViewGroup;
import android.view.ViewParent;
import android.widget.CompoundButton;
import android.widget.FrameLayout;
import android.widget.LinearLayout;
import android.widget.TextView;

/** Existing selection presentation only. Playback and surface sampling remain in their own owners. */
final class SelectionLogic280 {
    private SelectionLogic280() {}

    static void on(View view, boolean enabled) {
        if (view.isEnabled() != enabled) view.setEnabled(enabled);
        float alpha=enabled?1f:0.38f;
        if (view.getAlpha()!=alpha) view.setAlpha(alpha);
    }

    static SelectionD4.Header head(TextView count) {
        if(count!=null && count.getParent() instanceof SelectionD4.Header)
            return (SelectionD4.Header)count.getParent();
        return null;
    }

    static boolean local(Activity activity) {
        return activity!=null && activity.getIntent()!=null
                && activity.getIntent().getBooleanExtra("nicoid_local_playlists",false);
    }

    static void catalogChecked(CompoundButton check, boolean checked) {
        ViewParent parent=check.getParent();
        if(parent instanceof FrameLayout && parent.getParent() instanceof View)
            SelectionD4.a11y((View)parent.getParent(),checked);
        else if(parent instanceof View) SelectionD4.a11y((View)parent,checked);
    }

    static void nativeEnabled(LinearLayout footer, int count) {
        if(footer==null)return;
        for(int i=0;i<footer.getChildCount();i++){
            View child=footer.getChildAt(i);
            if(child instanceof TextView && !"nicoid_multi_register_action".equals(child.getTag()))
                SelectionD4.on(child,i==footer.getChildCount()-1||count>0);
        }
    }

    static void unmark(View view) {
        Object tag=view.getTag(0x7e040d41);
        if(tag instanceof SelectionD4.Anchor){
            ((SelectionD4.Anchor)tag).clear();
            view.setTag(0x7e040d41,null);
        }
    }

    static void replace(SelectionD4.Header header, View view) {
        if(view==null||view==header)return;
        if(header.hidden!=view){
            header.restore();
            header.hidden=view;
            header.was=view.getVisibility();
        }
        if(view.getVisibility()!=View.GONE)view.setVisibility(View.GONE);
    }

    static void restore(SelectionD4.Header header) {
        if(header.hidden!=null){
            if(header.hidden.getVisibility()==View.GONE)header.hidden.setVisibility(header.was);
            header.hidden=null;
            header.was=-1;
        }
    }

    static void update(SelectionD4.Header header,int selected,int capacity) {
        header.capacity=capacity;
        ListSignal264.changed(header.count,BulkSelection.countText(header.getContext(),selected));
        SelectionD4.on(header.all,capacity>0&&selected<capacity);
        SelectionD4.on(header.clear,selected>0);
    }

    static void catalogSelection(CatalogReorder98 host) {
        if(host.d2!=null)host.d2.updateSelection();
    }

    static void mode(CatalogReorder98 host) {
        if(host.d2!=null)host.d2.apply(false);
    }

    static void updateSelection(PlaylistCatalogD2 owner) {
        if(owner.host.selecting&&owner.host.selectionBar!=null){
            owner.catalogCount.setText(owner.host.status.getText());
            PlaylistVisualD2.enabled(owner.host.selectionBar,owner.host.selection.size(),true);
        }
    }
}
