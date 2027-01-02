package e.e.a;
import android.app.Activity;
import android.content.ClipData;
import android.content.Context;
import android.content.SharedPreferences;
import android.preference.PreferenceManager;
import android.util.Log;
import android.graphics.drawable.GradientDrawable;
import android.text.TextUtils;
import android.text.format.DateUtils;
import android.util.TypedValue;
import android.view.View;
import android.view.MotionEvent;
import android.widget.AbsListView;
import android.widget.BaseAdapter;
import android.widget.ListAdapter;
import android.view.ViewGroup;
import java.util.ArrayList;
import java.util.List;
import java.util.Comparator;
import java.util.HashMap;
import java.util.LinkedHashSet;
import java.util.WeakHashMap;
import org.json.JSONObject;
import android.widget.FrameLayout;
import android.widget.ImageView;
import android.widget.LinearLayout;
import android.widget.TextView;

/** Current Card/OrderRow and selected stateless/order methods. Unlisted outer methods and Cards are compile-only ABI; this proof program is never packaged. */
final class ShortsBrowser {
    private static final String ORDER="shorts_manual_order";
    private static final int RANDOM_ORDER=5;
    private static final WeakHashMap<ModernShorts.Home,Long> randomSeeds=new WeakHashMap<>();
    private static final Comparator<ModernShorts.Item> VIEWS=Comparator.comparingInt((ModernShorts.Item i)->i.views).reversed();
    private static final Comparator<ModernShorts.Item> LIKES=Comparator.comparingInt((ModernShorts.Item i)->i.likes).reversed();
    private static final Comparator<ModernShorts.Item> NEWEST=Comparator.comparing((ModernShorts.Item i)->i.posted,Comparator.nullsLast(Comparator.reverseOrder()));

    // Current selected methods. Unlisted enclosing methods remain ABI-only.
    private static SharedPreferences prefs(Context c){return PreferenceManager.getDefaultSharedPreferences(c);}
    private static String label(Context c,String ja,String en,String zh){return PanelUi.tr(c,ja,en,zh);}
    private static void commentCount277(ModernShorts.Item i,JSONObject root,JSONObject video){throw new AssertionError();}
    static void date(ModernShorts.Item i,JSONObject root,JSONObject video) {
        commentCount277(i,root,video);
        JSONObject count=video.optJSONObject("count");
        if(count==null)count=root.optJSONObject("count");
        i.likes=count==null?-1:count.optInt("like",-1);
        if(i.likes<0)i.likes=video.optInt("likeCount",root.optInt("likeCount",-1));
        i.posted=ShortsCard274.posted(root,video,i.posted);
    }
    static int firstIndex277(ModernShorts.State state,ModernShorts.Home home) {
        if(home.order==5) {
            ListAdapter a=home.grid.getAdapter();
            if(a instanceof Cards) {
                List<ModernShorts.Item> items=((Cards)a).items;
                if(!items.isEmpty()){
                    Object first=items.get(0);
                    int index=state.feed.items.indexOf(first);
                    if(index>=0)return index;
                }
            }
        }
        return 0;
    }
    static ModernShorts.Feed merge(Activity host,ModernShorts.Home home,ArrayList<ModernShorts.Item> rows) {
        ModernShorts.Feed f=new ModernShorts.Feed();
        int loaded=ModernShorts.append(host,f,rows);
        int retained=home.recommendations==null?0:ModernShorts.append(host,f,home.recommendations.items);
        Log.d("nicoid-shorts",new StringBuilder().append("recommended loaded=").append(loaded).append(" retained=").append(retained).toString());
        home.recommendations=f;
        randomSeeds.remove(home);
        if(home.anchors==null)home.anchors=new LinkedHashSet<>();else home.anchors.clear();
        return f;
    }
    private static List<String> storedOrder(Context c){throw new AssertionError();}
    static long randomRank(String id,long seed){throw new AssertionError();}
    private static void applyOrder(Context c,ArrayList<ModernShorts.Item> rows) {
        HashMap<String,Integer> ranks=new HashMap<>();
        for(String id:storedOrder(c))ranks.put(id,ranks.size());
        rows.sort(Comparator.comparingInt(i->ShortsFlow276.savedRank(ranks,i)));
    }
    private static void sort(Context c,ArrayList<ModernShorts.Item> rows,int order,long seed) {
        switch(order) {
            case 1:rows.sort(VIEWS);break;
            case 2:applyOrder(c,rows);break;
            case 3:rows.sort(NEWEST);break;
            case 4:rows.sort(LIKES);break;
            case 5:rows.sort(Comparator.comparingLong(i->randomRank(i.id,seed)));break;
            default:break;
        }
    }

    // The Cards instance is separately owned by the prior verified Java
    // fragment. This shell provides only its ABI to firstIndex277.
    private static class Cards extends BaseAdapter {
        List<ModernShorts.Item> items;
        public int getCount(){throw new AssertionError();}
        public Object getItem(int i){throw new AssertionError();}
        public long getItemId(int i){throw new AssertionError();}
        public View getView(int i,View v,ViewGroup p){throw new AssertionError();}
    }

