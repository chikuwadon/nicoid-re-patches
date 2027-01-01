package e.e.a;

import android.app.Activity;
import android.content.Context;
import android.graphics.Canvas;
import android.graphics.ColorFilter;
import android.graphics.Paint;
import android.graphics.PixelFormat;
import android.graphics.drawable.Drawable;
import android.view.View;
import android.view.ViewGroup;
import android.widget.AbsListView;
import android.widget.BaseAdapter;
import android.widget.FrameLayout;
import android.widget.LinearLayout;
import java.util.ArrayList;
import java.util.Collections;
import java.util.List;

/** Compile-only enclosing shell; only verified nested adapter definitions are emitted. */
final class ShortsBrowser {
    // Compile-only projections; existing Card/OrderRow remain separate Smali owners.
    private static final class Card extends FrameLayout {
        Card(Activity host, ModernShorts.State state) { super(host); }
        void bind(ModernShorts.Item item) {}
    }
    private static final class OrderRow extends LinearLayout {
        OrderRow(Context context) { super(context); }
        void bind(ModernShorts.Item item) {}
    }

    private static class Cards extends BaseAdapter {
        final Activity host;
        final ModernShorts.State state;
        List<ModernShorts.Item> items = Collections.emptyList();

        Cards(Activity host, ModernShorts.State state) { this.host = host; this.state = state; }
        public int getCount() { return items.size(); }
        public Object getItem(int index) { return items.get(index); }
        public long getItemId(int index) { return index; }
        public View getView(int index, View convert, ViewGroup parent) {
            Card card = convert instanceof Card ? (Card) convert : new Card(host, state);
            card.bind(items.get(index));
            return card;
        }
    }

    private static final class OrderRows extends BaseAdapter {
        final Activity host;
        final ArrayList<ModernShorts.Item> items;
        OrderRows(Activity host, ArrayList<ModernShorts.Item> items) { this.host = host; this.items = items; }
        public int getCount() { return items.size(); }
        public Object getItem(int index) { return items.get(index); }
        public long getItemId(int index) { return index; }
        public View getView(int index, View convert, ViewGroup parent) {
            OrderRow row = convert instanceof OrderRow ? (OrderRow) convert : new OrderRow(host);
            row.bind(items.get(index));
            return row;
        }
    }

    // The enclosing method is a compile-only shell. Keep the actual callback,
    // capture order and lifecycle owned by the existing Shorts attach route.
    static void attach(final Activity host, final ModernShorts.State state, final ModernShorts.Home home) {
        home.grid.setOnScrollListener(new AbsListView.OnScrollListener() {
            boolean scrolling;
            public void onScrollStateChanged(AbsListView view, int scrollState) {
                scrolling = scrollState != 0;
            }
            public void onScroll(AbsListView view, int first, int visible, int total) {
                if (scrolling && first + visible >= total - 12)
                    ModernShorts.loadMoreHome(host, state, home);
            }
        });
    }

    private static final class SearchGlyph extends Drawable {
        final Paint paint = new Paint(3);
        final int size;
        SearchGlyph(int color, int size) {
            this.size = size;
            paint.setColor(color);
            paint.setStrokeWidth(size / 12f);
            paint.setStyle(Paint.Style.STROKE);
            paint.setStrokeCap(Paint.Cap.ROUND);
        }
        public int getIntrinsicWidth() { return size; }
        public int getIntrinsicHeight() { return size; }
        public void draw(Canvas canvas) {
            float x=getBounds().left, y=getBounds().top;
            canvas.drawCircle(x + size * .42f, y + size * .42f, size * .26f, paint);
            canvas.drawLine(x + size * .61f, y + size * .61f, x + size * .85f, y + size * .85f, paint);
        }
        public void setAlpha(int alpha) { paint.setAlpha(alpha); }
        public void setColorFilter(ColorFilter filter) { paint.setColorFilter(filter); }
        public int getOpacity() { return PixelFormat.TRANSLUCENT; }
    }
}
