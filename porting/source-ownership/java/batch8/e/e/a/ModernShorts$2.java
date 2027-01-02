package e.e.a;

import android.app.Activity;
import android.app.Application;
import android.content.Context;
import android.content.Intent;
import android.os.Bundle;
import android.view.View;
import android.view.ViewTreeObserver;
import android.widget.ListView;

/**
 * Current lifecycle adapter, using the original enclosing class's stable
 * accessors. No enclosing implementation or playback owner is replaced.
 */
class ModernShorts$2 implements Application.ActivityLifecycleCallbacks {
    public void onActivityCreated(Activity activity, Bundle state) { }
    public void onActivityStarted(Activity activity) { }

    public void onActivityResumed(Activity activity) {
        NicoliveEntry.refreshMenu(activity);
        ModernShorts.State state = (ModernShorts.State) ModernShorts.access$1().get(activity);
        if (state != null && state.home) {
            state.launching = false;
            state.homeVisible = true;
        }
        if (state != null && !state.dead) {
            if (state.returnFromNormal && !state.home) {
                state.returnFromNormal = false;
                ModernShorts.access$2(state.feed);
                Intent fresh = ModernShorts.access$3(activity, ((ModernShorts.Item)state.feed.items.get(state.index)).id)
                    .putExtra("nicoid_re_shorts", true)
                    .putExtra("nicoid_re_shorts_session", state.feed.key)
                    .putExtra("nicoid_re_shorts_index", state.index)
                    .putExtra("title", ((ModernShorts.Item)state.feed.items.get(state.index)).title)
                    .putExtra("nicoid_resume_position", state.returnPosition);
                activity.startActivity(fresh);
                activity.finish();
                activity.overridePendingTransition(0, 0);
                return;
            }
            if (state.redraw != null) state.redraw.run();
            if (!state.busy && state.resumeRequest != null) {
                Runnable resume = state.resumeRequest;
                state.resumeRequest = null;
                resume.run();
            }
        }
        ShortImages.resume(activity);
        int generation = ModernShorts.access$4().containsKey(activity)
            ? ((Integer) ModernShorts.access$4().get(activity)) + 1 : 1;
        ModernShorts.access$4().put(activity, generation);
        ModernShorts.access$5(activity, generation);
        Boolean prior = (Boolean) ModernShorts.access$6().get(activity);
        boolean now = ModernShorts.access$7(activity).getBoolean("show_shorts_menu", true);
        if (prior != null && prior != now) {
            View menu = ModernShorts.access$8(activity, "menu_listview");
            if (menu instanceof ListView) {
                try {
                    Class.forName("com.sauzask.nicoid.NicoidTopActivity")
                        .getMethod("a", Context.class, ListView.class)
                        .invoke(null, activity, menu);
                } catch (Exception e) {
                    ModernShorts.access$9(e);
                }
            }
            ModernShorts.access$6().put(activity, now);
        }
    }

    public void onActivityPaused(Activity activity) {
        ModernShorts.State state = (ModernShorts.State) ModernShorts.access$1().get(activity);
        if (state != null) {
            state.homeVisible = false;
            ModernShorts.cancelPrefetch277(state);
        }
        Integer generation = (Integer) ModernShorts.access$4().get(activity);
        ModernShorts.access$4().put(activity, generation == null ? 1 : generation + 1);
    }

    public void onActivityStopped(Activity activity) {
        ModernShorts.State state = (ModernShorts.State) ModernShorts.access$1().get(activity);
        if (state != null) {
            ModernShorts.access$10(state);
            if (state.progress != null) ((View) state.progress).setVisibility(View.GONE);
        }
        ShortImages.cancel(activity);
    }

    public void onActivitySaveInstanceState(Activity activity, Bundle state) { }

    public void onActivityDestroyed(Activity activity) {
        ModernShorts.State state = (ModernShorts.State) ModernShorts.access$1().remove(activity);
        ModernShorts.access$6().remove(activity);
        if (state != null) {
            state.dead = true;
            ModernShorts.access$10(state);
            state.resumeRequest = null;
            state.redraw = null;
            ShortImages.cancel(activity);
            if (state.listener != null) {
                ViewTreeObserver observer = activity.findViewById(android.R.id.content).getViewTreeObserver();
                if (observer.isAlive()) {
                    observer.removeOnGlobalLayoutListener(state.listener);
                    if (state.controlsListener != null) observer.removeOnPreDrawListener(state.controlsListener);
                }
            }
        }
    }
}
