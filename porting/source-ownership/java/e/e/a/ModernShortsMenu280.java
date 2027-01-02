package e.e.a;

import android.content.Intent;
import android.util.Log;
import java.util.ArrayList;

/** Existing reflective stock menu entry adapter; no playback or UI state. */
final class ModernShortsMenu280 {
    private ModernShortsMenu280() {}

    static void addMenuRow(ArrayList<?> rows, boolean category, String title, String summary,
                           Intent intent, int action) {
        try {
            Class.forName("com.sauzask.nicoid.NicoidTopActivity")
                .getMethod("a", ArrayList.class, boolean.class, String.class, String.class,
                    Intent.class, int.class)
                .invoke(null, rows, category, title, summary, intent, action);
        } catch (Exception e) {
            // Identical diagnostic policy to the existing ModernShorts.log leaf.
            Log.w("nicoid-shorts", e.getClass().getSimpleName());
        }
    }
}
