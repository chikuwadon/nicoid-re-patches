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
}
