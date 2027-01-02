package e.e.a;

import android.app.Service;
import android.content.Context;
import android.content.res.ColorStateList;
import android.graphics.Bitmap;
import android.graphics.Canvas;
import android.graphics.Color;
import android.graphics.Paint;
import android.graphics.Path;
import android.graphics.RectF;
import android.graphics.Typeface;
import android.graphics.drawable.BitmapDrawable;
import android.graphics.drawable.Drawable;
import android.graphics.drawable.InsetDrawable;
import android.graphics.drawable.LayerDrawable;
import android.graphics.drawable.GradientDrawable;
import android.graphics.drawable.RippleDrawable;
import android.os.Bundle;
import android.view.Gravity;
import android.view.View;
import android.widget.Button;
import android.widget.ImageView;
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
    private static final WeakHashMap<Object, WeakReference<Service>> other = new WeakHashMap<>();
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

    // A different tab owns its own view/loader, never the active service.
    public static boolean protectsOther(Object fragment) {
        WeakReference<Service> ref = other.get(fragment);
        return ref != null && ref.get() != null && ref.get() == activeService();
    }

    public static void explicitOther(Object fragment) {
        WeakReference<Service> ref = other.remove(fragment);
        Service service = activeService();
        if (ref != null && service != null && ref.get() == service && PopupReturn244.pending == null) {
            service.stopSelf();
        }
    }

    public static boolean install(Object fragment) {
        if (!VideoTabInlineController248.quietMountReturn(fragment)) return false;
        Service service = activeService();
        try {
            Object id = field(fragment, "b0");
            if (!matches(service, id)) {
                // Only a live, internally consistent service may be protected.
                // Do not intercept an explicit return handoff or Cast.
                if (service == null || !(id instanceof String) || Boolean.TRUE.equals(field(fragment,"x0"))) return false;
                Object serviceId = field(service, "f");
                if (!matches(service, serviceId)) return false;
                Field popup = fragment.getClass().getField("E0");
                Field same = fragment.getClass().getField("G0");
                popup.setBoolean(fragment,false);
                same.setBoolean(fragment,false);
                other.put(fragment,new WeakReference<>(service));
                return false; // Keep the new video's own loader and normal controls.
            }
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
        private final ImageView modeIcon;
        private final int surface, accent, ink;
        private int artworkPriority;
        private int artworkChecks = 32;
        private boolean busy;

        Card(Context c, Object fragment, String id, Service service) {
            super(c);
            this.fragment = new WeakReference<>(fragment);
            this.expected = new WeakReference<>(service);
            this.id = id;
            setOrientation(VERTICAL);
            setGravity(Gravity.CENTER);
            setPadding(dp(c,12), dp(c,6), dp(c,12), dp(c,6));
            setClickable(true);
            surface = UiDialogs.surface(c) | 0xff000000;
            accent = UiDialogs.accent(c) | 0xff000000;
            ink = DynamicTheme.textColor(this);
            setBackground(shape(c,surface,0));
            setPadding(dp(c,12), dp(c,6), dp(c,12), dp(c,6));

            modeIcon = new ImageView(c);
            modeIcon.setScaleType(ImageView.ScaleType.FIT_CENTER);
            modeIcon.setPadding(dp(c,10),dp(c,10),dp(c,10),dp(c,10));
            modeIcon.setBackground(shape(c,blend(surface,accent,.16f),15));
            modeIcon.setImportantForAccessibility(View.IMPORTANT_FOR_ACCESSIBILITY_NO);
            addView(modeIcon,new LinearLayout.LayoutParams(dp(c,46),dp(c,46)));
            status = new TextView(c);
            status.setTextColor(ink);
            status.setTextSize(16);
            status.setTypeface(Typeface.create("sans-serif-medium",Typeface.NORMAL));
            status.setGravity(Gravity.CENTER);
            status.setIncludeFontPadding(false);
            LinearLayout.LayoutParams textParams = new LinearLayout.LayoutParams(-1,-2);
            textParams.topMargin = dp(c,8);
            addView(status,textParams);

            back = new Button(c);
            back.setAllCaps(false);
            back.setText(localized(c,"通常再生に戻す", "Return to normal playback", "返回普通播放"));
            back.setTextSize(14);
            back.setTypeface(Typeface.create("sans-serif-medium",Typeface.NORMAL));
            back.setMinHeight(dp(c,48));
            back.setMinimumHeight(dp(c,48));
            back.setBackgroundTintList(null);
            int fill = blend(surface,accent,.27f);
            int foreground = contrast(accent,fill)>=4.5 ? accent : DialogColors.onAccent(fill);
            int disabled = blend(surface,ink,.13f);
            int disabledInk = blend(surface,ink,.58f);
            int[][] states = {{-android.R.attr.state_enabled},{}};
            back.setTextColor(new ColorStateList(states,new int[]{disabledInk,foreground}));
            GradientDrawable pill = shape(c,fill,24);
            pill.setColor(new ColorStateList(states,new int[]{disabled,fill}));
            InsetDrawable body = new InsetDrawable(pill,0,dp(c,4),0,dp(c,4));
            InsetDrawable mask = new InsetDrawable(shape(c,Color.WHITE,24),0,dp(c,4),0,dp(c,4));
            back.setBackground(new RippleDrawable(ColorStateList.valueOf(PressFeedback.neutral(c)),body,mask));
            // Drawable padding is applied by setBackground; specify the final
            // content insets afterwards, independently of the outer pill inset.
            back.setPaddingRelative(dp(c,24),dp(c,8),dp(c,24),dp(c,8));
            back.setMinWidth(0);
            back.setMinimumWidth(0);
            back.setSingleLine(false);
            back.setGravity(Gravity.CENTER);
            Drawable restore = glyph(c,3,foreground);
            restore.setBounds(0,0,dp(c,18),dp(c,18));
            back.setCompoundDrawablesRelative(restore,null,null,null);
            back.setCompoundDrawablePadding(dp(c,8));
            back.setOnClickListener(this);
            LinearLayout.LayoutParams buttonParams = new LinearLayout.LayoutParams(-2,-2);
            buttonParams.topMargin = dp(c,8);
            addView(back,buttonParams);
            renderMode(service);
            refreshArtwork(service);
            status.setText(label(c,service));
        }

        private static final int INFO_THUMB = 0x7f0801b2;

        private static Object readArtworkField(Object target,String name) throws ReflectiveOperationException {
            Class<?> type=target instanceof Class?(Class<?>)target:target.getClass();
            while(type!=null) {
                try {
                    Field f=type.getDeclaredField(name);
                    f.setAccessible(true);
                    return f.get(target instanceof Class?null:target);
                } catch (NoSuchFieldException e) { type=type.getSuperclass(); }
            }
            throw new NoSuchFieldException(name);
        }

        private boolean sameVideo(Bundle data) {
            return data!=null && HistoryRules.same(id,data.getString("videoId"));
        }

        private static boolean usable(Bitmap b) {
            return b!=null && !b.isRecycled() && b.getWidth()>=8 && b.getHeight()>=8;
        }

        // The actual video-info owner and ImageView binding are checked before
        // reading pixels. Never inspect an arbitrary ImageView in another tab.
        private Bitmap displayedThumbnail() throws ReflectiveOperationException {
            Object player=fragment.get();
            if (player==null || !HistoryRules.same(id,readArtworkField(player,"b0"))) return null;
            Object navigator=readArtworkField(player,"B1");
            if (navigator==null) return null;
            Object info=readArtworkField(navigator,"l");
            if (info==null) return null;
            Bundle data=(Bundle)readArtworkField(info,"i0");
            if (!sameVideo(data)) return null;
            String key=Boolean.TRUE.equals(readArtworkField(info,"c0"))?data.getString("thumbImage"):data.getString("videoId");
            if (key==null || key.isEmpty()) return null;
            for (String rootName:new String[]{"Y","Z"}) {
                Object root=readArtworkField(info,rootName);
                if (!(root instanceof View)) continue;
                View found=((View)root).findViewById(INFO_THUMB);
                if (!(found instanceof ImageView) || found.getVisibility()!=View.VISIBLE || !key.equals(found.getTag())) continue;
                Drawable d=((ImageView)found).getDrawable();
                if (d instanceof BitmapDrawable && usable(((BitmapDrawable)d).getBitmap()))
                    return ((BitmapDrawable)d).getBitmap();
            }
            return null;
        }

        // Same process-wide memory lookup as NicoidVideoInfoFragment.a(ImageView).
        // d.e.f.a(Object) is a synchronized LinkedHashMap lookup, returning
        // null on a miss; it cannot load the image or use disk/network.
        private Bitmap cachedThumbnail(Bundle data) throws ReflectiveOperationException {
            if (!sameVideo(data)) return null;
            Class<?> owner=Class.forName("e.e.a.y0",false,getClass().getClassLoader());
            Object cache=readArtworkField(owner,"f");
            if (cache==null) return null;
            Method get=cache.getClass().getMethod("a",Object.class);
            for (String key:new String[]{data.getString("thumbImage"),data.getString("videoId")}) {
                if (key==null || key.isEmpty()) continue;
                Object value=get.invoke(cache,key);
                if (value instanceof Bitmap && usable((Bitmap)value)) return (Bitmap)value;
            }
            return null;
        }

        private Bitmap infoThumbnail(Service service) {
            try {
                Bitmap image=displayedThumbnail();
                if (usable(image)) return image;
            } catch (ReflectiveOperationException | RuntimeException ignored) { }
            try {
                Object data=readArtworkField(service.getClass(),"s0");
                if (data instanceof Bundle) {
                    Bitmap image=cachedThumbnail((Bundle)data);
                    if (usable(image)) return image;
                }
            } catch (ReflectiveOperationException | RuntimeException ignored) { }
            try { return cachedThumbnail(FeedbackMedia.bundle(service)); }
            catch (ReflectiveOperationException | RuntimeException ignored) { return null; }
        }

        // Existing polling only, bounded to ~20 seconds; a notification
        // fallback does not prevent a later video-info thumbnail replacing it.
        // No Glass preference dependency, extra fetch, disk read or capture.
        private void refreshArtwork(Service service) {
            if (artworkPriority==2 || artworkChecks<=0 || getWidth()<=0 || getHeight()<=0) return;
            artworkChecks--;
            Bitmap image=infoThumbnail(service);
            int priority=2;
            if (!usable(image) && artworkPriority==0) {
                try {
                    Bundle data=FeedbackMedia.bundle(service);
                    if (sameVideo(data)) {
                        String key=MediaArtwork248.key(data);
                        Object cached=key==null?null:FeedbackMedia.art.get(key);
                        if (cached instanceof Bitmap) image=(Bitmap)cached;
                    }
                } catch (RuntimeException ignored) { }
                priority=1;
            }
            if (!usable(image)) return;
            try {
                Bitmap blurred=blurredCrop(image,getWidth(),getHeight());
                BitmapDrawable photo=new BitmapDrawable(getResources(),blurred);
                photo.setGravity(Gravity.FILL);
                photo.setFilterBitmap(true);
                // Opaque theme surface below; a uniform 65-85% theme scrim
                // preserves color while enforcing contrast against worst case.
                int alpha=166;
                while(alpha<230 && Math.min(contrast(ink,blend(Color.WHITE,surface,alpha/255f)),
                    contrast(ink,blend(Color.BLACK,surface,alpha/255f)))<4.5) alpha+=8;
                Drawable scrim=shape(getContext(),(surface&0xffffff)|(alpha<<24),0);
                setBackground(new LayerDrawable(new Drawable[]{shape(getContext(),surface,0),photo,scrim}));
                setPadding(dp(getContext(),12),dp(getContext(),6),dp(getContext(),12),dp(getContext(),6));
                artworkPriority=priority;
            } catch (RuntimeException ignored) { /* keep existing safe surface */ }
        }

        @Override protected void onSizeChanged(int w,int h,int oldw,int oldh) {
            super.onSizeChanged(w,h,oldw,oldh);
            if (w!=oldw || h!=oldh) { artworkPriority=0; artworkChecks=32; }
        }

        // One small center-cropped snapshot. Downsample and apply two box
        // passes to remove fine detail; no per-frame bitmap or shared recycle.
        private static Bitmap blurredCrop(Bitmap source,int width,int height) {
            int w=Math.max(1,Math.round(32f*width/Math.max(width,height)));
            int h=Math.max(1,Math.round(32f*height/Math.max(width,height)));
            Bitmap tiny=Bitmap.createBitmap(w,h,Bitmap.Config.ARGB_8888);
            float scale=Math.max((float)w/source.getWidth(),(float)h/source.getHeight());
            float sw=source.getWidth()*scale, sh=source.getHeight()*scale;
            Canvas canvas=new Canvas(tiny);
            canvas.drawBitmap(source,null,new RectF((w-sw)/2,(h-sh)/2,(w+sw)/2,(h+sh)/2),new Paint(Paint.FILTER_BITMAP_FLAG));
            int[] a=new int[w*h], b=new int[w*h];
            tiny.getPixels(a,0,w,0,0,w,h);
            for (int pass=0;pass<2;pass++) {
                boxBlur(a,b,w,h,true);
                boxBlur(b,a,w,h,false);
            }
            tiny.setPixels(a,0,w,0,0,w,h);
            return tiny;
        }

        private static void boxBlur(int[] in,int[] out,int w,int h,boolean horizontal) {
            int radius=4;
            for(int y=0;y<h;y++) for(int x=0;x<w;x++) {
                int a=0,r=0,g=0,b=0;
                for(int d=-radius;d<=radius;d++) {
                    int xx=horizontal?Math.max(0,Math.min(w-1,x+d)):x;
                    int yy=horizontal?y:Math.max(0,Math.min(h-1,y+d));
                    int c=in[yy*w+xx];
                    a+=Color.alpha(c);r+=Color.red(c);g+=Color.green(c);b+=Color.blue(c);
                }
                int n=radius*2+1;
                out[y*w+x]=Color.argb(a/n,r/n,g/n,b/n);
            }
        }

        private static int blend(int a,int b,float t) {
            return Color.rgb(Math.round(Color.red(a)*(1-t)+Color.red(b)*t),
                Math.round(Color.green(a)*(1-t)+Color.green(b)*t),
                Math.round(Color.blue(a)*(1-t)+Color.blue(b)*t));
        }

        private static double luminance(int c) {
            double result=0;
            int[] values={Color.red(c),Color.green(c),Color.blue(c)};
            double[] weights={.2126,.7152,.0722};
            for(int i=0;i<3;i++){
                double v=values[i]/255.0;
                result+=weights[i]*(v<=.04045?v/12.92:Math.pow((v+.055)/1.055,2.4));
            }
            return result;
        }

        private static double contrast(int a,int b) {
            double x=luminance(a), y=luminance(b);
            return (Math.max(x,y)+.05)/(Math.min(x,y)+.05);
        }

        private void renderMode(Service service) {
            int mode=service==null?4:DirectBackground235.owns(service)||VideoMiniPlayer.isAudioOnly(service)?2:
                DirectBackground235.background(service)?1:0;
            modeIcon.setImageDrawable(glyph(getContext(),mode,accent));
        }

        // Compact vector-like paths rendered once per mode, not per frame.
        private static Drawable glyph(Context c,int mode,int color) {
            Bitmap bitmap=Bitmap.createBitmap(72,72,Bitmap.Config.ARGB_8888);
            Canvas canvas=new Canvas(bitmap); canvas.scale(3,3);
            Paint p=new Paint(Paint.ANTI_ALIAS_FLAG);
            p.setColor(color);p.setStyle(Paint.Style.STROKE);p.setStrokeWidth(1.75f);
            p.setStrokeCap(Paint.Cap.ROUND);p.setStrokeJoin(Paint.Join.ROUND);
            Path path=new Path();
            if(mode==1) { // headphones
                canvas.drawArc(3.5f,3.5f,20.5f,20.5f,180,180,false,p);
                canvas.drawRoundRect(3.5f,11,7.5f,20,2,2,p);
                canvas.drawRoundRect(16.5f,11,20.5f,20,2,2,p);
            } else if(mode==2) { // in-app mini player
                canvas.drawRoundRect(2.5f,4,21.5f,20,2,2,p);
                p.setStyle(Paint.Style.FILL);
                canvas.drawRoundRect(11,11,19,17.5f,1.2f,1.2f,p);
                p.setStyle(Paint.Style.STROKE);canvas.drawLine(5.5f,8,9,8,p);
            } else if(mode==0) { // separate popup window
                path.moveTo(3,15);path.lineTo(3,5);path.lineTo(17,5);
                path.lineTo(17,8);canvas.drawPath(path,p);
                canvas.drawRoundRect(7,9,21,20,1.8f,1.8f,p);
                p.setStyle(Paint.Style.FILL);path.reset();path.moveTo(12,12);path.lineTo(12,17);path.lineTo(16.5f,14.5f);path.close();canvas.drawPath(path,p);
            } else if(mode==3) { // return to normal window
                canvas.drawRoundRect(2.5f,4.5f,21.5f,19.5f,2,2,p);
                path.moveTo(9,9);path.lineTo(6.5f,12);path.lineTo(9,15);
                path.moveTo(6.5f,12);path.lineTo(17,12);canvas.drawPath(path,p);
            } else { // ended
                canvas.drawRoundRect(5,5,19,19,2,2,p);
            }
            BitmapDrawable icon=new BitmapDrawable(c.getResources(),bitmap);
            icon.setFilterBitmap(true);
            return icon;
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
                if (!next.contentEquals(status.getText())) { status.setText(next); renderMode(service); }
                refreshArtwork(service);
                busy = false;
                back.setEnabled(true);
            } else if (PopupReturn244.pending == null) {
                String next = localized(getContext(),"再生終了", "Playback ended", "播放已结束");
                if (!next.contentEquals(status.getText())) { status.setText(next); renderMode(null); }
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
