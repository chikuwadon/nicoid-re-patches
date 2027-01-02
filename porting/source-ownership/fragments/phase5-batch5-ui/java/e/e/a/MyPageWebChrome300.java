// Partial current-source proof for the WebView chrome. No networking/TLS changes.
package e.e.a;
import android.content.Context;
import android.content.res.ColorStateList;
import android.os.Build;
import android.widget.*;
import android.view.*;
import android.text.TextUtils;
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

    private static final int BACK=0,CLOSE=1,MATCH=-1,REFRESH=2,WRAP=-2;
    private static final String OFFICIAL="com.google.android.material.button.MaterialButton";
    private static void flatten(Button b){b.setStateListAnimator(null);b.setElevation(0);b.setTranslationZ(0);}
    private static GradientDrawable quietShape(Context c,int color){GradientDrawable g=new GradientDrawable();g.setColor(color);g.setCornerRadius(dp(c,16));return g;}
    private static Button size(Context c,Button b){int px=dp(c,48);b.setMinWidth(px);b.setMinimumWidth(px);b.setMinHeight(px);b.setMinimumHeight(px);return b;}
    private static Button stock(Context c,String label,int color){Button b=new Button(c);b.setText(label);b.setAllCaps(false);b.setTextColor(color);return size(c,b);}
    private static Button actionFace(Context c,Button b,int color){flatten(b);b.setAllCaps(false);b.setTextColor(color);int px=dp(c,12);b.setPaddingRelative(px,0,px,0);return size(c,b);}
    private static Button ownedMaterial(Context c,String label){
        Button b=FeedMaterialButtons276.create(c,label);
        return b!=null&&OFFICIAL.equals(b.getClass().getName())&&b.getParent()==null&&b.getBackground()!=null?b:null;
    }
    private static Button material(Context c,String label){
        if(Build.VERSION.SDK_INT<24)return null;
        try{Button b=ownedMaterial(UiTheme191.context(c),label);if(b!=null)return b;}catch(RuntimeException|LinkageError ignored){}
        try{return ownedMaterial(c,label);}catch(RuntimeException|LinkageError ignored){return null;}
    }
    static LinearLayout header(Context c,int route,Button back,TextView sub,Button close,int color){return header(c,route,back,sub,null,close,color);}
    static LinearLayout header(Context c,int route,Button back,TextView sub,Button refresh,Button close,int color){return headerNamed(c,title(c,route),back,sub,refresh,close,color);}
    static LinearLayout headerNamed(Context c,String title,Button back,TextView sub,Button refresh,Button close,int color){
        LinearLayout header=new LinearLayout(c);header.setOrientation(0);header.setGravity(16);header.setBaselineAligned(false);header.setMinimumHeight(dp(c,48));
        int bg=surface(c);header.setBackgroundColor(bg);int fg=readable(color,bg,4.5);
        LinearLayout names=new LinearLayout(c);names.setOrientation(1);names.setGravity(0x800013);
        int pad=dp(c,4);if(Build.VERSION.SDK_INT>=17)names.setPaddingRelative(pad,0,pad,0);else names.setPadding(pad,0,pad,0);
        TextView name=new TextView(c);name.setText(title);name.setTextSize(18);name.setTextColor(fg);name.setSingleLine(true);name.setEllipsize(TextUtils.TruncateAt.END);
        if(Build.VERSION.SDK_INT>=28)name.setAccessibilityHeading(true);names.addView(name,new LinearLayout.LayoutParams(-1,-2));
        sub.setTextSize(11);sub.setSingleLine(true);sub.setEllipsize(TextUtils.TruncateAt.END);sub.setTextColor(readable(mix(fg,bg,16),bg,4.5));names.addView(sub,new LinearLayout.LayoutParams(-1,-2));
        header.addView(back,new LinearLayout.LayoutParams(-2,-2));header.addView(names,new LinearLayout.LayoutParams(0,-2,1));
        if(refresh!=null)header.addView(refresh,new LinearLayout.LayoutParams(-2,-2));header.addView(close,new LinearLayout.LayoutParams(-2,-2));return header;
    }
    private static String title(Context c,int route){
        switch(route){
            case 100:return PanelUi.tr(c,"あなたへのお知らせ","Your notifications","給你的通知");
            case 101:return PanelUi.tr(c,"ニコニコインフォ","Niconico Info","Niconico 資訊");
            case 102:return PanelUi.tr(c,"福引・ガチャ","Lottery & gacha","抽獎・轉蛋");
            case 110:return PanelUi.tr(c,"チケットセンター","Ticket center","票券中心");
            case 111:return PanelUi.tr(c,"ニコニ貢献","Niconico contributions","Niconico 貢獻");
            case 120:return PanelUi.tr(c,"購入したチャンネル","Purchased channels","已購買的頻道");
            case 121:return PanelUi.tr(c,"フォロー中の生放送","Followed live streams","追蹤中的直播");
            case 122:return PanelUi.tr(c,"クリエイターサポート","Creator Support","創作者支援");
            case 123:return PanelUi.tr(c,"ニコニコ広場","Niconico Hiroba","Niconico 廣場");
            case 124:return PanelUi.tr(c,"プロフィール編集","Edit profile","編輯個人資料");
            default:return PanelUi.tr(c,"ニコニコサービス","Niconico services","Niconico 服務");
        }
    }
    static Button icon(Context c,String label,int color,boolean back){return icon(c,label,color,back?0:1);}
    static Button refresh(Context c,String label,int color){return icon(c,label,color,2);}
    private static Button iconFace(Context c,Button b,String label,int color,int kind){
        flatten(b);b.setPadding(0,0,0,0);b.setText("");b.setContentDescription(label);b.setGravity(17);
        Drawable glyph=new MyPageWebChrome300(c,color,kind);
        if(color==0||color==1)glyph=IconMotion265.wrap(b,glyph,color==0?IconMotion265.PREVIOUS:IconMotion265.CLOSE_ICON);
        b.setForeground(glyph);return size(c,b);
    }
    private static Button icon(Context c,String label,int color,int kind){
        int bg=surface(c);color=readable(color,bg,4.5);
        int focus=readable(ThemeChoice.accent(c)|0xff000000,bg,3),ripple=(focus&0xffffff)|0x24000000;
        Button b=material(c,label);
        if(b!=null)try{
            if(b.getBackground() instanceof RippleDrawable){
                RippleDrawable r=(RippleDrawable)b.getBackground();b.setBackgroundTintList(ColorStateList.valueOf(0));r.setColor(ColorStateList.valueOf(ripple));
                return iconFace(c,b,label,color,kind);
            }
        }catch(RuntimeException|LinkageError ignored){}
        b=stock(c,label,color);
        if(Build.VERSION.SDK_INT>=23){
            b.setBackgroundTintList(null);
            GradientDrawable mask=circle(-1),edge=circle(0);edge.setStroke(Math.max(1,dp(c,1)),focus);
            StateListDrawable state=new StateListDrawable();state.addState(new int[]{0x101009c},edge);state.addState(new int[0],new ColorDrawable(0));
            RippleDrawable r=new RippleDrawable(ColorStateList.valueOf(ripple),state,mask);
            b.setBackgroundDrawable(new InsetDrawable(r,dp(c,4)));return iconFace(c,b,label,color,kind);
        }
        return b;
    }
    static Button action(Context c,String label,int color){
        int bg=UiDialogs.surface(c)|0xff000000,accent=ThemeChoice.accent(c)|0xff000000;
        color=CatalogSelectionStyle292.contrast(accent,bg)>=4.5?accent:readable(color,bg,4.5);
        int focus=readable(accent,bg,3),ripple=(focus&0xffffff)|0x24000000;
        Button b=material(c,label);
        if(Build.VERSION.SDK_INT<23)return stock(c,label,color);
        if(b!=null)try{
            if(b.getBackground() instanceof RippleDrawable){
                RippleDrawable r=(RippleDrawable)b.getBackground();b.setBackgroundTintList(ColorStateList.valueOf(0));r.setColor(ColorStateList.valueOf(ripple));
                return actionFace(c,b,color);
            }
        }catch(RuntimeException|LinkageError ignored){}
        b=stock(c,label,color);b.setBackgroundTintList(null);
        GradientDrawable mask=quietShape(c,-1),edge=quietShape(c,0);edge.setStroke(Math.max(1,dp(c,1)),focus);
        StateListDrawable state=new StateListDrawable();state.addState(new int[]{0x101009c},edge);state.addState(new int[0],new ColorDrawable(0));
        b.setBackgroundDrawable(new RippleDrawable(ColorStateList.valueOf(ripple),state,mask));return actionFace(c,b,color);
    }
}
