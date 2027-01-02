package e.e.a;

import android.app.Activity;
import android.content.Context;
import android.view.View;
import android.view.ViewGroup;
import android.widget.BaseAdapter;
import android.widget.TextView;
import java.util.ArrayList;
import java.util.List;
import java.util.Random;
import java.util.WeakHashMap;

/** Current render/sort orchestration projection. Unlisted collaborators are ABI-only. */
final class ShortsBrowser {
    private static final WeakHashMap<ModernShorts.Home,Long> randomSeeds=new WeakHashMap<>();
    private static void sort(Context c,ArrayList<ModernShorts.Item> rows,int order,long seed){throw new AssertionError();}
    private static String[] sortNames(Context c){throw new AssertionError();}
    private static class Cards extends BaseAdapter {
        List<ModernShorts.Item> items;
        Cards(Activity host, ModernShorts.State state){throw new AssertionError();}
        public int getCount(){throw new AssertionError();}
        public Object getItem(int i){throw new AssertionError();}
        public long getItemId(int i){throw new AssertionError();}
        public View getView(int i,View convert,ViewGroup parent){throw new AssertionError();}
    }
    static void render(Activity host,ModernShorts.State state,ModernShorts.Home home) {
        ArrayList<ModernShorts.Item> rows=new ArrayList<>(state.feed.items);
        long seed=home.order==5?randomSeeds.computeIfAbsent(home, unused->new Random().nextLong()):0L;
        sort(host,rows,home.order,seed);
        if(home.grid.getAdapter()==null)home.grid.setAdapter(new Cards(host,state));
        Cards cards=(Cards)home.grid.getAdapter();
        cards.items=rows;
        cards.notifyDataSetChanged();
        ShortsHomeUi.summary(home.message,rows.size());
        TextView sort=home.sort;
        int order=home.order;
        String[] names=sortNames(host);
        ShortsChrome274.sortLabel(sort,names[order],order);
    }
}
