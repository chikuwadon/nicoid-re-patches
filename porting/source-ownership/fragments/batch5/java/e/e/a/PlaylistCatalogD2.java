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
}
