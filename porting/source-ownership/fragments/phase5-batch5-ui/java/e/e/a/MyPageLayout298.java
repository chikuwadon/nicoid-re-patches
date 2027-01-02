// Current-source proof projection. Only selected methods and complete nested
// listeners are owned; the other complex profile/measurement paths stay raw.
package e.e.a;
import android.app.Activity;
import android.content.Context;
import android.os.Build;
import android.net.Uri;
import android.util.TypedValue;
import android.view.View;
import android.widget.*;
import android.graphics.*;
import android.graphics.drawable.Drawable;
import android.view.ViewGroup;
import android.text.*;
import java.util.regex.Pattern;
import java.util.regex.Matcher;
import java.text.NumberFormat;
final class MyPageLayout298 {
    private MyPageLayout298(){}
    private static void decorative(View v){if(Build.VERSION.SDK_INT>=16)v.setImportantForAccessibility(2);v.setFocusable(false);v.setClickable(false);}
    private static int dp(Context c,int n){return PanelUi.dp(c,n);}
    private static float sp(Context c,float n){return TypedValue.applyDimension(2,n,c.getResources().getDisplayMetrics());}
    private static String tr(Context c,String ja,String en,String zh){return PanelUi.tr(c,ja,en,zh);}
    private static boolean avatarUrl(String url){
        if(url==null||!url.startsWith("https://")||url.length()>2048)return false;
        Uri u=Uri.parse(url);String host=u.getHost();
        if(u.getUserInfo()!=null||(u.getPort()!=-1&&u.getPort()!=443))return false;
        return "img.nicoprofile.nimg.jp".equals(host)||"secure-dcdn.cdn.nimg.jp".equals(host)||"img.cdn.nimg.jp".equals(host);
    }
    private static boolean validId(String id){
        if(id==null||id.isEmpty()||id.length()>20||id.charAt(0)=='0')return false;
        for(int i=0;i<id.length();i++)if(id.charAt(i)<'0'||id.charAt(i)>'9')return false;
        return true;
    }
    static String number(Object value){
        if(value==null)return "—";String s=value.toString();
        if(s.isEmpty()||s.length()>18)return "—";
        for(int i=0;i<s.length();i++)if(s.charAt(i)<'0'||s.charAt(i)>'9')return "—";
        try{return NumberFormat.getIntegerInstance().format(Long.parseLong(s));}catch(NumberFormatException e){return "—";}
    }
    static final class Bio implements View.OnClickListener {
        private boolean expanded;private final TextView view;
        Bio(TextView view){this.view=view;}
        public void onClick(View v){boolean was=expanded;expanded=!was;view.setMaxLines(!was?Integer.MAX_VALUE:2);}
    }
    static final class Service implements View.OnClickListener {
        private final Activity a;private final int route;
        Service(Activity a,int route){this.a=a;this.route=route;}
        public void onClick(View v){if(!a.isFinishing()&&MyPageRoutes298.available(route,null))MyPageRoutes298.open(a,route,null);}
    }

