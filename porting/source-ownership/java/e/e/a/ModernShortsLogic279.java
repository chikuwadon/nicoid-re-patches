package e.e.a;

import android.app.Activity;
import android.content.Context;
import android.content.SharedPreferences;
import android.preference.PreferenceManager;
import android.util.Log;
import android.view.View;

import java.lang.reflect.Field;
import java.util.ArrayList;
import java.util.Iterator;
import java.util.Map;

/** Existing stateless lookup, menu filtering and refresh reflection leaves. */
final class ModernShortsLogic279 {
    private ModernShortsLogic279() {}

    static View find(Activity activity, String name) {
        int id = activity.getResources().getIdentifier(name, "id", activity.getPackageName());
        return activity.findViewById(id);
    }

    static SharedPreferences prefs(Context context) {
        return PreferenceManager.getDefaultSharedPreferences(context);
    }

    static boolean hasTitle(Object row, String title) {
        if (row instanceof Map) return title.equals(((Map<?, ?>) row).get("title"));
        for (Class<?> type = row.getClass(); type != null; type = type.getSuperclass()) {
            for (Field field : type.getDeclaredFields()) {
                if (field.getType() != String.class) continue;
                try {
                    field.setAccessible(true);
                    if (title.equals(field.get(row))) return true;
                } catch (Exception ignored) {
                    // Match the original reflection fallback for inaccessible fields.
                }
            }
        }
        return false;
    }

    static void removeMovedMenuRows(ArrayList<?> rows) {
        for (Iterator<?> it = rows.iterator(); it.hasNext();) {
            Object row = it.next();
            if (hasTitle(row, "アプリを再起動") || hasTitle(row, "デバッグログを共有") ||
                hasTitle(row, "その他") || hasTitle(row, "ショート")) it.remove();
        }
    }

    static boolean isRefreshing(View view) {
        try {
            return (Boolean) view.getClass().getMethod("isRefreshing").invoke(view);
        } catch (Exception ignored) {
            return false;
        }
    }

    static void setRefreshing(View view, boolean value) {
        try {
            view.getClass().getMethod("setRefreshing", boolean.class).invoke(view, value);
        } catch (Exception ignored) {
            // Match the old optional SwipeRefreshLayout integration.
        }
    }

    static void log(Exception error) {
        Log.w("nicoid-shorts", error.getClass().getSimpleName());
    }
}
