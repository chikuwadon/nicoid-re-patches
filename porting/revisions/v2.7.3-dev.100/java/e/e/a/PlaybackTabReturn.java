package e.e.a;

import android.app.Service;
import android.content.Context;
import android.content.res.ColorStateList;
import android.graphics.Color;
import android.graphics.drawable.GradientDrawable;
import android.graphics.drawable.RippleDrawable;
import android.os.Bundle;
import android.view.Gravity;
import android.view.View;
import android.widget.Button;
import android.widget.LinearLayout;
import android.widget.RelativeLayout;
import android.widget.TextView;
import java.lang.ref.WeakReference;
import java.lang.reflect.Field;
import java.lang.reflect.Method;
import java.util.WeakHashMap;

/** Passive video-tab presentation; the service exclusively owns playback. */
public final class PlaybackTabReturn {
    private static final WeakHashMap<Object, Boolean> passive = new WeakHashMap<>();
    private static WeakReference<Service> session = new WeakReference<>(null);
    private PlaybackTabReturn() {}

    public static void started(Service service) { session = new WeakReference<>(service); }
    public static void destroyed(Service service) {
        if (session.get() == service) session.clear();
    }

    private static Object field(Object target, String name) throws ReflectiveOperationException {
        Class<?> c = target instanceof Class ? (Class<?>) target : target.getClass();
        while (c != null) {
            try {
                Field f = c.getDeclaredField(name);
                f.setAccessible(true);
                return f.get(target instanceof Class ? null : target);
            } catch (NoSuchFieldException e) { c = c.getSuperclass(); }
        }
        throw new NoSuchFieldException(name);
    }

    static Service activeService() {
        return session.get();
    }

    static boolean matches(Service service, Object id) {
        if (service == null || !(id instanceof String)) return false;
        try {
            Object actualId = field(service, "f");
            Object video = field(service, "e");
            Object loader = field(service, "z");
            return video != null && loader != null && HistoryRules.same((String)id, actualId)
                && HistoryRules.same((String)id, field(service.getClass(), "q0"))
                && PopupReturn244.pending == null;
        } catch (ReflectiveOperationException | RuntimeException e) { return false; }
    }

    public static boolean isPassive(Object fragment) { return passive.containsKey(fragment); }

    public static boolean install(Object fragment) {
        if (!VideoTabInlineController248.quietMountReturn(fragment)) return false;
        Service service = activeService();
        try {
            Object id = field(fragment, "b0");
            if (!matches(service, id)) return false;
            View root = (View)field(fragment, "x1");
            Context context = root.getContext();
            int layoutId = context.getResources().getIdentifier("videoLayout", "id", context.getPackageName());
            View region = root.findViewById(layoutId);
            if (!(region instanceof RelativeLayout)) return false;
            RelativeLayout parent = (RelativeLayout)region;
            if (Boolean.TRUE.equals(field(fragment,"x0"))) return false;
            Card card = new Card(context, fragment, (String)id, service);
            // These flags belong only to the new tab fragment, not the service.
            // Native onCreateView must keep its original fingerprint and skip
            // both its same-video and any-popup teardown branches.
            Field popup = fragment.getClass().getField("E0");
            Field same = fragment.getClass().getField("G0");
            popup.setBoolean(fragment,false);
            same.setBoolean(fragment,false);
            // Keep the native player area geometry, but make its controls and surface passive.
            for (int i = 0; i < parent.getChildCount(); i++) {
                View child = parent.getChildAt(i);
                child.setVisibility(View.INVISIBLE);
                child.setImportantForAccessibility(View.IMPORTANT_FOR_ACCESSIBILITY_NO_HIDE_DESCENDANTS);
            }
            parent.addView(card, new RelativeLayout.LayoutParams(-1, -1));
            passive.put(fragment, Boolean.TRUE);
            try {
                fragment.getClass().getMethod("a",android.content.res.Configuration.class)
                    .invoke(fragment,new Object[]{null});
            } catch (ReflectiveOperationException | RuntimeException ignored) { }
            // Copy only the service's display metadata; never share its loader or model.
            try {
                Object data = field(service.getClass(), "s0");
                if (data instanceof Bundle) {
                    Method m = fragment.getClass().getMethod("a", Bundle.class);
                    m.invoke(fragment, new Bundle((Bundle)data));
                }
            } catch (ReflectiveOperationException | RuntimeException ignored) { }
            return true;
        } catch (ReflectiveOperationException | RuntimeException e) {
            return false;
        }
    }

    private static String localized(Context context, String ja, String en, String zh) {
        return PanelUi.tr(context,ja,en,zh);
    }

