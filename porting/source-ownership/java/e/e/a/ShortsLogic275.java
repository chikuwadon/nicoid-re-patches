package e.e.a;

import java.util.ArrayList;
import java.util.LinkedHashSet;
import org.json.JSONObject;

/** Existing Shorts selection and thumbnail rules, with explicit Java ownership. */
final class ShortsLogic275 {
    private ShortsLogic275() {}

    static String nextAnchor(ModernShorts.State state, ModernShorts.Home home) {
        if (home.anchors == null) home.anchors = new LinkedHashSet();
        ArrayList items = state.feed.items;
        int count = items.size();
        if (count >= 200) return null;
        int start = (int) ((home.anchors.size() * 0.61803398875d % 1.0d) * count);
        for (int i = 0; i < count; i++) {
            String id = ((ModernShorts.Item) items.get((start + i) % count)).id;
            if (home.anchors.add(id)) return id;
        }
        return null;
    }

    static String thumbnail(JSONObject root, JSONObject video) {
        String url = thumbnailObject(video);
        if (url != null) return url;
        url = thumbnailObject(root);
        return url == null ? "" : url;
    }

    private static String thumbnailObject(JSONObject source) {
        if (source == null) return null;
        JSONObject thumb = source.optJSONObject("thumbnail");
        if (thumb != null) {
            String url = thumb.optString("shortUrl", "");
            if (url.startsWith("https://")) return url;
            url = thumb.optString("largeUrl", "");
            if (url.startsWith("https://")) return url;
            url = thumb.optString("middleUrl", "");
            if (url.startsWith("https://")) return url;
            url = thumb.optString("url", "");
            if (url.startsWith("https://")) return url;
            url = thumb.optString("listingUrl", "");
            if (url.startsWith("https://")) return url;
        }
        String url = source.optString("thumbnailUrl", "");
        return url.startsWith("https://") ? url : null;
    }
}
