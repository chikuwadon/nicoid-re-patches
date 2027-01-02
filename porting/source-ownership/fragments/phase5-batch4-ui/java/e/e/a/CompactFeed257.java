// Scope-limited current-source proof; unowned methods stay byte-retained.
package e.e.a;
import android.content.Context;
import android.graphics.*;
import android.graphics.drawable.*;
import android.os.Build;
import android.preference.PreferenceManager;
import android.view.View;
import android.widget.*;
import java.util.Locale;
public final class CompactFeed257 {
    private static final String KEY="nicoid_nicorepo_compact_v1";
    private CompactFeed257(){}
    private static int dp(Context c,int n){return Math.round(n*c.getResources().getDisplayMetrics().density);}
    private static boolean compact(Context c){return PreferenceManager.getDefaultSharedPreferences(c).getBoolean(KEY,false);}
    private static String label(Context c,String ja,String en,String zh){
        String lang=PreferenceManager.getDefaultSharedPreferences(c).getString("app_lang","0");
        if("-1".equals(lang))lang=Locale.getDefault().getLanguage();
        if("1".equals(lang)||"en".equals(lang))return en;
        if("2".equals(lang)||"zh".equals(lang))return zh;
        return ja;
    }
    private static void accessibility(View v,String text){v.setContentDescription(text);if(Build.VERSION.SDK_INT>=26)ControlChrome270.tooltip(v,text);}
    private static ImageButton iconButton(Context c){
        ImageButton b=new ImageButton(c);ExpressiveControl264.toolbarCommand265(b);
        ((View)b).setPadding(dp(c,12),dp(c,12),dp(c,12),dp(c,12));b.setScaleType(ImageView.ScaleType.FIT_CENTER);return b;
    }
    private static void optionalTooltip284(View v){
        if(Build.VERSION.SDK_INT>=26)try{Class.forName("e.e.a.NicoRepoTooltip284").getMethod("attach",View.class).invoke(null,v);}catch(Exception|LinkageError ignored){}
    }
    // ABI-only projection; this method is explicitly not source-owned here.
    // The original API30 guarded state-description body stays raw.
    private static void updateToggle(ImageButton b){throw new UnsupportedOperationException();}
    static void toolbar(LinearLayout parent,final Button originalFollow,final FollowFeed.State session){
        final Context c=((View)parent).getContext();
        int slot=parent.indexOfChild(originalFollow);if(slot<0)return;
        parent.removeViewAt(slot);
        ImageButton follow=iconButton(c);follow.setImageDrawable(new Glyph(0,ThemeChoice.textColor(follow)));
        ControlChrome270.bindImage(follow,IconMotion265.MYLIST);
        accessibility(follow,label(c,"フォロー一覧","Following","追蹤列表"));optionalTooltip284(follow);
        ((View)follow).setOnClickListener(new View.OnClickListener(){public void onClick(View v){originalFollow.performClick();}});
        parent.addView(follow,slot,new LinearLayout.LayoutParams(dp(c,48),dp(c,48)));
        final ImageButton toggle=iconButton(c);updateToggle(toggle);optionalTooltip284(toggle);
        ((View)toggle).setOnClickListener(new View.OnClickListener(){public void onClick(View v){
            FollowFeed.State state=session.current;
            if(state==null||state.list==null||state.rows==null)return;
            ListView list=state.list;View top=list.getChildAt(0);
            int position=list.getFirstVisiblePosition(),offset=top==null?0:top.getTop()-((View)list).getPaddingTop();
            boolean was=compact(c),now=!was;
            if(!was&&top instanceof LinearLayout&&offset<-dp(c,24))offset=0;
            PreferenceManager.getDefaultSharedPreferences(c).edit().putBoolean(KEY,now).apply();
            state.autoLoad=false;updateToggle(toggle);state.rows.notifyDataSetChanged();
            if(top!=null)list.setSelectionFromTop(position,offset);
        }});
        toggle.addOnAttachStateChangeListener(new View.OnAttachStateChangeListener(){
            public void onViewAttachedToWindow(View v){updateToggle((ImageButton)v);}
            public void onViewDetachedFromWindow(View v){}
        });
        parent.addView(toggle,slot+1,new LinearLayout.LayoutParams(dp(c,48),dp(c,48)));
    }
    private static class Glyph extends Drawable{
        private final Paint p=new Paint(1);private final int kind;
        Glyph(int kind,int color){this.kind=kind;p.setColor(color);p.setStrokeWidth(1.7f);p.setStrokeCap(Paint.Cap.ROUND);p.setStrokeJoin(Paint.Join.ROUND);}
        public void draw(Canvas c){
            Rect b=getBounds();float s=Math.min(b.width(),b.height())/24f;int save=c.save();
            c.translate(b.exactCenterX()-12f*s,b.exactCenterY()-12f*s);c.scale(s,s);p.setStyle(Paint.Style.STROKE);
            if(kind==0){c.drawCircle(8.7f,8,3,p);c.drawArc(2.3f,13,15.1f,22,180,180,false,p);c.drawArc(13,5.3f,18.4f,10.7f,-110,215,false,p);c.drawArc(12,13,21.7f,21,-82,86,false,p);}
            else if(kind==1){for(int i=0;i<3;i++){float y=i*6.5f+4.8f;c.drawRoundRect(3,y,7,y+2.6f,.6f,.6f,p);float mid=y+1.3f;c.drawLine(10,mid,21,mid,p);}}
            else{c.drawRoundRect(3,3,21,16,1.7f,1.7f,p);c.drawLine(3.8f,20,19,20,p);}
            c.restoreToCount(save);
        }
        public int getIntrinsicWidth(){return 24;}public int getIntrinsicHeight(){return 24;}public int getOpacity(){return PixelFormat.TRANSLUCENT;}
        public void setAlpha(int a){p.setAlpha(a);invalidateSelf();}public void setColorFilter(ColorFilter f){p.setColorFilter(f);invalidateSelf();}
    }
}