    static String label(Context context, Service service) {
        if (DirectBackground235.owns(service) || VideoMiniPlayer.isAudioOnly(service))
            return localized(context,"ミニプレーヤーで再生中", "Playing in mini player", "正在迷你播放器中播放");
        if (DirectBackground235.background(service))
            return localized(context,"バックグラウンド再生中", "Playing in background", "正在后台播放");
        return localized(context,"ポップアップ再生中", "Playing in pop-up", "正在弹窗中播放");
    }

    private static int dp(Context c, int dp) {
        return Math.round(dp * c.getResources().getDisplayMetrics().density);
    }
    private static GradientDrawable shape(Context c, int color, int radius) {
        GradientDrawable d = new GradientDrawable();
        d.setColor(color);
        d.setCornerRadius(dp(c, radius));
        return d;
    }

    static final class Card extends LinearLayout implements Runnable, View.OnClickListener {
        private final WeakReference<Object> fragment;
        private final WeakReference<Service> expected;
        private final String id;
        private final TextView status;
        private final Button back;
        private boolean busy;

        Card(Context c, Object fragment, String id, Service service) {
            super(c);
            this.fragment = new WeakReference<>(fragment);
            this.expected = new WeakReference<>(service);
            this.id = id;
            setOrientation(VERTICAL);
            setGravity(Gravity.CENTER);
            setPadding(dp(c,12), dp(c,8), dp(c,12), dp(c,8));
            setClickable(true);
            int surface = UiDialogs.surface(c);
            // No cross-window sampling: the retained external surface is not a glass source.
            // Respect the normal-control glass preference with a neutral translucent panel.
            if (UiDialogs.glassPref27(c, "nicoid_glass_normal_controls"))
                surface = (surface & 0x00ffffff) | 0xe6000000;
            setBackground(shape(c, surface, 20));
            int ink = DynamicTheme.textColor(this);
            TextView icon = new TextView(c);
            icon.setText("▷");
            icon.setTextColor(ink);
            icon.setGravity(Gravity.CENTER);
            icon.setTextSize(26);
            GradientDrawable ring = shape(c, Color.TRANSPARENT, 30);
            ring.setStroke(dp(c,2), ink);
            icon.setBackground(ring);
            icon.setImportantForAccessibility(View.IMPORTANT_FOR_ACCESSIBILITY_NO);
            addView(icon, new LinearLayout.LayoutParams(dp(c,42),dp(c,42)));
            status = new TextView(c);
            status.setTextColor(ink);
            status.setTextSize(16);
            status.setGravity(Gravity.CENTER);
            LinearLayout.LayoutParams textParams = new LinearLayout.LayoutParams(-1,-2);
            textParams.topMargin = dp(c,8);
            addView(status,textParams);
            back = new Button(c);
            back.setAllCaps(false);
            back.setText(localized(c,"通常再生に戻す", "Return to normal playback", "返回普通播放"));
            back.setTextColor(UiDialogs.accent(c));
            back.setMinHeight(dp(c,48));
            back.setPadding(dp(c,20),0,dp(c,20),0);
            GradientDrawable pill = shape(c, Color.TRANSPARENT, 32);
            pill.setStroke(dp(c,1), UiDialogs.accent(c));
            back.setBackground(new RippleDrawable(ColorStateList.valueOf(PressFeedback.neutral(c)),pill,shape(c,Color.WHITE,32)));
            back.setOnClickListener(this);
            LinearLayout.LayoutParams buttonParams = new LinearLayout.LayoutParams(-2,-2);
            buttonParams.topMargin = dp(c,8);
            addView(back,buttonParams);
            status.setText(label(c,service));
        }

        @Override protected void onAttachedToWindow() {
            super.onAttachedToWindow();
            run();
        }
        @Override protected void onDetachedFromWindow() {
            removeCallbacks(this);
            super.onDetachedFromWindow();
        }
        @Override public void run() {
            Service service = expected.get();
            if (service != null && service == activeService() && matches(service,id)) {
                String next = label(getContext(),service);
                if (!next.contentEquals(status.getText())) status.setText(next);
                busy = false;
                back.setEnabled(true);
            } else if (PopupReturn244.pending == null) {
                String next = localized(getContext(),"再生終了", "Playback ended", "播放已结束");
                if (!next.contentEquals(status.getText())) status.setText(next);
                back.setEnabled(true);
                busy = false;
            } else {
                back.setEnabled(false);
            }
            if (isAttachedToWindow()) postDelayed(this,650);
        }
        @Override public void onClick(View v) {
            if (busy || !isAttachedToWindow() || PopupReturn244.pending != null) return;
            Service service = expected.get();
            Object f = fragment.get();
            if (f == null) return;
            busy = true;
            back.setEnabled(false);
            if (service != null && service == activeService() && matches(service,id)) {
                PlaybackReturn.open(service);
            } else {
                try { VideoTabInlineController248.reloadPassiveReturn(f); } catch (Exception e) { busy = false; back.setEnabled(true); }
            }
        }
    }
}
