package e.e.a;

import android.app.Activity;
import android.app.AlertDialog;
import android.content.Context;
import android.content.SharedPreferences;
import android.text.TextUtils;
import android.view.View;
import android.view.ViewGroup;
import android.view.DragEvent;
import android.widget.BaseAdapter;
import android.widget.LinearLayout;
import android.widget.ListView;
import android.widget.PopupMenu;
import android.widget.TextView;
import java.util.ArrayList;
import java.util.Comparator;
import java.util.List;
import java.util.Random;

/** Current loaded-Shorts ordering dialog projection; never a runtime donor. */
final class ShortsBrowser {
    private static Comparator<ModernShorts.Item> views(){throw new AssertionError();}
    private static final Comparator<ModernShorts.Item> VIEWS=views();
    private static List<String> storedOrder(Context c){throw new AssertionError();}
    private static void applyOrder(Context c,ArrayList<ModernShorts.Item> rows){throw new AssertionError();}
    private static void sort(Context c,ArrayList<ModernShorts.Item> rows,int order,long seed){throw new AssertionError();}
    private static int dp(Context c,int n){throw new AssertionError();}
    private static TextView text(Context c,int size,int color){throw new AssertionError();}
    private static String[] sortNames(Context c){throw new AssertionError();}
    private static String label(Context c,String ja,String en,String zh){throw new AssertionError();}
    private static SharedPreferences prefs(Context c){throw new AssertionError();}
    static void render(Activity host,ModernShorts.State state,ModernShorts.Home home){throw new AssertionError();}
    private static final class OrderRows extends BaseAdapter {
        OrderRows(Activity host,ArrayList<ModernShorts.Item> items){throw new AssertionError();}
        public int getCount(){throw new AssertionError();}
        public Object getItem(int i){throw new AssertionError();}
        public long getItemId(int i){throw new AssertionError();}
        public View getView(int i,View convert,ViewGroup parent){throw new AssertionError();}
    }
    static void showOrder(Activity host,ModernShorts.State state,ModernShorts.Home home) {
        ArrayList<ModernShorts.Item> rows=new ArrayList<>(state.feed.items);
        if(storedOrder(host).isEmpty())rows.sort(VIEWS);else applyOrder(host,rows);
        ListView list=new ListView(host);
        OrderRows adapter=new OrderRows(host,rows);
        list.setAdapter(adapter);
        ShortsChrome274.orderList(list);
        ReorderMotion98.install(list,(view,event)->{
            if(!(event.getLocalState() instanceof ModernShorts.Item))return false;
            if(event.getAction()==DragEvent.ACTION_DRAG_LOCATION){
                if(event.getY()<dp(host,36))list.smoothScrollBy(-dp(host,32),80);
                if(event.getY()>((View)list).getHeight()-dp(host,36))list.smoothScrollBy(dp(host,32),80);
            }
            if(event.getAction()==DragEvent.ACTION_DROP){
                int at=list.pointToPosition((int)event.getX(),(int)event.getY());
                if(at==-1)return false;
                rows.remove(event.getLocalState());
                rows.add(at,(ModernShorts.Item)event.getLocalState());
                adapter.notifyDataSetChanged();
            }
            return true;
        });
        LinearLayout panel=new LinearLayout(host);
        panel.setOrientation(1);
        ((View)panel).setPadding(0,dp(host,8),0,0);
        TextView sort=text(host,14,UiDialogs.accent(host));
        sort.setGravity(0x800015);
        sort.setPaddingRelative(dp(host,20),0,dp(host,20),0);
        String[] names=sortNames(host);
        ShortsChrome274.sortStyle(sort);
        int initial=storedOrder(host).isEmpty()?1:2;
        ShortsChrome274.sortLabel(sort,names[initial],initial);
        ((View)sort).setOnClickListener(view->{
            PopupMenu popup=new PopupMenu(UiTheme191.context(host),sort,0x800005);
            for(int i=0;i<names.length;i++)popup.getMenu().add(0,i,i,names[i]);
            popup.setOnMenuItemClickListener(item->{
                int order=item.getItemId();
                rows.clear();
                rows.addAll(state.feed.items);
                sort(host,rows,order,order==5?new Random().nextLong():0L);
                adapter.notifyDataSetChanged();
                list.setSelection(0);
                ShortsChrome274.sortLabel(sort,names[order],order);
                return true;
            });
            popup.show();
            UiDialogs.nativeChoice260(host);
        });
        PressFeedback.apply(sort);
        LinearLayout.LayoutParams options=new LinearLayout.LayoutParams(-2,-2);
        options.gravity=0x800005;
        panel.addView(sort,options);
        int height=dp(host,Math.max(1,Math.min(rows.size(),6))*82);
        height=Math.min(height,host.getResources().getDisplayMetrics().heightPixels/2);
        // Preserve current accepted width value (also used as END gravity above).
        panel.addView(list,new LinearLayout.LayoutParams(0x800005,height));
        UiDialogs.showBuilder(UiDialogs.builder(host)
            .setTitle(label(host,"取得済みショート","Loaded Shorts","已載入的短片"))
            .setView(panel).setNegativeButton(android.R.string.cancel,null)
            .setPositiveButton(label(host,"保存","Save","儲存"),(dialog,which)->{
                ArrayList<String> ids=new ArrayList<>();
                for(ModernShorts.Item item:rows)ids.add(item.id);
                for(String previous:storedOrder(host))if(!ids.contains(previous))ids.add(previous);
                prefs(host).edit().putString("shorts_manual_order",TextUtils.join(",",ids))
                    .putInt("shorts_display_order",2).apply();
                home.order=2;
                render(host,state,home);
            }));
    }
}
