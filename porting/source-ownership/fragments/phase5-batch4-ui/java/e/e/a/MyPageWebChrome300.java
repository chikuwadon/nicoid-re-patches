// Partial current-source proof for the WebView chrome. No networking/TLS changes.
package e.e.a;
import android.content.Context;
import android.graphics.*;
import android.graphics.drawable.*;
final class MyPageWebChrome300 extends Drawable {
    private final int kind,size;private final Paint paint;
    private MyPageWebChrome300(Context c,int color,int kind){paint=new Paint(1);paint.setColor(color);paint.setStrokeCap(Paint.Cap.ROUND);paint.setStyle(Paint.Style.STROKE);size=dp(c,20);this.kind=kind;}
    private static GradientDrawable circle(int color){GradientDrawable g=new GradientDrawable();g.setShape(1);g.setColor(color);return g;}
    private static int dp(Context c,int n){return Math.round(n*c.getResources().getDisplayMetrics().density);}
    private static int mix(int base,int accent,int ratio){
        int color=0;for(int shift=0;shift<24;shift+=8){
            int a=(base>>>shift)&255,b=(accent>>>shift)&255;
            color|=((a*(100-ratio)+b*ratio+50)/100)<<shift;
        }return color|0xff000000;
    }
    static int readable(int fore,int back,double minimum){
        fore|=0xff000000;if(CatalogSelectionStyle292.contrast(fore,back)>=minimum)return fore;
        return CatalogSelectionStyle292.contrast(-1,back)>=CatalogSelectionStyle292.contrast(0xff000000,back)?-1:0xff000000;
    }
    static int surface(Context c){
        int base=UiDialogs.surface(c)|0xff000000;
        if(!UiDialogs.glassPref27(c,"nicoid_glass_main_bars"))return base;
        return mix(base,ThemeChoice.accent(c)|0xff000000,8);
    }
    public void draw(Canvas canvas){
        Rect b=getBounds();float w=Math.min(size,Math.min(b.width(),b.height()));if(w<=0)return;
        float s=w/24f;int save=canvas.save();canvas.translate(b.exactCenterX()-w/2,b.exactCenterY()-w/2);canvas.scale(s,s);
        paint.setStrokeWidth(2);
        if(kind==0){
            if(android.os.Build.VERSION.SDK_INT>=23&&getLayoutDirection()==1){canvas.translate(24,0);canvas.scale(-1,1);}
            canvas.drawLine(4.5f,12,19.5f,12,paint);canvas.drawLine(4.5f,12,11.2f,5.3f,paint);canvas.drawLine(4.5f,12,11.2f,18.7f,paint);
        }else if(kind==2){
            if(android.os.Build.VERSION.SDK_INT>=21)canvas.drawArc(5,5,19,19,29,290,false,paint);
            canvas.drawLine(17.25f,7.4f,20,10.2f,paint);canvas.drawLine(20,10.2f,20,5.2f,paint);canvas.drawLine(20,10.2f,15,10.2f,paint);
        }else{
            canvas.drawLine(6.5f,6.5f,17.5f,17.5f,paint);canvas.drawLine(17.5f,6.5f,6.5f,17.5f,paint);
        }
        canvas.restoreToCount(save);
    }
    public int getOpacity(){return PixelFormat.TRANSLUCENT;}
    public void setAlpha(int alpha){paint.setAlpha(alpha);invalidateSelf();}
    public void setColorFilter(ColorFilter filter){paint.setColorFilter(filter);invalidateSelf();}
}