    static GradientDrawable access$000(Context context,int color,int dp){throw new AssertionError();}
    static int access$100(Context context,int dp){throw new AssertionError();}
    static TextView access$200(Context context,int size,int color){throw new AssertionError();}
    static String access$300(Context context,String ja,String en,String zh){throw new AssertionError();}
    static void access$400(TextView v,ModernShorts.Item item){throw new AssertionError();}
    static void access$500(ImageView v,ModernShorts.Item item){throw new AssertionError();}

    private static final class Card extends FrameLayout {
        final TextView date,duration,title,views;
        final ImageView image;
        final FrameLayout paid;
        ModernShorts.Item item;
        Card(Activity host, ModernShorts.State state) {
            super(host);
            setLayoutParams(new AbsListView.LayoutParams(-1,-2));
            setBackground(access$000(host,UiDialogs.surface(host),16));
            setClipToOutline(true);
            image=new ShortsCard274.Thumbnail(host);
            image.setScaleType(ImageView.ScaleType.CENTER_CROP);
            addView(image,new FrameLayout.LayoutParams(-1,-1));
            LinearLayout info=new LinearLayout(host);
            info.setOrientation(1);
            ShortsCard274.info(info);
            title=access$200(host,14,-1);
            title.setMaxLines(2);
            title.setEllipsize(TextUtils.TruncateAt.END);
            TextView heading=title;
            ShortsCard274.title(heading);
            info.addView(heading);
            views=access$200(host,12,0xffdedede);
            date=access$200(host,11,0xffdedede);
            ShortsCard274.dateStyle(date);
            info.addView(views);
            info.addView(date);
            addView(info,new FrameLayout.LayoutParams(-1,-2,80));
            duration=access$200(host,12,-1);
            ((View)duration).setPadding(access$100(host,7),access$100(host,2),access$100(host,7),access$100(host,2));
            ((View)duration).setBackground(access$000(host,0xcc111111,10));
            FrameLayout.LayoutParams d=new FrameLayout.LayoutParams(-2,-2,0x800035);
            d.setMarginEnd(access$100(host,6));
            d.topMargin=access$100(host,6);
            addView(duration,d);
            paid=new FrameLayout(host);
            addView(paid,new FrameLayout.LayoutParams(-1,-1));
            TextView menu=access$200(host,23,-1);
            menu.setText("⋮");
            menu.setGravity(17);
            ((View)menu).setContentDescription(access$300(host,"動画メニュー","Video menu","影片選單"));
            ShortsCard274.menu(menu,views,date);
            ((View)menu).setOnClickListener(v -> {new ShortsVideoMenu(host,item).onLongClick(v);});
            setOnLongClickListener(v -> new ShortsVideoMenu(host,item).onLongClick(v));
            setOnClickListener(v -> ModernShorts.launch(host,state,state.feed.items.indexOf(item)));
            PressFeedback.apply(menu);
            PressFeedback.apply(this);
        }
        void bind(ModernShorts.Item i) {
            item=i;
            title.setText(i.title);
            access$400(views,i);
            ShortsCard274.bindDate(date,i.posted);
            duration.setText(i.duration>0?DateUtils.formatElapsedTime(i.duration):"");
            ((View)duration).setVisibility(i.duration>0?0:8);
            access$500(image,i);
            PlayingRows265.bind(this,image,title,i.id);
            PaidVideos.show(paid,i.paid);
        }
        @Override protected void onMeasure(int w,int h) { super.onMeasure(w,ListLayout279.cardHeightSpec(this,w)); }
    }
    private static final class OrderRow extends LinearLayout {
        final TextView title, views, date;
        final ImageView image;
        ModernShorts.Item item;
        OrderRow(Context c) {
            super(c);
            setLayoutParams(new AbsListView.LayoutParams(-1,access$100(c,82)));
            setPadding(access$100(c,10),0,access$100(c,8),0);
            setGravity(16);
            image=new ImageView(c);
            image.setScaleType(ImageView.ScaleType.CENTER_CROP);
            addView(image,new LinearLayout.LayoutParams(access$100(c,44),access$100(c,58)));
            LinearLayout info=new LinearLayout(c);
            info.setOrientation(1);
            ((View)info).setPadding(access$100(c,10),0,0,0);
            TypedValue value=new TypedValue();
            c.getTheme().resolveAttribute(0x1010036,value,true);
            int ink=value.resourceId==0?value.data:c.getColorStateList(value.resourceId).getDefaultColor();
            title=access$200(c,14,ink);
            title.setMaxLines(2);
            title.setEllipsize(TextUtils.TruncateAt.END);
            views=access$200(c,12,ink);
            date=access$200(c,11,ink);
            info.addView(title);info.addView(views);info.addView(date);
            addView(info,new LinearLayout.LayoutParams(0,-2,1f));
            TextView grip=access$200(c,22,ink);
            grip.setText("≡");
            ReorderMotion98.grip(grip);
            grip.setGravity(17);
            ((View)grip).setContentDescription(access$300(c,"並べ替え","Reorder","重新排序"));
            ((View)grip).setOnTouchListener((v,e) -> e.getActionMasked()==0 && v.startDragAndDrop(ClipData.newPlainText("",""),ReorderMotion98.shadow(this),item,0));
            addView(grip,new LinearLayout.LayoutParams(access$100(c,48),-1));
        }
        void bind(ModernShorts.Item i){ShortsList278.bindOrderRow(this,i);}
    }
}
