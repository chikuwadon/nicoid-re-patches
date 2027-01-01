package e.e.a;

import java.util.ArrayList;
import java.util.UUID;

/** Compile-only enclosing shell. Only Item and Feed are output to the program. */
final class ModernShorts {
    private static final class Item {
        final String id, title, thumbnail, channel;
        final boolean paid;
        int views, likes, comments, duration;
        String posted;

        Item(String id, String title) { this(id, title, ""); }
        Item(String id, String title, String thumbnail) { this(id, title, thumbnail, ""); }
        Item(String id, String title, String thumbnail, String channel) {
            this.id = id;
            this.title = title;
            this.thumbnail = thumbnail == null ? "" : thumbnail;
            this.channel = channel;
            paid = PaidVideos.required(id);
            views = -1;
            likes = -1;
            comments = -1;
        }
    }

    private static final class Feed {
        boolean continuous, fixed;
        final String key = UUID.randomUUID().toString();
        final ArrayList<Item> items = new ArrayList<>();

        Feed() {}
        // Retain the existing synthetic constructor's binary ABI. Its
        // synthetic DEX access flag is restored by the guarded normalizer.
        Feed(Feed ignored) { this(); }
    }
}
