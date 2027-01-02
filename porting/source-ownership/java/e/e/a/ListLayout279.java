package e.e.a;

import android.content.Context;
import android.os.Build;
import android.view.View;
import android.view.ViewGroup;
import android.view.inputmethod.InputMethodManager;
import android.widget.LinearLayout;
import android.widget.FrameLayout;
import android.widget.ScrollView;
import android.widget.TextView;
import java.util.ArrayList;
import java.util.List;

/** List presentation and layout only; session and playback owners are unchanged. */
final class ListLayout279 {
    private ListLayout279() {}

    static ScrollView find(View view) {
        if (view instanceof ScrollView) return (ScrollView)view;
        if (view instanceof ViewGroup) {
            ViewGroup group=(ViewGroup)view;
            for(int i=0;i<group.getChildCount();i++){
                ScrollView found=find(group.getChildAt(i)); if(found!=null)return found;
            }
        }
        return null;
    }

    static CatalogReorder98.Item item(View view) {return (CatalogReorder98.Item)view.getTag();}
    static View row(View view) {return ((LinearLayout)view).getChildAt(0);}
    static void clearHover(CatalogReorder98 owner) {
        if(owner.hovered!=null){owner.hovered.setBackgroundColor(0);owner.hovered=null;}
    }
    static ArrayList<String> ids(CatalogReorder98 owner,List<View> views,int kind) {
        ArrayList<String> result=new ArrayList<>();
        for (View view:views) if(item(view).kind==kind) result.add(item(view).id);
        return result;
    }

    static String breakdown(Context context,boolean folders,boolean matches,int folderCount,int listCount) {
        String text;
        if(folders){
            text=PlaylistCatalogD2.tr(context,
                new StringBuilder("フォルダー").append(folderCount).append("・プレイリスト").append(listCount).toString(),
                new StringBuilder("Folders: ").append(folderCount).append(" · Playlists: ").append(listCount).toString(),
                new StringBuilder("資料夾 ").append(folderCount).append("・播放清單 ").append(listCount).toString());
        }else{
            text=PlaylistCatalogD2.tr(context,
                new StringBuilder("プレイリスト").append(listCount).append("件").toString(),
                new StringBuilder("Playlists: ").append(listCount).toString(),
                new StringBuilder("播放清單 ").append(listCount).append(" 筆").toString());
        }
        if(matches)text=new StringBuilder(String.valueOf(PlaylistCatalogD2.tr(context,"一致: ","Matches: ","符合："))).append(text).toString();
        return text;
    }

    static void detach(View view) {
        if(view.getParent() instanceof ViewGroup) ((ViewGroup)view.getParent()).removeView(view);
    }

    static void hideIme(PlaylistCatalogD2 owner) {
        InputMethodManager input=(InputMethodManager)owner.c.getSystemService("input_method");
        if(input!=null&&owner.query.hasFocus()) input.hideSoftInputFromWindow(owner.query.getWindowToken(),0);
        owner.query.clearFocus();
    }

    static void place(PlaylistCatalogD2 owner,View heading,View anchor) {
        int position=owner.host.rows.indexOfChild(anchor);
        if(position<0)return;
        if(position>0&&owner.host.rows.getChildAt(position-1)==heading)return;
        detach(heading);
        owner.host.rows.addView(heading,owner.host.rows.indexOfChild(anchor));
    }

    static TextView section(PlaylistCatalogD2 owner,String title) {
        TextView text=new TextView(owner.c);
        text.setText(title);
        text.setTextSize(12f);
        int ink=PlaylistVisualD2.ink(PlaylistVisualD2.surface(owner.c));
        int mixed=PlaylistVisualD2.mix(ink,PlaylistVisualD2.surface(owner.c),25);
        text.setTextColor(PlaylistVisualD2.legible(mixed,PlaylistVisualD2.surface(owner.c)));
        text.setPaddingRelative(PlaylistVisualD2.dp(owner.c,2),PlaylistVisualD2.dp(owner.c,4),0,PlaylistVisualD2.dp(owner.c,1));
        if(Build.VERSION.SDK_INT>=28)text.setAccessibilityHeading(true);
        return text;
    }

    static int cardHeightSpec(FrameLayout card,int widthSpec) {
        return View.MeasureSpec.makeMeasureSpec(ShortsCard274.cardHeight(card,View.MeasureSpec.getSize(widthSpec)),View.MeasureSpec.EXACTLY);
    }
}
