package e.e.a;

import android.content.Context;
import android.widget.ImageButton;

/** Compile-only outer shell; only the existing anonymous Drawable is owned. */
final class ModernShorts {
    private static int dp(Context c, int value) { throw new AssertionError(); }
    private static int color(Context c, int attr, int fallback) { throw new AssertionError(); }
    private static ImageButton icon(Context c, String kind, String label) {
        ImageButton b = new ImageButton(c); b.setContentDescription(label); b.setPadding(dp(c, 12), dp(c, 12), dp(c, 12), dp(c, 12));
        final int ink = color(c, 0x7f03005e, 0xff52cca3);
        b.setImageDrawable(new android.graphics.drawable.Drawable() {
            // Cached path is lazy, exactly as in the current runtime glyph.
            private android.graphics.Path scratchPath;
            private android.graphics.Path scratch() {
                android.graphics.Path path = scratchPath;
                if (path == null) {
                    path = new android.graphics.Path();
                    scratchPath = path;
                } else {
                    path.rewind();
                }
                return path;
            }
            private final android.graphics.Paint paint = new android.graphics.Paint(android.graphics.Paint.ANTI_ALIAS_FLAG);
            public void draw(android.graphics.Canvas canvas) {
                android.graphics.Rect bounds = getBounds(); canvas.save(); canvas.translate(bounds.left, bounds.top);
                canvas.scale(bounds.width() / 24f, bounds.height() / 24f); paint.setColor(ink);
                paint.setStrokeWidth(2f); paint.setStyle(android.graphics.Paint.Style.STROKE); paint.setStrokeCap(android.graphics.Paint.Cap.ROUND);
                android.graphics.Path path = scratch();
                if ("prev".equals(kind)) { path.moveTo(15, 5); path.lineTo(8, 12); path.lineTo(15, 19); }
                else if ("next".equals(kind)) { path.moveTo(9, 5); path.lineTo(16, 12); path.lineTo(9, 19); }
                else if ("home".equals(kind)) { path.moveTo(3, 11); path.lineTo(12, 3); path.lineTo(21, 11); path.moveTo(6, 9); path.lineTo(6, 21); path.lineTo(10, 21); path.lineTo(10, 15); path.lineTo(14, 15); path.lineTo(14, 21); path.lineTo(18, 21); path.lineTo(18, 9); }
                else if ("niconico".equals(kind)) {
                    canvas.drawRoundRect(3, 7, 21, 20, 2, 2, paint);
                    path.moveTo(8, 3); path.lineTo(12, 7); path.lineTo(16, 3);
                    path.moveTo(7, 12); path.lineTo(7, 14); path.moveTo(17, 12); path.lineTo(17, 14);
                    path.moveTo(9, 16); path.lineTo(12, 18); path.lineTo(15, 16);
                    path.moveTo(6, 20); path.lineTo(6, 22); path.moveTo(18, 20); path.lineTo(18, 22);
                }
                else if ("info".equals(kind)) { canvas.drawCircle(12, 12, 9, paint); path.moveTo(12, 11); path.lineTo(12, 17); canvas.drawCircle(12, 7, .6f, paint); }
                else { canvas.drawArc(4, 4, 20, 20, 45, 290, false, paint); path.moveTo(20, 3); path.lineTo(20, 9); path.lineTo(14, 9); }
                canvas.drawPath(path, paint); canvas.restore();
            }
            public void setAlpha(int alpha) { paint.setAlpha(alpha); }
            public void setColorFilter(android.graphics.ColorFilter filter) { paint.setColorFilter(filter); }
            public int getOpacity() { return android.graphics.PixelFormat.TRANSLUCENT; }
            public int getIntrinsicWidth() { return dp(c, 24); }
            public int getIntrinsicHeight() { return dp(c, 24); }
        });
        b.setBackground(new android.graphics.drawable.RippleDrawable(android.content.res.ColorStateList.valueOf((ink & 0xffffff) | 0x33000000), null, null));
        return b;
    }
}
