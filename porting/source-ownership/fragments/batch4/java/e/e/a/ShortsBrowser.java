package e.e.a;

import android.app.Activity;
import android.content.Context;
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
}
