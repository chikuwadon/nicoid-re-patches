package e.e.a;

import android.content.Context;
import android.graphics.Canvas;
import android.graphics.ColorFilter;
import android.graphics.Paint;
import android.graphics.Path;
import android.graphics.Rect;
import android.graphics.drawable.Drawable;

/** Compile-only enclosing shell. Only Mark is emitted. */
final class SelectionD4 {
    static final class Mark extends Drawable {
        final int bg, fg, kind, n;
        final Paint p = new Paint(1);
        final Path path = new Path();
        Mark(Context context, int kind) {
            this.kind = kind;
            n = PlaylistVisualD2.dp(context, kind == 2 ? 19 : 22);
            int panel = PlaylistVisualD2.panel(context);
            bg = kind == 0 ? PlaylistVisualD2.surface(context) : PlaylistVisualD2.accent(context, panel);
            fg = PlaylistVisualD2.ink(bg);
            setBounds(0, 0, n, n);
        }
        @Override public void draw(Canvas c) {
            Rect r = getBounds();
            int save = c.save();
            c.translate(r.left, r.top);
            c.scale(r.width() / 24f, r.height() / 24f);
            p.setStyle(Paint.Style.FILL);
            p.setColor(bg);
            if (kind == 2) {
                p.setStrokeWidth(2.3f);
                p.setStrokeCap(Paint.Cap.ROUND);
                c.drawLine(12f, 4f, 12f, 20f, p);
                c.drawLine(4f, 12f, 20f, 12f, p);
            } else {
                c.drawRoundRect(2f, 2f, 22f, 22f, 4f, 4f, p);
                p.setStyle(Paint.Style.STROKE);
                p.setStrokeWidth(2f);
                p.setColor(fg);
                c.drawRoundRect(3f, 3f, 21f, 21f, 3f, 3f, p);
                if (kind == 1) {
                    p.setStrokeWidth(2.4f);
                    p.setStrokeCap(Paint.Cap.ROUND);
                    p.setStrokeJoin(Paint.Join.ROUND);
                    path.reset();
                    path.moveTo(6.5f, 12f);
                    path.lineTo(10f, 15.5f);
                    path.lineTo(17.5f, 7.8f);
                    c.drawPath(path, p);
                }
            }
            c.restoreToCount(save);
        }
        @Override public int getIntrinsicHeight() { return n; }
        @Override public int getIntrinsicWidth() { return n; }
        @Override public int getOpacity() { return -3; }
        @Override public void setAlpha(int alpha) {}
        @Override public void setColorFilter(ColorFilter filter) {}
    }

    // Compiler-only exact enclosing call boundary.
    static void a11y(android.view.View view, boolean selected) { throw new AssertionError(); }
    static final class State30 {
        static java.lang.reflect.Method get, set;
        static {
            try {
                get = android.view.View.class.getMethod("getStateDescription", new Class<?>[0]);
                set = android.view.View.class.getMethod("setStateDescription", new Class<?>[]{CharSequence.class});
            } catch (ReflectiveOperationException ignored) {}
        }
        State30() {}
        static CharSequence get(android.view.View v) {
            CharSequence result = null;
            try { if (get != null) result = (CharSequence)get.invoke(v, new Object[0]); }
            catch (ReflectiveOperationException ignored) {}
            return result;
        }
        static void set(android.view.View v, CharSequence state) {
            try { if (set != null) set.invoke(v, new Object[]{state}); }
            catch (ReflectiveOperationException ignored) {}
        }
    }
    static final class Anchor implements android.view.View.OnLayoutChangeListener {
        final int[] a = new int[2], b = new int[2];
        final Mark img;
        final CharSequence oldState;
        final android.view.View row, target;
        final boolean wasSelected;
        Anchor(android.view.View row, boolean selected) {
            this.row=row;
            oldState=android.os.Build.VERSION.SDK_INT>=30 ? State30.get(row):null;
            wasSelected=row.isSelected();
            a11y(row,selected);
            android.view.View found=row.findViewById(0x7f0800cd);
            target=found==null?row:found;
            img=new Mark(row.getContext(),selected?1:0);
            this.row.getOverlay().add(img);
            this.row.addOnLayoutChangeListener(this);
            if(target!=this.row) target.addOnLayoutChangeListener(this);
            position();
        }
        void clear() {
            row.removeOnLayoutChangeListener(this);
            if(target!=row)target.removeOnLayoutChangeListener(this);
            row.getOverlay().remove(img);
            row.setSelected(wasSelected);
            if(android.os.Build.VERSION.SDK_INT>=30) State30.set(row,oldState);
        }
        @Override public void onLayoutChange(android.view.View v,int l,int t,int r,int b,int ol,int ot,int or,int ob) {position();}
        void position() {
            int x=0,y=0;
            if(row!=target) {
                row.getLocationInWindow(a);
                target.getLocationInWindow(b);
                x=b[0]-a[0]; y=b[1]-a[1];
            }
            int size=Math.min(img.n,Math.min(target.getWidth(),target.getHeight()));
            if(size<=0) { img.setBounds(0,0,0,0); return; }
            int offset=target.getLayoutDirection()==1 ? target.getWidth()-size:0;
            x+=offset;
            img.setBounds(x,y,x+size,y+size);
        }
    }
}
