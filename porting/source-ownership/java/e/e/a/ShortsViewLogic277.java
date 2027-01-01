package e.e.a;
import android.app.Activity;
import android.content.Context;
import android.graphics.PorterDuff;
import android.os.SystemClock;
import android.util.TypedValue;
import android.widget.ProgressBar;
import java.util.WeakHashMap;

/** Current leaf rules; lifecycle and scheduling stay in their existing owners. */
final class ShortsViewLogic277 {
    private ShortsViewLogic277() {}
    static boolean active(WeakHashMap states, Activity host) {
        ModernShorts.State state = (ModernShorts.State) states.get(host);
        return state != null && !state.dead && !state.normalPresentation && state.video != null;
    }
    static void cooldown(ModernShorts.Home home) {
        home.prefetchDeadline = SystemClock.elapsedRealtime() + 5000L;
    }
    static int dp(Context context, int value) {
        return Math.round(context.getResources().getDisplayMetrics().density * value);
    }
    static int color(Context context, int attr, int fallback) {
        TypedValue value = new TypedValue();
        if (!context.getTheme().resolveAttribute(attr, value, true)) return fallback;
        if (value.resourceId != 0) {
            try { return context.getResources().getColorStateList(value.resourceId).getDefaultColor(); }
            catch (Exception ignored) {}
        }
        return value.data;
    }
    static void tint(Context context, ProgressBar bar) {
        bar.getIndeterminateDrawable().mutate().setColorFilter(
                color(context, 0x7f03005e, -0xad335d), PorterDuff.Mode.SRC_IN);
    }
}
