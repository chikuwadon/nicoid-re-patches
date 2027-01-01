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

    // Retain the actual current class layout; lifecycle behavior stays in the
    // existing enclosing ModernShorts implementation.
    private static final class Home {
        String account, pendingAnchor;
        java.util.LinkedHashSet anchors;
        android.widget.GridView grid;
        int initialPages, order;
        boolean loadingMore, pendingInitial, searching;
        long prefetchDeadline;
        android.widget.TextView message, sort;
        android.widget.ProgressBar progress;
        android.widget.EditText query;
        ShortsChrome274.Anchor recommendationAnchor;
        Feed recommendations;
        android.widget.ImageButton refresh;
        android.widget.Button retry, search;
        android.widget.LinearLayout root, rows;

        private Home() {}
        Home(Home ignored) { this(); }
    }

    private static final class State {
        android.view.View bar, video;
        boolean blocked, busy, cancelling, controlsTapped, dead, dragging;
        boolean home, homeVisible, launching, normalPresentation, returnFromNormal;
        android.view.ViewTreeObserver.OnPreDrawListener controlsListener;
        android.view.ViewTreeObserver.OnGlobalLayoutListener listener;
        long downTime, returnPosition;
        Feed feed;
        Home homeView;
        int index;
        android.widget.TextView number;
        android.widget.ProgressBar progress;
        Runnable redraw, resumeRequest;
        NetworkTask request;
        String requestAccount;
        float x,y;

        private State() {}
        State(State ignored) { this(); }
    }

    private interface Result {
        void done(ArrayList<Item> items, Exception error);
    }
}
