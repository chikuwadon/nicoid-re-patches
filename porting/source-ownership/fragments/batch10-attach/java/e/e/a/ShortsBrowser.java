package e.e.a;
import android.app.Activity;
import android.content.Context;
import android.content.SharedPreferences;
import android.widget.LinearLayout;
import android.widget.TextView;
import android.widget.GridView;
import android.widget.PopupMenu;
import android.widget.AbsListView;
import android.view.View;
import android.view.ViewGroup;
import java.util.WeakHashMap;
import java.util.Random;

/** Current Shorts attachment/menu selection projection; never a runtime enclosing donor. */
final class ShortsBrowser {
    private static final WeakHashMap<ModernShorts.Home,Long> randomSeeds=new WeakHashMap<>();
    private static int dp(Context c,int size){return PanelUi.dp(c,size);}
    private static SharedPreferences prefs(Context c){throw new AssertionError();}
    private static String[] sortNames(Context c){throw new AssertionError();}
    static void render(Activity host,ModernShorts.State state,ModernShorts.Home home){throw new AssertionError();}

    static void attach(final Activity host,final ModernShorts.State state,final ModernShorts.Home home) {
        LinearLayout root=home.root;
        int inset=dp(host,8);
        ((View)root).setPadding(inset,((View)root).getPaddingTop(),inset,((View)root).getPaddingBottom());
        ShortsChrome274.search(root,home.query,home.search);
        ViewGroup previous=(ViewGroup)((View)home.rows).getParent();
        int gridIndex=root.indexOfChild(previous);
        ViewGroup.LayoutParams oldParams=previous.getLayoutParams();
        root.removeView(previous);
        home.grid=new ShortsCard274.Grid(host);
        home.grid.setNumColumns(2);
        home.grid.setStretchMode(2);
        home.grid.setVerticalSpacing(inset);
        home.grid.setHorizontalSpacing(inset);
        home.grid.setClipToPadding(false);
        home.grid.setSelector(android.R.color.transparent);
        home.grid.setOnScrollListener(new AbsListView.OnScrollListener(){
            boolean scrolling;
            public void onScrollStateChanged(AbsListView view,int scrollState){scrolling=scrollState!=0;}
            public void onScroll(AbsListView view,int first,int visible,int total){
                if(scrolling&&first+visible>=total-12)ModernShorts.loadMoreHome(host,state,home);
            }
        });
        root.addView(home.grid,gridIndex,oldParams);
        LinearLayout status=new LinearLayout(host);
        status.setGravity(16);
        int index=root.indexOfChild(home.message);
        root.removeView(home.message);
        status.addView(home.message,new LinearLayout.LayoutParams(0,-2,1f));
        home.sort=new TextView(host);
        home.sort.setGravity(0x800015);
        ((View)home.sort).setPadding(inset,0,inset,0);
        home.sort.setTextColor(UiDialogs.accent(host));
        status.addView(home.sort,new LinearLayout.LayoutParams(-2,dp(host,48)));
        ((View)home.sort).setOnClickListener(view->{
            PopupMenu popup=new PopupMenu(UiTheme191.context(host),view);
            String[] names=sortNames(host);
            for(int i=0;i<names.length;i++)popup.getMenu().add(0,i,i,names[i]);
            popup.setOnMenuItemClickListener(item->{
                home.order=item.getItemId();
                if(home.order==5)randomSeeds.put(home,new Random().nextLong());
                prefs(host).edit().putInt("shorts_display_order",home.order).apply();
                render(host,state,home);
                home.grid.setSelection(0);
                return true;
            });
            popup.show();
            UiDialogs.nativeChoice260(host);
        });
        TextView sort=home.sort;
        ShortsChrome274.status(home.message,sort,home.progress);
        root.addView(status,index,new LinearLayout.LayoutParams(-1,-2));
        int order=Math.max(0,Math.min(5,prefs(host).getInt("shorts_display_order",0)));
        home.order=order;
        String label=sortNames(((View)root).getContext())[order];
        ShortsChrome274.sortLabel(home.sort,label,order);
        ShortsChrome274.finish(root,home.grid);
    }
}
