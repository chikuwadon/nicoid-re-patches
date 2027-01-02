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

    static boolean wraps(int a,int b,int c,int d) { throw new AssertionError(); }

    static final class Tools extends ViewGroup {
        int a,b,n;
        final View count,mode,select,sort,status;
        boolean split;
        final int tap;
        int y1,y2;
        Tools(Context context, View count, View sort, View status, View select, View mode) {
            super(context);
            this.count=count; this.sort=sort; this.status=status; this.select=select; this.mode=mode;
            tap=PlaylistVisualD2.dp(context,48);
            for (View v : new View[]{count,sort,status,select,mode}) addView(v,new LayoutParams(-2,-2));
        }
        int loose(View v,int w) {
            if (v.getVisibility()==GONE) return 0;
            v.measure(MeasureSpec.makeMeasureSpec(w,w==0?0:MeasureSpec.AT_MOST),0);
            return v.getMeasuredWidth();
        }
        void fit(View v,int w) {
            if (v.getVisibility()!=GONE) v.measure(MeasureSpec.makeMeasureSpec(Math.max(0,w),MeasureSpec.EXACTLY),0);
        }
        void button(View v,int w) {
            if (v.getVisibility()!=GONE) v.measure(MeasureSpec.makeMeasureSpec(w,MeasureSpec.EXACTLY),MeasureSpec.makeMeasureSpec(tap,MeasureSpec.EXACTLY));
        }
        int ht(View v) { return v.getVisibility()==GONE?0:v.getMeasuredHeight(); }
        @Override protected void onMeasure(int ws,int hs) {
            int w=MeasureSpec.getSize(ws);
            boolean show=sort.getVisibility()!=GONE;
            a=select.getVisibility()==GONE?0:Math.min(tap,w/2);
            b=mode.getVisibility()==GONE?0:Math.min(tap,w-a);
            n=loose(count,w);
            int sw=loose(sort,0);
            split=show && wraps(w,n,sw,a+b);
            int avail=Math.max(0,w-a-b);
            n=Math.min(n,avail);
            fit(count,n);
            fit(sort,split?w:Math.max(0,avail-n));
            fit(status,avail);
            button(mode,b);
            button(select,a);
            y1=Math.max(tap,Math.max(ht(sort),split?0:Math.max(ht(count),ht(status))));
            y2=split?Math.max(tap,ht(count)):0;
            setMeasuredDimension(resolveSize(w,ws),resolveSize(y1+y2,hs));
        }
        void cell(View v,int x,int y,int height) {
            if(v.getVisibility()==GONE) return;
            int w=v.getMeasuredWidth(), h=v.getMeasuredHeight();
            if(getLayoutDirection()==1) x=getWidth()-x-w;
            y+=(height-h)/2;
            v.layout(x,y,x+w,y+h);
        }
        @Override protected void onLayout(boolean changed,int l,int t,int r,int btm) {
            int w=r-l;
            cell(sort,split?0:n,0,y1);
            int y=split?y1:0, height=split?y2:y1;
            cell(count,0,y,height); cell(status,0,0,y1);
            cell(select,w-a-b,y,height);cell(mode,w-b,y,height);
        }
    }
}
