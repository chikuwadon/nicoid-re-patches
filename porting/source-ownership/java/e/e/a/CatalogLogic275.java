package e.e.a;

import java.text.Normalizer;
import java.util.ArrayList;
import java.util.LinkedHashMap;
import java.util.Locale;

/** Catalog search, thumbnail URL normalization and existing layout/state calculations. */
final class CatalogLogic275 {
    private CatalogLogic275() {}

    static String fold(String value) {
        return Normalizer.normalize(value, Normalizer.Form.NFKC).trim().toLowerCase(Locale.ROOT);
    }

    static boolean match(String text, String foldedQuery) {
        return foldedQuery.isEmpty() || fold(text).contains(foldedQuery);
    }

    static String normalize(String value) {
        String url = value.trim();
        if (url.startsWith("https://")) return url;
        if (url.startsWith("//")) return "https:" + url;
        if (url.startsWith("http://")) return "https://" + url.substring(7);
        return "";
    }

    static int outside(int first, int second) {
        return Math.max(0, first - second);
    }

    static int tailPadding(int full, int visible, int bar, int extra, boolean includeBar) {
        int outside = outside(full, visible);
        int other = includeBar ? Math.max(0, full - bar) : 0;
        return Math.max(outside, other) + extra;
    }

    static String currentGroup(String owner) {
        return owner == null || "@unfiled".equals(owner) ? "" : owner;
    }

    static boolean changed(LinkedHashMap<?, ?> moves, ArrayList<?> shown, ArrayList<?> original) {
        return !moves.isEmpty() || !shown.equals(original);
    }
}
