// Scope-limited current-source proof; unowned methods stay byte-retained.
package e.e.a;
import android.content.Context;
import android.graphics.*;
import android.graphics.drawable.*;
import android.os.Build;
import android.preference.PreferenceManager;
import android.view.View;
import android.view.ViewGroup;
import android.view.ViewParent;
import android.text.TextUtils;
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
        if(Build.VERSION.SDK_INT>=26)try{Class<?> type=Class.forName("e.e.a.NicoRepoTooltip284");Class<?> parameter=View.class;type.getMethod("attach",parameter).invoke(null,v);}catch(Exception|LinkageError ignored){}
    }
    private static void updateToggle(ImageButton b){
        Context c=((View)b).getContext();boolean enabled=compact(c);
        b.setImageDrawable(new Glyph(enabled?2:1,ThemeChoice.textColor(b)));
        int motion=IconMotion265.SELECT;ControlChrome270.bindImage(b,motion);IconMotion265.state(b,motion,enabled?1:0);
        if(Build.VERSION.SDK_INT>=30)((View)b).setStateDescription(enabled?label(c,"コンパクト表示","Compact view","精簡檢視"):label(c,"標準表示","Standard view","標準檢視"));
        accessibility(b,enabled?label(c,"標準表示に切り替え","Switch to standard view","切換至標準檢視"):label(c,"コンパクト表示に切り替え","Switch to compact view","切換至精簡檢視"));
    }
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
    static int itemType(Context c){return compact(c)?3:1;}
    private static LinearLayout column(Context c){LinearLayout l=new LinearLayout(c);l.setOrientation(1);return l;}
    private static void detach(View v){if(v.getParent() instanceof ViewGroup)((ViewGroup)v.getParent()).removeView(v);}
    private static void ellipsize(TextView v,int lines){v.setMaxLines(lines);v.setEllipsize(TextUtils.TruncateAt.END);}
    static void metadata(FollowFeed.Holder h){
        if(!"nicoid_feed_badge269".equals(((View)h.date).getTag()))return;
        String badge=((Object)h.badge.getText()).toString().trim();h.date.setText(badge);((View)h.date).setVisibility(badge.isEmpty()?8:0);
    }
    static void rowDate269(TextView date,FollowFeedData.Item row){if(!"nicoid_feed_badge269".equals(((View)date).getTag()))date.setText(FollowFeedData.date(row));}
    static String eventTime269(Context c,FollowFeedData.Item row,long now){
        long time=row==null?0L:row.time;if(time<=0||time>now)return "";
        long minutes=(now-time)/60000L;
        if(minutes==0)return PanelUi.tr(c,"たった今","Just now","剛剛");
        if(minutes<60)return new StringBuilder(String.valueOf(minutes)).append(PanelUi.tr(c,"分前"," min ago","分鐘前")).toString();
        long hours=minutes/60;if(hours<24)return new StringBuilder(String.valueOf(hours)).append(PanelUi.tr(c,"時間前",hours==1?" hour ago":" hours ago","小時前")).toString();
        return FollowFeedData.date(row);
    }
    private static void shrinkAvatar259(FrameLayout outer){
        if(outer.getChildCount()!=2)return;
        View image=outer.getChildAt(0);if(!(image instanceof ImageView))return;
        View label=outer.getChildAt(1);if(!(label instanceof TextView))return;
        Context c=((View)outer).getContext();
        FrameLayout inner=new FrameLayout(c);Drawable bg=outer.getBackground();((View)outer).setBackground(null);((View)inner).setBackground(bg);
        outer.setClipToOutline(false);Following190.roundAvatar(inner);
        ViewGroup.LayoutParams imageParams=image.getLayoutParams(),labelParams=label.getLayoutParams();
        outer.removeView(image);outer.removeView(label);inner.addView(image,imageParams);inner.addView(label,labelParams);
        int side=dp(c,28);outer.addView(inner,new FrameLayout.LayoutParams(side,side,17));
    }
    static void bindEvent267(TextView event,String text,FollowFeedData.Item item,LinearLayout parent){
        ViewParent p=((View)event).getParent();
        if(p instanceof LinearLayout){LinearLayout row=(LinearLayout)p;
            if("nicoid_feed_event269".equals(((View)row).getTag())&&((View)row).getParent()==parent){
                TextView time=(TextView)row.getChildAt(1);boolean has=text!=null&&!text.trim().isEmpty();
                String relative=has?eventTime269(((View)parent).getContext(),item,System.currentTimeMillis()):"";
                event.setText(has?text:null);time.setText(relative);((View)time).setVisibility(relative.isEmpty()?8:0);((View)row).setVisibility(has?0:8);return;
            }
        }
        event.setText(text);
    }
    static void bindEvent270(FollowFeed.Holder h,String text,FollowFeedData.Item item,LinearLayout parent){
        ViewParent p=((View)h.event).getParent();
        if(p instanceof LinearLayout){LinearLayout row=(LinearLayout)p;
            if("nicoid_standard_feed_event270".equals(((View)row).getTag())&&row.getChildCount()==2&&row.getChildAt(0)==h.event&&row.getChildAt(1) instanceof TextView){
                String relative=text!=null&&!text.trim().isEmpty()?eventTime269(((View)parent).getContext(),item,System.currentTimeMillis()):"";
                TextView time=(TextView)row.getChildAt(1);h.event.setText(text);time.setText(relative);
                if(relative.isEmpty()){rowDate269(h.date,item);((View)h.date).setVisibility(0);((View)time).setVisibility(8);}
                else{((View)time).setVisibility(0);h.date.setText(null);((View)h.date).setVisibility(8);}return;
            }
        }
        rowDate269(h.date,item);bindEvent267(h.event,text,item,parent);
    }
    private static void attachEvent267(LinearLayout parent,Context c,FollowFeed.Holder h){
        TextView event=h.event;LinearLayout row=new LinearLayout(c);((View)row).setTag("nicoid_feed_event269");
        row.setOrientation(0);row.setGravity(48);int inset=dp(c,4);row.setPaddingRelative(inset,0,inset,dp(c,2));((View)row).setVisibility(8);
        event.setMaxLines(2);event.setEllipsize(TextUtils.TruncateAt.END);((View)event).setAlpha(.84f);row.addView(event,new LinearLayout.LayoutParams(0,-2,1));
        TextView time=new TextView(c);time.setTextColor(event.getCurrentTextColor());time.setTextSize(11);((View)time).setAlpha(.84f);time.setSingleLine(true);time.setEllipsize(TextUtils.TruncateAt.END);time.setPaddingRelative(dp(c,8),0,0,0);((View)time).setVisibility(8);
        row.addView(time,new LinearLayout.LayoutParams(-2,-2));parent.addView(row,new LinearLayout.LayoutParams(-1,-2));((View)h.date).setTag("nicoid_feed_badge269");
    }
    private static void attachNormal270(FollowFeed.Holder h){
        TextView event=h.event,date=h.date;if(event==null||date==null)return;
        ViewParent p=((View)event).getParent();if(!(p instanceof LinearLayout))return;
        LinearLayout parent=(LinearLayout)p;if("nicoid_standard_feed_event270".equals(((View)parent).getTag()))return;
        int index=parent.indexOfChild(event);if(index<0)return;
        Context c=((View)event).getContext();LinearLayout row=new LinearLayout(c);((View)row).setTag("nicoid_standard_feed_event270");row.setOrientation(0);row.setGravity(0x800033);
        TextView time=new TextView(c);time.setTextColor(date.getTextColors());time.setTextSize(0,date.getTextSize());((View)time).setAlpha(date.getAlpha());time.setSingleLine(true);time.setEllipsize(TextUtils.TruncateAt.END);
        time.setPaddingRelative(Math.round(c.getResources().getDisplayMetrics().density*8f),0,0,0);((View)time).setVisibility(8);
        parent.removeViewAt(index);row.addView(event,new LinearLayout.LayoutParams(0,-2,1));row.addView(time,new LinearLayout.LayoutParams(-2,-2));parent.addView(row,index,new LinearLayout.LayoutParams(-1,-2));
    }
    static void arrange(LinearLayout root,FollowFeed.Holder h){
        Context c=((View)root).getContext();if(!compact(c)){attachNormal270(h);return;}
        detach(h.title);detach(h.avatar);detach(h.name);detach(h.date);detach(h.menu);detach(h.thumbnail);detach(h.card);detach(h.badge);detach(h.event);
        root.removeAllViews();h.card.removeAllViews();
        ((View)root).setPadding(dp(c,12),dp(c,4),dp(c,12),dp(c,4));
        h.card.setOrientation(0);h.card.setGravity(16);h.card.setPaddingRelative(dp(c,4),dp(c,5),0,dp(c,5));
        LinearLayout card=h.card;LinearLayout.LayoutParams cardParams=new LinearLayout.LayoutParams(-1,-2);
        attachEvent267(root,c,h);root.addView(card,cardParams);
        int screen=c.getResources().getConfiguration().screenWidthDp;int side=screen>0&&screen<360?76:96;
        h.card.addView(h.thumbnail,new LinearLayout.LayoutParams(dp(c,side),dp(c,side*9/16)));
        LinearLayout title=column(c);title.setPaddingRelative(dp(c,8),0,0,0);h.card.addView(title,new LinearLayout.LayoutParams(0,-2,1));
        ellipsize(h.title,2);h.title.setTypeface(Typeface.create("sans-serif-medium",0));title.addView(h.title,new LinearLayout.LayoutParams(-1,-2));
        LinearLayout row=new LinearLayout(c);row.setGravity(16);title.addView(row,new LinearLayout.LayoutParams(-1,-2));
        FrameLayout avatar=h.avatar;shrinkAvatar259(avatar);row.addView(avatar,new LinearLayout.LayoutParams(dp(c,48),dp(c,48)));
        LinearLayout names=column(c);names.setPaddingRelative(dp(c,4),0,0,0);row.addView(names,new LinearLayout.LayoutParams(0,-2,1));
        h.name.setTextSize(13);ellipsize(h.name,1);names.addView(h.name,new LinearLayout.LayoutParams(-1,-2));
        h.date.setTextSize(11);((View)h.date).setAlpha(.84f);ellipsize(h.date,2);names.addView(h.date,new LinearLayout.LayoutParams(-1,-2));
        h.card.addView(h.menu,new LinearLayout.LayoutParams(dp(c,48),dp(c,48)));h.duration.setTextSize(10);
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
