package e.e.a;

import android.content.Context;
import android.graphics.Canvas;
import android.view.View;
import android.view.KeyEvent;
import android.text.Editable;
import android.text.TextWatcher;
import android.widget.LinearLayout;
import java.util.HashMap;
import android.view.ViewGroup;
import android.widget.ArrayAdapter;
import android.widget.ImageView;
import android.widget.TextView;

/** Compile-only enclosing shell. Only Entry, Labels, Cover and four anonymous callbacks are emitted. */
final class PlaylistCatalogD2 {
    final CatalogReorder98 host;
    final String scope;

    // The enclosing constructor and method declarations are compile-only.
    // Their generated class is excluded: existing runtime owner remains.
    PlaylistCatalogD2(final CatalogReorder98 h) {
        host = h;
        scope = h.currentGroup();
        new View.OnClickListener() {
            public void onClick(View v) {
                if (normal(h)) h.toggleSelection();
            }
        };
        new TextWatcher() {
            public void afterTextChanged(Editable editable) {}
            public void beforeTextChanged(CharSequence text, int start, int count, int after) {}
            public void onTextChanged(CharSequence text, int start, int before, int count) {
                remember(h.page, scope, ((Object)text).toString());
                apply(true);
            }
        };
        new TextView.OnEditorActionListener() {
            public boolean onEditorAction(TextView v, int action, KeyEvent event) {
                if (action != 3) return false;
                hideIme();
                return true;
            }
        };
    }

    void row(View view, final CatalogReorder98.Item k, HashMap table) {
        final LinearLayout r = (LinearLayout) view;
        new View.OnClickListener() {
            public void onClick(View v) {
                if (normal(host) && host.page.catalog98 == host && r.performClick()
                        && k.id.equals(host.page.folder)) {
                    PlaylistModesD5.playCatalog(host.page);
                }
            }
        };
    }

    // Compile-only projections of exact existing owner methods.
    static boolean normal(CatalogReorder98 h) { throw new AssertionError(); }
    static void remember(LocalPlaylists.Page p, String scope, String text) { throw new AssertionError(); }
    void apply(boolean flag) { throw new AssertionError(); }
    void hideIme() { throw new AssertionError(); }

    static class Entry { Entry() {}
        int count;
        String cover = "";
        boolean playable;
    }

    static final class Labels extends ArrayAdapter<String> {
        Labels(Context context, String[] values) {
            super(context, 0x01090008, values);
            setDropDownViewResource(0x01090009);
        }
        @Override
        public View getView(int position, View convertView, ViewGroup parent) {
            TextView text = (TextView) super.getView(position, convertView, parent);
            text.setSingleLine(false);
            text.setHorizontallyScrolling(false);
            text.setMaxLines(Integer.MAX_VALUE);
            text.setEllipsize(null);
            text.setTextSize(15f);
            text.setTextColor(PlaylistVisualD2.ink(PlaylistVisualD2.surface(getContext())));
            text.setGravity(0x00800013);
            return text;
        }
    }

    static final class Cover extends ImageView implements Runnable {
        boolean queued;
        boolean started;
        final String url;
        Cover(Context context, String url) {
            super(context);
            this.url = url;
            setScaleType(ScaleType.CENTER_CROP);
            setWillNotDraw(false);
        }
        @Override protected void onDraw(Canvas canvas) {
            super.onDraw(canvas);
            if (!started && !queued) queued = post(this);
        }
        @Override public void run() {
            queued = false;
            if (!started && isShown() && getWindowToken() != null) {
                started = true;
                ShortImages.load(url, this, null);
            }
        }
        @Override protected void onDetachedFromWindow() {
            if (queued) {
                removeCallbacks(this);
                queued = false;
            }
            super.onDetachedFromWindow();
        }
    }

    static int outside(int a,int b) { throw new AssertionError(); }
    static int tailPadding(int a,int b,int c,int d,boolean shown) { throw new AssertionError(); }

    static final class Tail implements View.OnLayoutChangeListener, View.OnApplyWindowInsetsListener {
        final int baseMargin,gap;
        final CatalogReorder98 h;
        int nav;
        final int[] pos = new int[2];
        Tail(CatalogReorder98 h) {
            this.h = h;
            gap = PlaylistVisualD2.dp(h.page.a, 8);
            View f = h.fab;
            baseMargin = f != null && f.getLayoutParams() instanceof android.widget.FrameLayout.LayoutParams
                    ? ((android.widget.FrameLayout.LayoutParams)f.getLayoutParams()).bottomMargin : 0;
            h.scroll.addOnLayoutChangeListener(this);
            if (f != null) f.addOnLayoutChangeListener(this);
            h.scroll.setOnApplyWindowInsetsListener(this);
            h.scroll.requestApplyInsets();
        }
        @Override public android.view.WindowInsets onApplyWindowInsets(View v, android.view.WindowInsets insets) {
            nav = insets.getSystemWindowInsetBottom();
            update();
            return v.onApplyWindowInsets(insets);
        }
        @Override public void onLayoutChange(View v,int l,int t,int r,int b,int ol,int ot,int or,int ob) { update(); }
        void update() {
            View s = h.scroll;
            if (s.getHeight() <= 0 || s.getWindowToken() == null) return;
            View root = s.getRootView();
            root.getLocationInWindow(pos);
            int bottom = pos[1] + root.getHeight();
            int inset = nav;
            if (android.os.Build.VERSION.SDK_INT >= 23) {
                android.view.WindowInsets wi = s.getRootWindowInsets();
                if (wi != null) inset = wi.getSystemWindowInsetBottom();
            }
            bottom -= inset;
            s.getLocationInWindow(pos);
            int edge = pos[1] + s.getHeight();
            View f = h.fab;
            boolean shown = f != null && f.getVisibility() == View.VISIBLE;
            int top;
            if (shown && f.getParent() instanceof View && f.getLayoutParams() instanceof android.widget.FrameLayout.LayoutParams) {
                View parent = (View)f.getParent();
                parent.getLocationInWindow(pos);
                int pb = pos[1] + parent.getHeight() - parent.getPaddingBottom();
                android.widget.FrameLayout.LayoutParams lp = (android.widget.FrameLayout.LayoutParams)f.getLayoutParams();
                int m = baseMargin + outside(pb,bottom);
                if (lp.bottomMargin != m) { lp.bottomMargin = m; f.setLayoutParams(lp); }
                int height = f.getHeight() > 0 ? f.getHeight() : Math.max(0,lp.height);
                top = pb - m - height;
            } else if (shown) { f.getLocationInWindow(pos); top = pos[1]; }
            else top = edge;
            int padding = tailPadding(edge,bottom,top,gap,shown);
            LinearLayout rows = h.rows;
            if (padding != rows.getPaddingBottom()) rows.setPaddingRelative(rows.getPaddingStart(),rows.getPaddingTop(),rows.getPaddingEnd(),padding);
        }
    }
}
