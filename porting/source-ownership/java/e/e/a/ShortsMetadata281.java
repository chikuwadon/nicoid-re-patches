package e.e.a;

import android.util.Log;
import java.io.IOException;
import java.net.HttpURLConnection;
import java.util.ArrayList;
import org.json.JSONArray;
import org.json.JSONObject;

/** Current Shorts metadata and diagnostic leaves; no playback or request state. */
final class ShortsMetadata281 {
    private ShortsMetadata281() {}

    // The existing commentCount277 pre-hook executes before this leaf.
    static void date(ModernShorts.Item item, JSONObject source, JSONObject video) {
        JSONObject count = video.optJSONObject("count");
        if (count == null) count = source.optJSONObject("count");
        item.likes = count == null ? -1 : count.optInt("like", -1);
        if (item.likes < 0) item.likes = video.optInt("likeCount", source.optInt("likeCount", -1));
        item.posted = ShortsCard274.posted(source, video, item.posted);
    }

    static void response(JSONArray array, ArrayList<?> items, HttpURLConnection connection) {
        int status = -1;
        try {
            if (connection != null) status = connection.getResponseCode();
        } catch (IOException ignored) {
            // Preserve status-only fallback, not a request retry or suppression.
        }
        Log.d("nicoid-shorts", "recommendation HTTP=" + status + " returned=" + array.length() +
            " invalid=" + (array.length() - items.size()));
    }
}
