// Current-source proof projection. Only selected methods and complete nested
// listeners are owned; the other complex profile/measurement paths stay raw.
package e.e.a;
import android.app.Activity;
import android.content.Context;
import android.content.Intent;
import android.content.ComponentName;
import java.util.ArrayList;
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
    private static final int CACHE=3,FIT=0x7e029812,FOLLOWED_LIST=7,FOLLOWER=9,FOLLOWING=6,HISTORY=0,LATER=1,LIST=2,MATCH=-1,REPO=8,ROLE=0x7e029810,SERIES=5,UPLOAD=4,WRAP=-2;
    static void mark(LinearLayout row,Intent intent){int kind=role(intent);if(kind>=0)row.setTag(ROLE,kind);}
    private static void metric(Activity a,LinearLayout parent,Object value,String label){
        LinearLayout tile=column(a);relative(tile,dp(a,2),dp(a,1),dp(a,2),dp(a,1));
        TextView number=text(a,number(value),19,MyPagePalette298.title(a));number.setGravity(17);number.setTypeface(Typeface.DEFAULT,1);tile.addView(number,new LinearLayout.LayoutParams(-1,-2));
        TextView title=text(a,label,12,MyPagePalette298.secondary(a));title.setGravity(17);tile.addView(title,new LinearLayout.LayoutParams(-1,-2));parent.addView(tile,new LinearLayout.LayoutParams(0,-2,1));
    }
    private static void profileStatus(Activity a,LinearLayout parent,String status){
        View old=parent.getChildCount()==1?parent.getChildAt(0):null;
        if(old instanceof TextView){((TextView)old).setText(status);return;}
        parent.removeAllViews();parent.addView(text(a,status,14,MyPagePalette298.secondary(a)),new LinearLayout.LayoutParams(-1,-2));
    }
    private static void rows(Activity a,LinearLayout parent,ArrayList<View> views,int columns){
        for(int i=0;i<views.size();i+=columns){
            int end=Math.min(i+columns,views.size());Row row=new Row(a,end-i);
            for(int j=i;j<end;j++)row.addView(views.get(j));
            LinearLayout.LayoutParams lp=new LinearLayout.LayoutParams(-1,-2);lp.topMargin=dp(a,4);parent.addView(row,lp);
        }
    }
    private static void section(Activity a,LinearLayout parent,String name,ArrayList<View> views){
        if(views.isEmpty())return;TextView title=text(a,name,13,MyPagePalette298.secondary(a));
        LinearLayout.LayoutParams lp=new LinearLayout.LayoutParams(-1,-2);lp.topMargin=dp(a,8);lp.bottomMargin=dp(a,3);
        if(Build.VERSION.SDK_INT>=28)title.setAccessibilityHeading(true);parent.addView(title,lp);rows(a,parent,views,2);
    }
    private static ArrayList<View> select(Activity a,View[] choices,int... kinds){
        ArrayList<View> result=new ArrayList<>();for(int kind:kinds){
            View candidate=choices[kind];if(candidate==null)continue;LinearLayout row=(LinearLayout)candidate;
            TextView title=(TextView)row.getChildAt(1);row.removeViewAt(0);
            ImageView icon=new ImageView(a);icon.setImageDrawable(new Glyph(a,kind));icon.setScaleType(ImageView.ScaleType.FIT_CENTER);
            LinearLayout.LayoutParams lp=new LinearLayout.LayoutParams(dp(a,20),dp(a,20));if(Build.VERSION.SDK_INT>=17)lp.setMarginEnd(dp(a,9));else lp.rightMargin=dp(a,9);
            row.addView(icon,0,lp);decorative(icon);decorative(title);title.setTextSize(14);title.setSingleLine(false);title.setMaxLines(Integer.MAX_VALUE);title.setEllipsize(null);title.setPadding(0,0,0,0);title.setTextColor(MyPagePalette298.title(a));
            if(kind==1)watchFit(title,title.getText().toString());
            if(kind==7)watchFit(title,tr(a,"フォローマイリスト","Followed lists","追蹤清單"));
            row.setFocusable(true);row.setGravity(16);row.setBackgroundDrawable(MyPagePalette298.tile(a,false));relative(row,dp(a,10),dp(a,7),dp(a,10),dp(a,7));row.setMinimumHeight(dp(a,48));result.add(row);
        }
        return result;
    }
    private static int role(Intent intent){
        if(intent==null)return -1;ComponentName component=intent.getComponent();String name=component==null?"":component.getClassName();
        switch(name){
            case "com.sauzask.nicoid.NicoidMylistGroupActivity":return 2;
            case "com.sauzask.nicoid.NicoidVideoListActivity":
                int t=intent.getIntExtra("type",-1);if(t==4)return 0;if(t==9&&"deflist".equals(intent.getDataString()))return 1;return -1;
            case "com.sauzask.nicoid.NicoidUserVideoListActivity":return 4;
            case "com.sauzask.nicoid.NicoidNicorepoActivity":return intent.getBooleanExtra("nicoid_followed_mylists",false)?7:8;
            case "com.sauzask.nicoid.NicoidCacheManagerActivity":return 3;
            case "com.sauzask.nicoid.NicoidFavUserActivity":return 6;
            default:break;
        }
        if(component==null&&"android.intent.action.VIEW".equals(intent.getAction())){
            Uri uri=intent.getData();if(uri!=null&&"https".equals(uri.getScheme())&&"www.nicovideo.jp".equals(uri.getHost())){
                String path=uri.getPath();if(path!=null&&path.startsWith("/user/")){
                    int slash=path.indexOf('/',6);if(slash>6&&validId(path.substring(6,slash))){
                        if("/series".equals(path.substring(slash)))return 5;if("/follower".equals(path.substring(slash)))return 9;
                    }
                }
            }
        }
        return -1;
    }
    private static void addService(Activity a,ArrayList<View> list,int route,String label,int kind,boolean large){
        if(!MyPageRoutes298.available(route,null))return;Button b=new Button(a);b.setText(label);b.setTextSize(14);b.setTextColor(MyPagePalette298.title(a));b.setAllCaps(false);b.setSingleLine(false);b.setMaxLines(Integer.MAX_VALUE);b.setEllipsize(null);b.setGravity(large?17:0x800013);
        if(Build.VERSION.SDK_INT>=21){b.setStateListAnimator(null);b.setElevation(0);}
        b.setBackgroundDrawable(MyPagePalette298.tile(a,large));if(Build.VERSION.SDK_INT>=21)b.setBackgroundTintList(null);
        int side=dp(a,large?23:20);Glyph base=new Glyph(a,kind);base.setBounds(0,0,side,side);Drawable glyph=base;IconMotion265 motion=IconMotion265.adopt(b,glyph,29);if(motion!=null)glyph=motion;
        b.setCompoundDrawablePadding(dp(a,large?4:8));if(large)b.setCompoundDrawables(null,glyph,null,null);else if(Build.VERSION.SDK_INT>=17)b.setCompoundDrawablesRelative(glyph,null,null,null);else b.setCompoundDrawables(glyph,null,null,null);
        relative(b,dp(a,large?5:10),dp(a,large?8:7),dp(a,large?5:10),dp(a,large?8:7));
        b.setMinimumHeight(dp(a,large?64:48));b.setMinHeight(dp(a,large?64:48));b.setMinimumWidth(0);b.setMinWidth(0);
        if(route==100){b.setContentDescription(label);watchFit(b,tr(a,"お知らせ","Notifications","通知"));}
        if(route>=120&&route<=123){
            b.setContentDescription(label);
            if(route==120)watchFit(b,tr(a,"チャンネル購入分","Channel purchases","頻道購買紀錄"));
            else if(route==121)watchFit(b,tr(a,"フォロー番組","Followed shows","追蹤節目"));
            else if(route==122)watchFit(b,tr(a,"クリサポツール","Creator tools","創作者工具"));
            else if(route==123)watchFit(b,tr(a,"広場（β）","Hiroba (beta)","廣場（測試）"));
        }
        b.setOnClickListener(new Service(a,route));list.add(b);
    }
    static void compose(Activity a,LinearLayout root) {
        if(a==null||root==null||root.getChildCount()==0)return;
        View profile=root.getChildAt(0);
        if(!(profile instanceof LinearLayout)||profile.getParent()!=root)return;
        int count=root.getChildCount();
        View[] original=new View[count];
        ViewGroup.LayoutParams[] params=new ViewGroup.LayoutParams[count];
        View[] choices=new View[10];
        for(int i=0;i<count;i++){
            View child=root.getChildAt(i);
            original[i]=child;
            params[i]=child.getLayoutParams();
            if(i==0)continue;
            Object tag=child.getTag(ROLE);
            if(tag instanceof Integer){
                int kind=((Integer)tag).intValue();
                if(kind<0||kind>=10||choices[kind]!=null||!(child instanceof LinearLayout))return;
                LinearLayout row=(LinearLayout)child;
                if(row.getChildCount()!=2||!(row.getChildAt(1) instanceof TextView))return;
                choices[kind]=row;
            }else if(child.getClass()!=View.class)return;
        }
        if(choices[0]==null||choices[1]==null||choices[2]==null||choices[3]==null||choices[6]==null||choices[7]==null||choices[8]==null)return;
        LinearLayout content=column(a);
        int horizontal=dp(a,14);relative(content,horizontal,dp(a,12),horizontal,dp(a,12));
        try{
            root.removeAllViews();
            profile.setPadding(0,0,0,0);
            content.addView(profile,new LinearLayout.LayoutParams(-1,-2));
            if(((LinearLayout)profile).getChildCount()==1&&((LinearLayout)profile).getChildAt(0) instanceof TextView){
                TextView status=(TextView)((LinearLayout)profile).getChildAt(0);
                status.setTextColor(MyPagePalette298.secondary(a));status.setMinHeight(dp(a,36));status.setGravity(16);
            }
            ArrayList<View> notices=new ArrayList<>();
            addService(a,notices,100,tr(a,"あなたへのお知らせ","Your notifications","給你的通知"),10,true);
            addService(a,notices,101,tr(a,"ニコニコインフォ","Niconico Info","Niconico 資訊"),11,true);
            addService(a,notices,102,tr(a,"福引・ガチャ","Lottery & gacha","抽獎・轉蛋"),12,true);
            rows(a,content,notices,Math.min(3,Math.max(1,notices.size())));
            section(a,content,tr(a,"ライブラリ","Library","媒體庫"),select(a,choices,0,1,2,3));
            section(a,content,tr(a,"クリエイター","Creator","創作者"),select(a,choices,4,5));
            section(a,content,tr(a,"フォロー・交流","Following & activity","追蹤與交流"),select(a,choices,6,7,8,9));
            ArrayList<View> services=new ArrayList<>();
            addService(a,services,110,tr(a,"チケットセンター","Ticket center","票券中心"),13,false);
            addService(a,services,111,tr(a,"ニコニ貢献","Niconico contributions","Niconico 貢獻"),14,false);
            addService(a,services,112,tr(a,"実績・バッジ","Achievements & badges","成就・徽章"),15,false);
            addService(a,services,120,(String)MyPageRoutes298.label(a,120),17,false);
            addService(a,services,121,(String)MyPageRoutes298.label(a,121),18,false);
            addService(a,services,122,(String)MyPageRoutes298.label(a,122),19,false);
            addService(a,services,123,(String)MyPageRoutes298.label(a,123),20,false);
            section(a,content,tr(a,"ニコニコサービス","Niconico services","Niconico 服務"),services);
            content.setTag("nicoid-dialog-action");
            root.addView(content,new LinearLayout.LayoutParams(-1,-2));
        }catch(RuntimeException|LinkageError failure){
            root.removeAllViews();
            for(int i=0;i<count;i++){
                if(original[i].getParent() instanceof ViewGroup)((ViewGroup)original[i].getParent()).removeView(original[i]);
                root.addView(original[i],params[i]);
            }
        }
    }
    static boolean profile(Activity a,LinearLayout parent,org.json.JSONObject user,String id) {
        if(a==null||parent==null||a.isFinishing()||parent.getParent()==null)return true;
        if(user==null||!sameAccount(id)){
            profileStatus(a,parent,tr(a,"プロフィールを取得できませんでした","Unable to load profile","無法載入個人資料"));return true;
        }
        String responseId=user.optString("id","");
        if(validId(responseId)&&!id.equals(responseId)){
            profileStatus(a,parent,tr(a,"プロフィールを取得できませんでした","Unable to load profile","無法載入個人資料"));return true;
        }
        ImageView avatar;
        TextView fallback;
        try{
            String name=user.optString("nickname",user.optString("name",""));
            if(name==null||name.trim().isEmpty()||"null".equals(name))name=tr(a,"マイプロフィール","My profile","我的個人資料");
            LinearLayout content=column(a);
            LinearLayout headline=new LinearLayout(a);headline.setGravity(16);
            FrameLayout avatarBox=new FrameLayout(a);int size=dp(a,48);
            fallback=text(a,new String(Character.toChars(name.codePointAt(0))),18,MyPagePalette298.accent(a));
            fallback.setGravity(17);
            android.graphics.drawable.GradientDrawable disc=new android.graphics.drawable.GradientDrawable();
            disc.setShape(android.graphics.drawable.GradientDrawable.OVAL);disc.setColor(MyPagePalette298.card(a));fallback.setBackgroundDrawable(disc);decorative(fallback);
            avatarBox.addView(fallback,new FrameLayout.LayoutParams(-1,-1));
            avatar=new ImageView(a);avatar.setScaleType(ImageView.ScaleType.CENTER_CROP);
            if(Build.VERSION.SDK_INT>=21){
                android.graphics.drawable.GradientDrawable outline=new android.graphics.drawable.GradientDrawable();
                outline.setShape(android.graphics.drawable.GradientDrawable.OVAL);outline.setColor(0x01000000);avatar.setBackgroundDrawable(outline);avatar.setClipToOutline(true);
            }
            decorative(avatar);avatarBox.addView(avatar,new FrameLayout.LayoutParams(-1,-1));
            LinearLayout.LayoutParams avatarLp=new LinearLayout.LayoutParams(size,size);
            if(Build.VERSION.SDK_INT>=17)avatarLp.setMarginEnd(dp(a,9));else avatarLp.rightMargin=dp(a,9);
            headline.addView(avatarBox,avatarLp);
            LinearLayout names=column(a);TextView title=text(a,name,18,MyPagePalette298.title(a));
            title.setTypeface(Typeface.DEFAULT,1);names.addView(title,new LinearLayout.LayoutParams(-1,-2));
            String label=new StringBuilder("ID: ").append(id).toString();
            Object premium=user.opt("isPremium");
            if(premium instanceof Boolean)label=new StringBuilder(String.valueOf((Object)label)).append(" · ").append(((Boolean)premium).booleanValue()?tr(a,"プレミアム会員","Premium member","付費會員"):tr(a,"一般会員","Standard member","一般會員")).toString();
            names.addView(text(a,label,12,MyPagePalette298.secondary(a)),new LinearLayout.LayoutParams(-1,-2));
            headline.addView(names,new LinearLayout.LayoutParams(0,-2,1));
            Button edit=DialogCommandCompat283.neutral(a,tr(a,"編集","Edit","編輯"));
            edit.setOnClickListener(new AccountPage$$ExternalSyntheticLambda1(a));
            edit.setAllCaps(false);edit.setSingleLine(false);edit.setMaxLines(Integer.MAX_VALUE);edit.setEllipsize(null);
            edit.setMinimumHeight(dp(a,48));edit.setMinHeight(dp(a,48));edit.setMinimumWidth(dp(a,48));edit.setMinWidth(dp(a,48));
            android.content.res.Configuration cfg=a.getResources().getConfiguration();
            boolean separate=cfg.screenWidthDp>0&&cfg.screenWidthDp<340&&cfg.fontScale>=1.3f||cfg.fontScale>=1.7f;
            if(!separate){
                LinearLayout.LayoutParams lp=new LinearLayout.LayoutParams(-2,-2);
                if(Build.VERSION.SDK_INT>=17)lp.setMarginStart(dp(a,4));else lp.leftMargin=dp(a,4);
                headline.addView(edit,lp);content.addView(headline,new LinearLayout.LayoutParams(-1,-2));
            }else{
                content.addView(headline,new LinearLayout.LayoutParams(-1,-2));
                LinearLayout.LayoutParams lp=new LinearLayout.LayoutParams(-2,-2);lp.gravity=0x800005;content.addView(edit,lp);
            }
            LinearLayout metrics=new LinearLayout(a);metrics.setBaselineAligned(false);
            org.json.JSONObject level=user.optJSONObject("userLevel");
            metric(a,metrics,level==null?null:level.opt("currentLevel"),tr(a,"レベル","Level","等級"));
            metric(a,metrics,user.opt("followeeCount"),tr(a,"フォロー中","Following","追蹤中"));
            metric(a,metrics,user.opt("followerCount"),tr(a,"フォロワー","Followers","追蹤者"));
            LinearLayout.LayoutParams statsLp=new LinearLayout.LayoutParams(-1,-2);statsLp.topMargin=dp(a,7);statsLp.bottomMargin=dp(a,5);content.addView(metrics,statsLp);
            String desc=user.optString("description","");
            if(!desc.isEmpty()&&!"null".equals(desc)){
                desc=Html.fromHtml(desc).toString().trim();
                if(!desc.isEmpty()){
                    TextView bio=text(a,desc,12,MyPagePalette298.secondary(a));bio.setMaxLines(2);bio.setEllipsize(TextUtils.TruncateAt.END);
                    bio.setOnClickListener(new Bio(bio));bio.setFocusable(true);bio.setMinimumHeight(dp(a,48));bio.setGravity(16);
                    content.addView(bio,new LinearLayout.LayoutParams(-1,-2));
                }
            }
            parent.removeAllViews();parent.addView(content,new LinearLayout.LayoutParams(-1,-2));
        }catch(RuntimeException|LinkageError failure){return false;}
        try{
            org.json.JSONObject icons=user.optJSONObject("icons");
            if(icons!=null){
                String small=icons.optString("small",""),large=icons.optString("large","");
                String url=avatarUrl(small)?small:avatarUrl(large)?large:null;
                if(url!=null)ShortImages.load(url,avatar,fallback);
            }
        }catch(RuntimeException|LinkageError ignored){}
        return true;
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
