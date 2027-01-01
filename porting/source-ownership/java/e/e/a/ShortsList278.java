package e.e.a;

import android.content.Context;
import android.graphics.drawable.GradientDrawable;
import android.preference.PreferenceManager;
import android.util.Log;
import android.view.View;
import android.widget.ImageView;
import android.widget.TextView;
import java.util.ArrayList;
import java.util.Arrays;
import java.util.Collections;
import java.util.List;
import java.util.Objects;

/** Shorts list presentation and saved order. Playback and tab/session ownership remain unchanged. */
final class ShortsList278 {
    private ShortsList278() {}
    static void appended(ArrayList<ModernShorts.Item> rows, int added) {
        Log.d("nicoid-shorts", new StringBuilder().append("related parsed=").append(rows.size())
                .append(" added=").append(added).append(" discarded=").append(rows.size()-added).toString());
    }
    static void filters(int accepted, int blocked, int limit, int duplicates) {
        Log.d("nicoid-shorts", new StringBuilder().append("accepted=").append(accepted)
                .append(" blocked=").append(blocked).append(" limit=").append(limit)
                .append(" duplicates=").append(duplicates).toString());
    }
    static List<String> storedOrder(Context context) {
        String saved = PreferenceManager.getDefaultSharedPreferences(context).getString("shorts_manual_order", "");
        return saved.isEmpty() ? Collections.emptyList() : Arrays.asList(saved.split(","));
    }
    static String[] sortNames(Context context) {
        return new String[]{
            PanelUi.tr(context, "取得順", "Feed order", "載入順序"),
            PanelUi.tr(context, "再生数が多い順", "Most viewed", "觀看次數最多"),
            PanelUi.tr(context, "保存した並び順", "Saved order", "已儲存順序"),
            PanelUi.tr(context, "投稿日が新しい順", "Newest first", "最新發布"),
            PanelUi.tr(context, "いいね数が多い順", "Most liked", "最多讚"),
            PanelUi.tr(context, "ランダム", "Random", "隨機")};
    }
    static GradientDrawable round(Context context, int color, int radius) {
        GradientDrawable drawable = new GradientDrawable();
        drawable.setColor(color);
        drawable.setCornerRadius(PanelUi.dp(context, radius));
        return drawable;
    }
    static TextView text(Context context, int size, int color) {
        TextView text = new TextView(context);
        text.setTextSize(size);
        text.setTextColor(color);
        return text;
    }
    static void showCounts(TextView text, ModernShorts.Item item) {
        ShortsCard274.counts(text, item.views, item.comments, item.likes);
    }
    static void bindThumbnail(ImageView image, ModernShorts.Item item) {
        if (Objects.equals(image.getTag(), item.thumbnail)) return;
        image.setTag(item.thumbnail);
        image.setImageDrawable(null);
        TextView text = new TextView(image.getContext());
        String url = item.thumbnail;
        ThumbnailCorners.apply(image);
        ShortImages.load(url, image, text);
    }
    static void bindOrderRow(ShortsBrowser.OrderRow row, ModernShorts.Item item) {
        row.item = item;
        row.title.setText(item.title);
        showCounts(row.views, item);
        row.date.setText(item.posted);
        row.date.setVisibility(item.posted == null ? View.GONE : View.VISIBLE);
        bindThumbnail(row.image, item);
    }
}
