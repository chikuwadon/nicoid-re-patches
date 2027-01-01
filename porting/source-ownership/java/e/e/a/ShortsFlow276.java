package e.e.a;

import android.content.Context;
import android.preference.Preference;
import android.preference.PreferenceGroup;
import android.view.View;
import java.util.ArrayList;
import java.util.HashMap;
import java.util.HashSet;

/** Current Shorts feed admission, saved-order rank, selection and preview rules. */
final class ShortsFlow276 {
    private ShortsFlow276() {}

    static int append(Context context, ModernShorts.Feed feed, ArrayList<ModernShorts.Item> incoming) {
        int before = feed.items.size();
        int blocked = 0, limit = 0, duplicates = 0;
        ContentFilter.Rules rules = ContentFilter.rules(context);
        HashSet<String> seen = new HashSet<>();
        for (Object row : feed.items) seen.add(((ModernShorts.Item) row).id);
        for (ModernShorts.Item item : incoming) {
            if (rules.blocked(item.title, item.channel)) blocked++;
            else if (feed.items.size() >= 200) limit++;
            else if (!seen.add(item.id)) duplicates++;
            else feed.items.add(item);
        }
        int added = feed.items.size() - before;
        ShortsBrowser.filters(added, blocked, limit, duplicates);
        return added;
    }

    static int savedRank(HashMap map, ModernShorts.Item item) {
        return ((Integer) map.getOrDefault(item.id, Integer.MAX_VALUE)).intValue();
    }

    static boolean containsPreferenceKey(Preference preference, String key) {
        if (key.equals(preference.getKey())) return true;
        if (preference instanceof PreferenceGroup) {
            PreferenceGroup group = (PreferenceGroup) preference;
            for (int i = 0; i < group.getPreferenceCount(); i++)
                if (containsPreferenceKey(group.getPreference(i), key)) return true;
        }
        return false;
    }

    static void moveShortPreview(ModernShorts.State state, float distance) {
        View video = state.video;
        float bound = video.getHeight() * 0.25f;
        video.setTranslationY(Math.max(-bound, Math.min(bound, distance * 0.5f)));
    }

    static void resetShortPreview(ModernShorts.State state) {
        View video = state.video;
        if (video.getTranslationY() != 0f)
            video.animate().translationY(0f).setDuration(130L).start();
    }
}
