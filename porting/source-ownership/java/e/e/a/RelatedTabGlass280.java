package e.e.a;

import android.graphics.Rect;
import android.view.View;
import android.view.ViewGroup;
import android.view.ViewParent;
import android.widget.ListView;

/** Choose only the current native list in the existing inline content slot. */
public final class RelatedTabGlass280 {
    private RelatedTabGlass280() {}

    public static ViewGroup visible(ListView list, View host) {
        if (list == null || host == null || list.getId() != 0x7f0800e5
                || !list.isAttachedToWindow() || !list.isShown() || !(list.getAlpha() > 0)
                || list.getRootView() != host.getRootView()) return null;
        // A related list has the ordinary native list ID but belongs to the
        // active inline slot, not to a player pager or the hidden list body.
        boolean inline = false;
        View node = list;
        for (int i = 0; i < 24 && node != null; i++) {
            if (node.getId() == 0x7f080155) return null;
            if (node == host) {
                if (!inline) return null;
                Rect visible = new Rect();
                return list.getGlobalVisibleRect(visible) && visible.width() > 0
                        && visible.height() > 0 ? list : null;
            }
            if ("nicoid-inline-video-content".equals(node.getTag())) {
                if (!node.isAttachedToWindow() || !node.isShown() || !(node.getAlpha() > 0)) return null;
                inline = true;
            }
            ViewParent parent = node.getParent();
            node = parent instanceof View ? (View) parent : null;
        }
        return null;
    }
}
