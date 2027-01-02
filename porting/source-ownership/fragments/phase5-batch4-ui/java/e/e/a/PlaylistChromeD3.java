// Current-source proof projection. Only listed methods/nested types are owned;
// no omitted outer layout methods are implied or shipped.
package e.e.a;
import android.content.Context;
import android.content.res.ColorStateList;
import android.graphics.*;
import android.graphics.drawable.*;
import android.view.*;
import android.widget.*;
final class PlaylistChromeD3 {
    static final int F=-1, MIN=48, REPEAT=0, SHUFFLE=1, W=-2;
    static int d(Context c,int n){return PanelUi.dp(c,n);}
    static String tr(Context c,String ja,String en,String zh){return LocalPlaylists.tr(c,ja,en,zh);}
    static Drawable basic(Context c,int kind,int color,int size){return new PlaylistVisualD2.Glyph(c,kind,color,size);}
    static Drawable fill(Context c,int color,int radius,int pad){
        GradientDrawable shape=PlaylistVisualD2.shape(c,color,radius);
        Drawable inset=new InsetDrawable(shape,0,d(c,pad),0,d(c,pad));
        return new RippleDrawable(ColorStateList.valueOf(ThemeChoice.isNight(c)?0x0effffff:0x0e000000),inset,null);
    }
    static void common(Button b,int size){
        Context c=b.getContext(); b.setAllCaps(false);b.setStateListAnimator(null);
        b.setBackgroundTintList(null);b.setElevation(0);b.setTypeface(Typeface.create("sans-serif-medium",0));b.setTextSize(size);
        b.setMinimumWidth(d(c,48));b.setMinWidth(d(c,48));b.setMinHeight(d(c,48));b.setMinimumHeight(d(c,48));
        b.setIncludeFontPadding(false);b.setSingleLine(false);b.setMaxLines(Integer.MAX_VALUE);b.setGravity(17);b.setCompoundDrawablePadding(d(c,3));
    }
    static View.OnClickListener proofPlay(LocalPlaylists.Page p){return v->PlaylistDetailD2.play(p);}
    static View.OnClickListener proofSearch(LocalPlaylists.Page p){return v->PlaylistDetailD2.search(p);}
    static View.OnClickListener proofSelect(LocalPlaylists.Page p){return v->PlaylistDetailD2.select(p);}
    static final class Center extends Drawable {
        final Drawable g;final int s;
        Center(Drawable g,int s){this.g=g;this.s=s;}
        public void draw(Canvas c){g.draw(c);}
        protected void onBoundsChange(Rect b){int x=b.centerX()-s/2,y=b.centerY()-s/2;g.setBounds(x,y,x+s,y+s);}
        public int getOpacity(){return PixelFormat.TRANSLUCENT;}
        public void setAlpha(int a){g.setAlpha(a);}
        public void setColorFilter(ColorFilter f){g.setColorFilter(f);}
    }
    static final class Shelf extends ScrollView {
        Shelf(Context c){super(c);setFillViewport(false);setOverScrollMode(1);}
        static int budget(int h){return (int)((long)Math.max(0,h)*3/5);}
        public boolean onInterceptTouchEvent(MotionEvent e){return (canScrollVertically(1)||canScrollVertically(-1))&&super.onInterceptTouchEvent(e);}
        protected void onMeasure(int w,int h){if(MeasureSpec.getMode(h)!=0)h=MeasureSpec.makeMeasureSpec(budget(MeasureSpec.getSize(h)),MeasureSpec.AT_MOST);super.onMeasure(w,h);}
    }
    static final class ModeGlyph extends Drawable {
        final Paint p=new Paint(1);final Path path=new Path();final int side;
        ModeGlyph(Context c,int mode,int color,int size){
            side=d(c,size);setBounds(0,0,side,side);p.setColor(color);p.setStyle(Paint.Style.STROKE);
            p.setStrokeCap(Paint.Cap.ROUND);p.setStrokeJoin(Paint.Join.ROUND);p.setStrokeWidth(1.9f);
            if(mode==0){
                path.moveTo(3,5);path.lineTo(20,5);path.moveTo(3,10);path.lineTo(14,10);path.moveTo(3,15);path.lineTo(10,15);
                path.moveTo(14,13);path.lineTo(21,17);path.lineTo(14,21);path.close();
            }else{
                path.moveTo(3,6);path.lineTo(6,6);path.cubicTo(10,6,13,18,17,18);path.lineTo(21,18);
                path.moveTo(18,15);path.lineTo(21,18);path.lineTo(18,21);path.moveTo(3,18);path.lineTo(6,18);path.quadTo(8,18,10.2f,14.5f);
                path.moveTo(13.8f,9.5f);path.quadTo(16,6,17,6);path.lineTo(21,6);path.moveTo(18,3);path.lineTo(21,6);path.lineTo(18,9);
            }
        }
        public void draw(Canvas c){int save=c.save();Rect b=getBounds();c.translate(b.left,b.top);c.scale(b.width()/24f,b.height()/24f);c.drawPath(path,p);c.restoreToCount(save);}
        public int getIntrinsicHeight(){return side;}
        public int getIntrinsicWidth(){return side;}
        public int getOpacity(){return PixelFormat.TRANSLUCENT;}
        public void setAlpha(int a){p.setAlpha(a);invalidateSelf();}
        public void setColorFilter(ColorFilter f){p.setColorFilter(f);invalidateSelf();}
    }
    static final class Bar extends ViewGroup {
        final int[] x=new int[4],y=new int[4],widths=new int[4],heights=new int[4];
        final boolean tools;final int gap;int sortWidth;
        Bar(Context c,boolean tools){super(c);this.tools=tools;gap=d(c,4);setPaddingRelative(d(c,10),d(c,2),d(c,10),d(c,tools?2:0));}
        static int cap(int width,int limit){return Math.max(0,Math.min(width,limit));}
        void put(View v){addView(v,new ViewGroup.LayoutParams(-2,-2));}
        protected void onLayout(boolean changed,int l,int t,int r,int b){
            boolean rtl=getLayoutDirection()==1;
            for(int i=0;i<getChildCount();i++){
                int left=rtl?getWidth()-getPaddingRight()-x[i]-widths[i]:getPaddingLeft()+x[i];
                int top=getPaddingTop()+y[i];
                getChildAt(i).layout(left,top,left+widths[i],top+heights[i]);
            }
        }
    }
}