    private static final Pattern ACCOUNT_COOKIE=Pattern.compile("(?:^|;\\s*)user_session=user_session_(\\d+)_");
    static void mount(ScrollView scroll,LinearLayout child){scroll.setLayoutParams(new LinearLayout.LayoutParams(-1,-1));scroll.addView(child,new FrameLayout.LayoutParams(-1,-2));}
    private static LinearLayout column(Context c){LinearLayout l=new LinearLayout(c);l.setOrientation(1);return l;}
    private static TextView text(Context c,String value,float size,int color){TextView v=new TextView(c);v.setText(value);v.setTextSize(size);v.setTextColor(color);return v;}
    private static void relative(View v,int start,int top,int end,int bottom){if(Build.VERSION.SDK_INT>=17){v.setPaddingRelative(start,top,end,bottom);return;}v.setPadding(start,top,end,bottom);}
    private static boolean sameAccount(String id){
        if(!validId(id))return false;String cookie=VideoDetails.cookie();if(cookie==null)return false;
        Matcher m=ACCOUNT_COOKIE.matcher(cookie);return m.find()&&id.equals(m.group(1));
    }
    private static void watchFit(TextView label,String compact){CharSequence value=label.getText();Integer width=Integer.valueOf(-1);Float size=Float.valueOf(0f);Integer lines=Integer.valueOf(Integer.MAX_VALUE);label.setTag(0x7e029812,new Object[]{value,compact,width,size,size,lines});}
    static boolean fitLabel(View view){
        TextView label;
        if(view instanceof TextView)label=(TextView)view;
        else if(view instanceof LinearLayout&&((LinearLayout)view).getChildCount()==2&&((LinearLayout)view).getChildAt(1) instanceof TextView)label=(TextView)((LinearLayout)view).getChildAt(1);
        else return false;
        Object tag=label.getTag(0x7e029812);if(!(tag instanceof Object[]))return false;
        Object[] cache=(Object[])tag;
        int width=label.getMeasuredWidth()-label.getCompoundPaddingLeft()-label.getCompoundPaddingRight();
        if(width<=1||cache.length!=6||!(cache[0] instanceof CharSequence)||!(cache[1] instanceof String))return false;
        Context c=label.getContext();float max=sp(c,14);
        float min=c.getResources().getConfiguration().fontScale>=1.45f?max:sp(c,12);
        if(width==(Integer)cache[2]&&max==(Float)cache[3]&&min==(Float)cache[4])return false;
        CharSequence text=(CharSequence)cache[0];String alternate=(String)cache[1];TextPaint paint=new TextPaint(label.getPaint());
        float limit=width-1f,chosen=max;int lines=Integer.MAX_VALUE;
        for(int i=0;i<=4;i++){
            chosen=Math.max(min,sp(c,14-i*.5f));paint.setTextSize(chosen);
            if(Layout.getDesiredWidth(text,paint)<=limit){lines=1;break;}
            if(chosen<=min)break;
        }
        if(lines!=1){paint.setTextSize(max);chosen=max;if(!alternate.isEmpty()&&Layout.getDesiredWidth(alternate,paint)<=limit){text=alternate;lines=1;}}
        boolean same=TextUtils.equals(label.getText(),text),resize=Math.abs(label.getTextSize()-chosen)>.1f,lineChange=lines!=(Integer)cache[5];
        cache[2]=width;cache[3]=max;cache[4]=min;cache[5]=lines;
        if(!same)label.setText(text);if(resize)label.setTextSize(0,chosen);if(lineChange)label.setMaxLines(lines);
        return !same||resize||lineChange;
    }
    static final class Row extends LinearLayout {
        private int axis=-1,lastCount=-1;private final int slots;
        Row(Context c,int slots){super(c);this.slots=slots;setBaselineAligned(false);}
        @Override protected void onMeasure(int w,int h){
            int width=MeasureSpec.getSize(w);Context c=getContext();float font=c.getResources().getConfiguration().fontScale;
            int min=dp(c,slots==3?79:118);
            int next=slots==1||(width>0&&width<Math.max(1f,font)*min*slots)?1:0;
            int count=getChildCount();
            if(axis!=next||count!=lastCount){
                axis=next;lastCount=count;setOrientation(next);setWeightSum(next==0?(float)slots:0);
                int gap=dp(c,6);
                for(int i=0;i<count;i++){
                    LinearLayout.LayoutParams lp=new LinearLayout.LayoutParams(next==0?0:-1,next==0?-1:-2,(float)(next^1));
                    if(i>0){if(next!=0)lp.topMargin=gap;else if(Build.VERSION.SDK_INT>=17)lp.setMarginStart(gap);else lp.leftMargin=gap;}
                    getChildAt(i).setLayoutParams(lp);
                }
            }
            super.onMeasure(w,h);boolean changed=false;
            for(int i=0;i<count;i++)changed|=fitLabel(getChildAt(i));
            if(changed)super.onMeasure(w,h);
        }
    }
    static final class Glyph extends Drawable {
        private final Paint p=new Paint(1);
        private final Path path=new Path();
        private final RectF rect=new RectF();
        private final int kind;
        Glyph(Context c,int kind){this.kind=kind;p.setColor(MyPagePalette298.accent(c));p.setStrokeWidth(1.65f);p.setStyle(Paint.Style.STROKE);p.setStrokeCap(Paint.Cap.ROUND);p.setStrokeJoin(Paint.Join.ROUND);build();}
        private void circle(float x,float y,float r){path.addCircle(x,y,r,Path.Direction.CW);}
        private void line(float x,float y,float a,float b){path.moveTo(x,y);path.lineTo(a,b);}
        private void rounded(float l,float t,float r,float b,float radius){rect.set(l,t,r,b);path.addRoundRect(rect,radius,radius,Path.Direction.CW);}
        private void poly(float... points){path.moveTo(points[0],points[1]);for(int i=2;i<points.length;i+=2)path.lineTo(points[i],points[i+1]);}
        private void build(){
            switch(kind){
                case 0: circle(12,12,8.5f);line(12,7,12,12);line(12,12,16,14);poly(3,5,3,10,8,10);return;
                case 1: circle(12,12,8.5f);line(12,7,12,12);line(12,12,9,15);return;
                case 2: case 7: poly(3,7,9,7,11,9,21,9,21,20,3,20,3,7);line(3,12,21,12);if(kind==7)poly(14,15,16,17,19,14);return;
                case 3: poly(4,15,4,20,20,20,20,15);line(12,4,12,15);poly(8,11,12,15,16,11);return;
                case 4: rounded(3,6,15,18,2);poly(15,10,21,7,21,17,15,14);return;
                case 5: rounded(5,4,19,8,1);line(4,12,20,12);line(5,16,19,16);line(7,20,17,20);return;
                case 6: case 9: circle(11,8,3);poly(5,19,6,15,9,13,13,13,16,15,17,19);if(kind==6){circle(18,8,2);poly(18,13,20,15,21,18);}return;
                case 8: rounded(3,4,21,20,2);poly(5,13,8,15,11,10,14,13,18,8);return;
                case 10: poly(6,15,7,13,7,9,9,6,12,5,15,6,17,9,17,13,19,15,19,17,5,17,5,15,6,15);line(10,20,14,20);return;
                case 11: rounded(3,5,21,20,2);line(6,9,18,9);rounded(6,12,10,17,.5f);line(13,12,18,12);line(13,16,18,16);return;
                case 12: rounded(3,9,21,13,1);poly(5,13,5,21,19,21,19,13);line(12,9,12,21);poly(12,9,7,8,6,5,9,4,12,9,15,4,18,5,17,8,12,9);return;
                case 13: poly(3,7,21,7,21,10,18,12,21,14,21,17,3,17,3,14,6,12,3,10,3,7);line(13,8,13,10);line(13,14,13,16);return;
                case 14: circle(12,9,5);poly(9,13,7,21,12,18,17,21,15,13);return;
                case 15: poly(7,5,17,5,17,11,15,15,9,15,7,11,7,5);poly(7,7,3,7,4,11,8,13);poly(17,7,21,7,20,11,16,13);line(12,15,12,19);line(8,20,16,20);return;
                case 17: poly(4,8,20,8,19,21,5,21,4,8);poly(8,8,8,6,9,4,11,3,13,3,15,4,16,6,16,8);return;
                case 18: poly(3,6,21,6,21,18,3,18,3,6);poly(10,9,15,12,10,15,10,9);poly(8,21,16,21);return;
                case 19: poly(4,20,8,19,20,7,17,4,5,16,4,20);poly(14,7,17,10);poly(11,21,21,21);return;
                case 20: poly(3,10,3,4,16,4,16,13,9,13,5,16,5,13,3,13,3,10);poly(19,8,21,8,21,18,19,18,19,21,15,18,10,18);return;
                default: circle(6,12,1);circle(12,12,1);circle(18,12,1);
            }
        }
        public void draw(Canvas c){Rect b=getBounds();int save=c.save();c.translate(b.left,b.top);c.scale(b.width()/24f,b.height()/24f);c.drawPath(path,p);c.restoreToCount(save);}
        public int getIntrinsicWidth(){return Math.max(1,getBounds().width());}
        public int getIntrinsicHeight(){return Math.max(1,getBounds().height());}
        public int getOpacity(){return PixelFormat.TRANSLUCENT;}
        public void setAlpha(int a){p.setAlpha(a);}
        public void setColorFilter(ColorFilter f){p.setColorFilter(f);}
    }
}
