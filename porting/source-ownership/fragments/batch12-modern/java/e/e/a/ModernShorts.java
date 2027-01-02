package e.e.a;

import android.app.Activity;
import android.app.AlertDialog;
import android.app.Application;
import android.content.Context;
import android.content.Intent;
import android.content.SharedPreferences;
import android.content.pm.ActivityInfo;
import android.graphics.Bitmap;
import android.graphics.BitmapFactory;
import android.graphics.PorterDuff;
import android.graphics.drawable.GradientDrawable;
import android.net.Uri;
import android.os.Bundle;
import android.os.Handler;
import android.os.SystemClock;
import android.preference.CheckBoxPreference;
import android.preference.Preference;
import android.preference.PreferenceCategory;
import android.preference.PreferenceActivity;
import android.preference.PreferenceGroup;
import android.preference.PreferenceManager;
import android.preference.PreferenceScreen;
import android.util.Log;
import android.util.LruCache;
import android.util.TypedValue;
import android.view.Gravity;
import android.view.MotionEvent;
import android.view.View;
import android.view.ViewGroup;
import android.view.ViewTreeObserver;
import android.widget.Button;
import android.widget.EditText;
import android.widget.FrameLayout;
import android.widget.HorizontalScrollView;
import android.widget.ImageButton;
import android.widget.ImageView;
import android.widget.LinearLayout;
import android.widget.ListView;
import android.widget.ProgressBar;
import android.widget.SeekBar;
import android.widget.ScrollView;
import android.widget.TextView;
import android.widget.Toast;
import android.view.inputmethod.EditorInfo;
import java.io.ByteArrayOutputStream;
import java.io.BufferedReader;
import java.io.InputStreamReader;
import java.net.HttpURLConnection;
import java.net.URL;
import java.util.ArrayList;
import java.util.Iterator;
import java.util.LinkedHashMap;
import java.util.UUID;
import java.util.WeakHashMap;
import java.util.concurrent.ExecutorService;
import java.util.concurrent.Executors;
import org.json.JSONArray;
import org.json.JSONObject;

/** Current ModernShorts genuine source and complete method provenance.
 * Existing nested definitions, synthetic ABI and approved runtime bytes are retained.
 * Proof-only helper projections are never runtime DEX donors.
 */
public final class ModernShorts {
    private static final Handler MAIN = new Handler(android.os.Looper.getMainLooper());
    private static final java.util.concurrent.ThreadPoolExecutor REQUESTS = new java.util.concurrent.ThreadPoolExecutor(
        2, 2, 30, java.util.concurrent.TimeUnit.SECONDS, new java.util.concurrent.LinkedBlockingQueue<Runnable>());
    private static final LinkedHashMap<String, Feed> FEEDS = new LinkedHashMap<>();
    private static final WeakHashMap<Activity, State> STATES = new WeakHashMap<>();
    private static final WeakHashMap<Activity, Boolean> MENU_STATE = new WeakHashMap<>();
    private static final WeakHashMap<View, Long> REFRESH_WATCH = new WeakHashMap<>();
    private static final WeakHashMap<Activity, Integer> REFRESH_MONITORS = new WeakHashMap<>();
    private static final String MODE="nicoid_re_shorts";
    private static final String PLAYER="com.sauzask.nicoid.NicoidVideoActivity";
    private static final String SESSION="nicoid_re_shorts_session";
    private static boolean registered;
    private ModernShorts() {}
    private static final class Item {
        final String id, title, thumbnail, channel;
        final boolean paid;
        int views, likes, comments, duration;
        String posted;

        Item(String id, String title) { this(id, title, ""); }
        Item(String id, String title, String thumbnail) { this(id, title, thumbnail, ""); }
        Item(String id, String title, String thumbnail, String channel) {
            this.id = id;
            this.title = title;
            this.thumbnail = thumbnail == null ? "" : thumbnail;
            this.channel = channel;
            paid = PaidVideos.required(id);
            views = -1;
            likes = -1;
            comments = -1;
        }
    }

    private static final class Feed {
        boolean continuous, fixed;
        final String key = UUID.randomUUID().toString();
        final ArrayList<Item> items = new ArrayList<>();

        Feed() {}
        // Retain the existing synthetic constructor's binary ABI. Its
        // synthetic DEX access flag is restored by the guarded normalizer.
        Feed(Feed ignored) { this(); }
    }

    // Retain the actual current class layout; lifecycle behavior stays in the
    // existing enclosing ModernShorts implementation.
    private static final class Home {
        String account, pendingAnchor;
        java.util.LinkedHashSet anchors;
        android.widget.GridView grid;
        int initialPages, order;
        boolean loadingMore, pendingInitial, searching;
        long prefetchDeadline;
        android.widget.TextView message, sort;
        android.widget.ProgressBar progress;
        android.widget.EditText query;
        ShortsChrome274.Anchor recommendationAnchor;
        Feed recommendations;
        android.widget.ImageButton refresh;
        android.widget.Button retry, search;
        android.widget.LinearLayout root, rows;

        private Home() {}
        Home(Home ignored) { this(); }
    }

    private static final class State {
        android.view.View bar, video;
        boolean blocked, busy, cancelling, controlsTapped, dead, dragging;
        boolean home, homeVisible, launching, normalPresentation, returnFromNormal;
        android.view.ViewTreeObserver.OnPreDrawListener controlsListener;
        android.view.ViewTreeObserver.OnGlobalLayoutListener listener;
        long downTime, returnPosition;
        Feed feed;
        Home homeView;
        int index;
        android.widget.TextView number;
        android.widget.ProgressBar progress;
        Runnable redraw, resumeRequest;
        NetworkTask request;
        String requestAccount;
        float x,y;

        private State() {}
        State(State ignored) { this(); }
    }

    private interface Result {
        void done(ArrayList<Item> items, Exception error);
    }
    // Existing exact runtime helper bridges; original ABI preserved.
    private static SharedPreferences prefs(Context c){return ModernShortsLogic279.prefs(c);}
    private static int dp(Context c,int n){return ShortsViewLogic277.dp(c,n);}
    private static int color(Context c,int attr,int fallback){return ShortsViewLogic277.color(c,attr,fallback);}
    private static void removeMovedMenuRows(ArrayList<?> rows){ModernShortsLogic279.removeMovedMenuRows(rows);}
    private static void addMenuRow(ArrayList<?> rows,boolean header,String title,String desc,Intent intent,int kind){ModernShortsMenu280.addMenuRow(rows,header,title,desc,intent,kind);}
    private static boolean hasTitle(Object row,String title){return ModernShortsLogic279.hasTitle(row,title);}
    private static boolean isRefreshing(View v){return ModernShortsLogic279.isRefreshing(v);}
    private static void setRefreshing(View v,boolean b){ModernShortsLogic279.setRefreshing(v,b);}
    private static void log(Exception e){ModernShortsLogic279.log(e);}

    private static ImageButton icon(Context c,String kind,String label){return ShortsPlayer276.icon(c,kind,label);}
    private static void liftController(Activity a){ShortsPlayer276.layout(a);}
    static void loadThumbnail(String url,ImageView i,TextView t){ThumbnailCorners.load(url,i,t);}
    private static void renderHome(Activity a,State s,Home h){ShortsBrowser.render(a,s,h);}
    private static void cooldown277(Home h){ShortsViewLogic277.cooldown(h);}
    private static void moveShortPreview(State s,float f){ShortsFlow276.moveShortPreview(s,f);}
    private static void resetShortPreview(State s){ShortsFlow276.resetShortPreview(s);}
    private static void cancelRequest(State s) {
        if(s.request!=null){s.request.cancel();s.request=null;REQUESTS.purge();}
        s.requestAccount=null;
        s.busy=false;
    }
    static void cancelPrefetch277(State s){
        Home h=s.homeView;
        if(h==null||!h.loadingMore)return;
        cancelRequest(s);
        String anchor=h.pendingAnchor;
        java.util.LinkedHashSet anchors=h.anchors;
        if(anchor!=null&&anchors!=null)anchors.remove(anchor);
        if(h.pendingInitial)h.initialPages++;
        h.pendingInitial=false;
        h.pendingAnchor=null;
        h.loadingMore=false;
        ((View)h.progress).setVisibility(View.GONE);
    }
    private static void clearSearch(Activity a,State s,Home h){
        if(!h.searching||s.dead)return;
        cancelRequest(s);scopeHome277(a,s,h);
        h.searching=false;h.loadingMore=false;h.initialPages=0;s.resumeRequest=null;
        ShortsChrome274.Anchor anchor=h.recommendationAnchor;h.recommendationAnchor=null;
        Feed f=h.recommendations;
        if(f!=null){
            s.feed=f;((View)h.progress).setVisibility(View.GONE);((View)h.retry).setVisibility(View.GONE);
            renderHome(a,s,h);ShortsChrome274.restore(h.grid,anchor);
        }else loadFeed(a,s,h,false);
    }
    private static void fillInitialHome(Activity a,State s,Home h){
        if(h.initialPages>0){
            if(s.feed.items.size()>=100){h.initialPages=0;return;}
            loadMoreHome(a,s,h);
        }
    }
    private static boolean scopeHome277(Activity a,State s,Home h){
        String account=cookie();String previous=h.account;h.account=account;
        if(previous!=null&&!java.util.Objects.equals(account,previous)){
            cancelRequest(s);
            s.resumeRequest=null;h.recommendations=null;h.recommendationAnchor=null;h.anchors=null;h.pendingAnchor=null;
            h.pendingInitial=false;h.loadingMore=false;h.searching=false;h.initialPages=0;h.prefetchDeadline=0;
            s.feed=new Feed();renderHome(a,s,h);return true;
        }return false;
    }
    private static void remember(Feed f){
        FEEDS.put(f.key,f);
        if(FEEDS.size()>4)FEEDS.remove(FEEDS.keySet().iterator().next());
    }
    private static void slideShort(Activity a,int offset){
        android.content.res.Resources r=a.getResources();String pkg=a.getPackageName();
        String enter,exit;
        if(offset>0){enter="abc_slide_in_bottom";exit="abc_slide_out_top";}
        else{enter="abc_slide_in_top";exit="abc_slide_out_bottom";}
        int in=r.getIdentifier(enter,"anim",pkg);int out=r.getIdentifier(exit,"anim",pkg);
        a.overridePendingTransition(in,out);
    }
    private static void update(State s){
        if(s.number!=null)s.number.setText(new StringBuilder(String.valueOf(s.index+1)).append("/").append(s.feed.items.size()).toString());
    }
    private static Intent player(Context c,String id){
        return new Intent("android.intent.action.VIEW",Uri.parse(new StringBuilder("https://www.nicovideo.jp/watch/").append(id).toString()))
                .setClassName(c.getPackageName(),"com.sauzask.nicoid.NicoidVideoActivity").putExtra("intentselect",true);
    }
    private static String cookie(){
        try{
            Class<?> klass=Class.forName("e.e.a.v0");
            Object store=klass.getField("b").get(null);
            if(store==null)return "";
            return (String)klass.getMethod("a",Class.forName("org.apache.http.client.CookieStore")).invoke(null,store);
        }catch(Exception e){return "";}
    }
    private static Button button(Context c,String text){
        Button shared=DialogCommandCompat283.optionalListAction286(c,text);
        if(shared!=null)return shared;
        Button b=new Button(c);b.setText(text);b.setTextColor(color(c,0x7f03005e,0xff52cca3));
        b.setMinWidth(0);((View)b).setMinimumWidth(0);b.setTextSize(14);b.setAllCaps(false);
        b.setTypeface(android.graphics.Typeface.create("sans-serif-medium",android.graphics.Typeface.NORMAL));
        ((View)b).setPadding(dp(c,16),0,dp(c,16),0);
        GradientDrawable bg=new GradientDrawable();bg.setColor(color(c,android.R.attr.colorBackground,0xff1b1d22));
        bg.setCornerRadius(dp(c,24));((View)b).setBackground(new android.graphics.drawable.RippleDrawable(
            android.content.res.ColorStateList.valueOf((color(c,0x7f03005e,0xff52cca3)&0xffffff)|0x33000000),bg,null));return b;
    }
    public static void addMenu(Context c,ArrayList<?> rows){
        UiStrings.selectLanguage(prefs(c).getString("app_lang","0"));register(c);removeMovedMenuRows(rows);
        if(c instanceof Activity)MENU_STATE.put((Activity)c,prefs(c).getBoolean("show_shorts_menu",true));
        if(!prefs(c).getBoolean("show_shorts_menu",true))return;
        Intent i=player(c,"ss0").setData(Uri.parse("nicoid-re://shorts"));
        addMenuRow(rows,false,"ショート","ショート動画の視聴",i,0);
    }
    @SuppressWarnings({"rawtypes","unchecked"})
    public static void finishMenu(Context c,ArrayList<?> rows){
        LocalLibraryRoutes272.drawer(c,rows);NicoliveEntry.addMenu(c,rows);
        UiStrings.selectLanguage(prefs(c).getString("app_lang","0"));
        for(Iterator<?> it=rows.iterator();it.hasNext();){
            Object row=it.next();
            if(hasTitle(row,"アプリを再起動")||hasTitle(row,"デバッグログを共有")||hasTitle(row,"その他"))it.remove();
        }
        ArrayList tail=new ArrayList();
        addMenuRow(tail,true,"その他","",null,0);addMenuRow(tail,false,"アプリを再起動","設定を反映して最初から開く",null,4);
        int at=rows.size();
        for(int n=0;n<rows.size();n++)if(hasTitle(rows.get(n),"アプリ設定")){at=n+1;break;}
        ((ArrayList)rows).addAll(at,tail);
    }
    private static void watchRefresh(View root) {
        if(root.getClass().getName().equals("androidx.swiperefreshlayout.widget.SwipeRefreshLayout")){
            boolean refreshing=isRefreshing(root);Long started=REFRESH_WATCH.get(root);
            if(!refreshing){REFRESH_WATCH.remove(root);return;}
            long now=SystemClock.uptimeMillis();
            if(started==null)REFRESH_WATCH.put(root,now);
            else if(now-started>=10000){
                setRefreshing(root,false);REFRESH_WATCH.remove(root);
                FeedbackHud219.makeText(root.getContext(),"更新が完了しませんでした。もう一度お試しください。",Toast.LENGTH_SHORT).show();
            }return;
        }
        if(root instanceof ViewGroup){
            ViewGroup group=(ViewGroup)root;
            for(int i=0;i<group.getChildCount();i++)watchRefresh(group.getChildAt(i));
        }
    }
    private static void monitorRefresh(Activity a,int generation){
        MAIN.postDelayed(()->{
            if(!Integer.valueOf(generation).equals(REFRESH_MONITORS.get(a))||a.isFinishing())return;
            watchRefresh(a.getWindow().getDecorView());monitorRefresh(a,generation);
        },1000);
    }



    static int append(Context c,Feed f,ArrayList<Item> items){return ShortsFlow276.append(c,f,items);}

    private static void complete(State s,NetworkTask task,Result result,ArrayList<Item> items,Exception error){
        MAIN.post(()->{
            if(task.cancelled()||s.dead||s.request!=task)return;
            boolean same=java.util.Objects.equals(s.requestAccount,cookie());
            s.requestAccount=null;
            Result done=result;ArrayList<Item> delivered=items;Exception failure=error;
            if(!same){delivered=new ArrayList<>();failure=new IllegalStateException("Account changed");}
            s.request=null;s.resumeRequest=null;
            done.done(delivered,failure);
        });
    }
    private static void extend(Activity a,State s,String anchor,boolean play){
        if(s.busy||s.dead)return;s.busy=true;
        if(s.progress!=null)((View)s.progress).setVisibility(View.VISIBLE);
        s.resumeRequest=()->extend(a,s,anchor,play);
        request(s,anchor,(items,error)->{
            if(s.dead||a.isFinishing())return;s.busy=false;
            if(s.progress!=null)((View)s.progress).setVisibility(View.GONE);
            if(error!=null){FeedbackHud219.makeText(a,"一覧を取得できませんでした。もう一度お試しください",Toast.LENGTH_SHORT).show();return;}
            int count=append(a,s.feed,items);update(s);
            if(play&&s.index+1<s.feed.items.size())launch(a,s,s.index+1);
            else if(count==0)FeedbackHud219.makeText(a,"新しいショート動画が見つかりませんでした",Toast.LENGTH_SHORT).show();
        });
    }
    private static void loadFeed(Activity a,State s,Home h,boolean play){
        cancelPrefetch277(s);
        if(s.busy||s.dead)return;
        scopeHome277(a,s,h);h.searching=false;h.loadingMore=false;s.busy=true;
        ((View)h.progress).setVisibility(View.VISIBLE);((View)h.retry).setVisibility(View.GONE);
        ShortsChrome274.loading(h.message,false);
        s.resumeRequest=()->loadFeed(a,s,h,play);
        request(s,null,(items,error)->{
            s.busy=false;
            if(s.dead||a.isFinishing())return;
            if(scopeHome277(a,s,h)){if(s.homeVisible)loadFeed(a,s,h,false);return;}
            ((View)h.progress).setVisibility(View.GONE);
            if(error!=null||items.isEmpty()){
                h.message.setText("ショート動画を取得できませんでした。通信状態を確認して再試行してください。");
                ((View)h.retry).setVisibility(View.VISIBLE);return;
            }
            Feed f=ShortsBrowser.merge(a,h,items);s.feed=f;remember(f);
            h.initialPages=5;h.prefetchDeadline=0;
            s.busy=true;renderHome(a,s,h);s.busy=false;
            if(play&&!s.feed.items.isEmpty()){launch(a,s,ShortsBrowser.firstIndex277(s,h));return;}
            fillInitialHome(a,s,h);
        });
    }
    static void loadMoreHome(Activity a,State s,Home h){
        if(!s.homeVisible||s.launching||a.isFinishing())return;
        if(scopeHome277(a,s,h)){loadFeed(a,s,h,false);return;}
        if(SystemClock.elapsedRealtime()<h.prefetchDeadline||s.busy||s.dead||h.searching)return;
        String id=ShortsBrowser.nextAnchor(s,h);
        if(id==null){h.initialPages=0;return;}
        h.pendingAnchor=id;int pages=h.initialPages;h.pendingInitial=false;
        if(pages>0){h.initialPages=pages-1;h.pendingInitial=true;}
        s.busy=true;h.loadingMore=true;((View)h.progress).setVisibility(View.VISIBLE);
        request(s,id,(items,error)->{
            if(s.dead||a.isFinishing())return;
            if(scopeHome277(a,s,h)){if(s.homeVisible)loadFeed(a,s,h,false);return;}
            s.busy=false;((View)h.progress).setVisibility(View.GONE);
            if(h.loadingMore){
                h.loadingMore=false;h.pendingAnchor=null;h.pendingInitial=false;
                boolean failed=false;
                if(error==null){
                    Feed f=s.feed;
                    int count=append(a,f,items);ShortsBrowser.appended(items,count);
                    if(count==0){
                        if(h.initialPages>0){fillInitialHome(a,s,h);return;}
                    }else{
                        remember(f);ShortsChrome274.Anchor anchor=ShortsChrome274.capture(h.grid);
                        s.busy=true;renderHome(a,s,h);ShortsChrome274.restore(h.grid,anchor);
                        s.busy=false;fillInitialHome(a,s,h);return;
                    }
                }else failed=true;
                cooldown277(h);h.initialPages=0;ShortsHomeUi.moreStatus(h.message,failed);return;
            }
            if(error==null&&!items.isEmpty()){
                s.feed=new Feed((Feed)null);append(a,s.feed,items);remember(s.feed);renderHome(a,s,h);return;
            }
            h.message.setText(error!=null?"検索結果を取得できませんでした。通信状態を確認して再試行してください。":"ショート動画が見つかりませんでした。キーワードを変えてお試しください。");
            if(error!=null)((View)h.retry).setVisibility(View.VISIBLE);
        });
    }
    private static void search(Activity a,State s,Home h){
        String query=((Object)h.query.getText()).toString().trim();
        if(query.isEmpty()){clearSearch(a,s,h);return;}
        if(s.dead)return;
        if(!h.searching)h.recommendationAnchor=ShortsChrome274.capture(h.grid);
        scopeHome277(a,s,h);cancelPrefetch277(s);cancelRequest(s);
        s.busy=true;h.searching=true;h.loadingMore=false;h.initialPages=0;
        ((View)h.progress).setVisibility(View.VISIBLE);((View)h.retry).setVisibility(View.GONE);
        ShortsChrome274.loading(h.message,true);h.rows.removeAllViews();
        s.resumeRequest=()->search(a,s,h);
        requestSearch(s,query,(items,error)->{
            if(s.dead||a.isFinishing())return;
            if(scopeHome277(a,s,h)){if(s.homeVisible)loadFeed(a,s,h,false);return;}
            s.busy=false;((View)h.progress).setVisibility(View.GONE);
            if(h.loadingMore){
                h.loadingMore=false;h.pendingAnchor=null;h.pendingInitial=false;
                boolean failed=false;
                if(error==null){
                    Feed f=s.feed;
                    int count=append(a,f,items);ShortsBrowser.appended(items,count);
                    if(count==0){
                        if(h.initialPages>0){fillInitialHome(a,s,h);return;}
                    }else{
                        remember(f);ShortsChrome274.Anchor anchor=ShortsChrome274.capture(h.grid);
                        s.busy=true;renderHome(a,s,h);ShortsChrome274.restore(h.grid,anchor);
                        s.busy=false;fillInitialHome(a,s,h);return;
                    }
                }else failed=true;
                cooldown277(h);h.initialPages=0;ShortsHomeUi.moreStatus(h.message,failed);return;
            }
            if(error==null&&!items.isEmpty()){
                s.feed=new Feed((Feed)null);append(a,s.feed,items);remember(s.feed);renderHome(a,s,h);return;
            }
            h.message.setText(error!=null?"検索結果を取得できませんでした。通信状態を確認して再試行してください。":"ショート動画が見つかりませんでした。キーワードを変えてお試しください。");
            if(error!=null)((View)h.retry).setVisibility(View.VISIBLE);
        });
    }
    private static View.OnClickListener previousClick(Activity a,State s){return v->step(a,s,-1);}
    private static View.OnClickListener nextClick(Activity a,State s){return v->step(a,s,1);}



    private static void register(Context c){
        UiStrings.selectLanguage(prefs(c).getString("app_lang","0"));
        if(registered)return;
        registered=true;
        Application app=(Application)c.getApplicationContext();
        app.registerActivityLifecycleCallbacks(new ModernShorts$2());
    }
    private static boolean interactive(View v,float x,float y){
        if(v.getVisibility()!=View.VISIBLE)return false;
        int[] at=new int[2];v.getLocationOnScreen(at);
        if(x<at[0]||y<at[1]||x>=at[0]+v.getWidth()||y>=at[1]+v.getHeight())return false;
        if(v instanceof Button||v instanceof SeekBar||v instanceof EditText||v instanceof ImageButton||((v instanceof TextView||v instanceof ImageView)&&v.isClickable()))return true;
        if(v instanceof ViewGroup){ViewGroup g=(ViewGroup)v;for(int n=g.getChildCount()-1;n>=0;n--)if(interactive(g.getChildAt(n),x,y))return true;}
        return false;
    }
    public static void attach(Activity a){
        if(CastControls218.phone(a))return;
        Uri uri=a.getIntent().getData();String id=uri==null?null:uri.getLastPathSegment();
        if(!a.getIntent().getBooleanExtra("nicoid_re_shorts",false)&&(uri==null||!uri.getPath().startsWith("/shorts/")))return;
        if(!ShortsRules.videoId(id))return;
        a.getIntent().putExtra("nicoid_re_shorts",true);
        if(STATES.containsKey(a))return;
        register(a);a.setRequestedOrientation(1);
        State s=new State((State)null);
        s.index=a.getIntent().getIntExtra("nicoid_re_shorts_index",0);
        s.feed=FEEDS.get(a.getIntent().getStringExtra("nicoid_re_shorts_session"));
        if(s.feed==null){
            s.feed=new Feed((Feed)null);s.feed.items.add(new Item(id,"現在のショート"));s.index=0;remember(s.feed);
        }
        if(s.index<0||s.index>=s.feed.items.size())s.index=0;
        STATES.put(a,s);install(a,s,0);
        if(s.feed.items.size()==1)extend(a,s,id,false);
    }
    public static boolean bootstrap(Activity a){
        Uri uri=a.getIntent().getData();
        if(uri==null||!"nicoid-re".equals(uri.getScheme())||!"shorts".equals(uri.getHost()))return false;
        register(a);
        State s=new State((State)null);s.feed=new Feed((Feed)null);s.home=true;STATES.put(a,s);
        a.setRequestedOrientation(1);
        Home h=buildHome(a);LinearLayout root=h.root;s.homeView=h;a.setContentView(root);s.progress=h.progress;
        s.redraw=()->{ State state=s; if(scopeHome277(a,state,h)){loadFeed(a,state,h,false);return;} if(!state.feed.items.isEmpty())renderHome(a,state,h); fillInitialHome(a,state,h); };
        Button retry=h.retry;((View)retry).setOnClickListener(v->retryHome(a,s,h));PressFeedback.apply(retry);
        ImageButton refresh=h.refresh;ShortsBrowser.attach(a,s,h);PlaybackPresentation.shortsRanking(a,s,h,refresh);
        ((View)refresh).setOnClickListener(v->{if(((Object)h.query.getText()).toString().trim().isEmpty())loadFeed(a,s,h,false);else search(a,s,h);});PressFeedback.apply(refresh);
        Button find=h.search;((View)find).setOnClickListener(v->search(a,s,h));PressFeedback.apply(find);
        h.query.setOnEditorActionListener((v,action,event)->{if(action==3||action==2){search(a,s,h);return true;}return false;});
        loadFeed(a,s,h,true);return true;
    }
    private static Home buildHome(Activity a){
        Home h=new Home((Home)null);
        h.root=new LinearLayout(a);h.root.setOrientation(1);
        ((View)h.root).setPadding(dp(a,20),dp(a,8),dp(a,20),dp(a,12));
        ((View)h.root).setBackgroundColor(color(a,0x1010031,0xff101116));
        LinearLayout header=new LinearLayout(a);header.setGravity(16);PlaybackPresentation.shortsHeader(a,header);
        LinearLayout titles=new LinearLayout(a);titles.setOrientation(1);
        TextView title=new TextView(a);ShortsChrome274.title(title);titles.addView(title);
        header.addView(titles,new LinearLayout.LayoutParams(0,-2,1));h.root.addView(header);
        LinearLayout searchRow=new LinearLayout(a);searchRow.setGravity(16);
        ((View)searchRow).setPadding(0,dp(a,12),0,dp(a,8));
        h.query=new EditText(a);h.query.setSingleLine(true);h.query.setTextSize(16);
        PlaybackPresentation.shortsSearch(h.query);h.query.setImeOptions(3);
        LinearLayout.LayoutParams queryLp=new LinearLayout.LayoutParams(0,dp(a,52),1);
        queryLp.rightMargin=dp(a,8);searchRow.addView(h.query,queryLp);
        h.search=button(a,"検索");
        Button searchButton=h.search;
        searchRow.addView(searchButton,new LinearLayout.LayoutParams(-2,DialogCommandCompat283.footerHeight284(searchButton,dp(a,48))));
        h.root.addView(searchRow);
        h.message=new TextView(a);ShortsChrome274.loading(h.message,false);
        h.message.setTextSize(14);h.message.setTextColor(color(a,0x1010038,0xffb8bbc5));
        ((View)h.message).setPadding(0,dp(a,16),0,dp(a,8));h.root.addView(h.message);
        ProgressBar progress=NicoRepoProgress285.optional(a,color(a,0x7f03005e,0xff52cca3));
        if(progress==null){progress=new ProgressBar(a);tint(a,progress);}
        h.progress=progress;((View)progress).setVisibility(8);
        LinearLayout progressRow=new LinearLayout(a);progressRow.setGravity(16);
        progressRow.addView(h.progress,new LinearLayout.LayoutParams(dp(a,22),dp(a,22)));
        LinearLayout root=h.root;root.addView(progressRow,new LinearLayout.LayoutParams(-1,progressHeight(a,progressRow)));
        ScrollView scroll=new ScrollView(a);ShortsHomeUi.setupScroll(scroll);scroll.setClipToPadding(false);
        h.rows=new LinearLayout(a);h.rows.setOrientation(1);scroll.addView(h.rows);
        h.root.addView(scroll,new LinearLayout.LayoutParams(-1,0,1));
        h.retry=button(a,"再試行");((View)h.retry).setVisibility(8);h.root.addView(h.retry);
        FrameLayout footer=new FrameLayout(a);
        ImageButton back=ShortsChrome274.imageButton(a,"niconico","ニコニコ動画のホームに戻る");
        ((View)back).setOnClickListener(v->a.finish());PressFeedback.apply(back);
        if(android.os.Build.VERSION.SDK_INT>=26)ControlChrome270.tooltip(back,"ニコニコ動画に戻る");
        footer.addView(back,new FrameLayout.LayoutParams(dp(a,48),dp(a,48),17));
        h.refresh=ShortsChrome274.imageButton(a,"refresh","ショート一覧を更新");
        footer.addView(h.refresh,new FrameLayout.LayoutParams(dp(a,48),dp(a,48),0x800015));
        h.root.addView(footer,new LinearLayout.LayoutParams(-1,dp(a,48)));return h;
    }
    private static int progressHeight(Activity a,LinearLayout row){((View)row).setMinimumHeight(dp(a,2));return -2;}
    public static void settings(PreferenceActivity a){
        UiStrings.selectLanguage(prefs(a).getString("app_lang","0"));
        PreferenceScreen screen=a.getPreferenceScreen();if(screen==null)return;
        PreferenceGroup group=(PreferenceGroup)a.findPreference("player");if(group==null)group=screen;
        if(a.findPreference("show_shorts_menu")==null){
            CheckBoxPreference p=StockSwitchPreference295.create(a);p.setKey("show_shorts_menu");
            p.setTitle("サイドバーにショートを表示");p.setSummary("ショート動画の入口を表示します");
            SettingsValueStyle246.setDefault(p,Boolean.valueOf(true));group.addPreference(p);
        }
        String ver=PatchVersion237.display();Preference version=PatchInfo.ensure(a,ver);
        if(version!=null){
            version.setSummary(ver);version.setEnabled(true);version.setSelectable(true);
            int[] taps=new int[1];long[] last=new long[1];
            version.setOnPreferenceClickListener(pref->{long now=SystemClock.uptimeMillis();if(now-last[0]>5000)taps[0]=0;last[0]=now;if(++taps[0]==8){taps[0]=0;GameLauncher219.unlock(a);}return true;});
        }
        if(a.findPreference("nicoid_share_debug")==null){
            PreferenceCategory debug=new PreferenceCategory(a);debug.setKey("nicoid_debug_category");debug.setTitle("デバッグ");
            int after=screen.getPreferenceCount();
            for(int n=0;n<screen.getPreferenceCount();n++){
                Preference section=screen.getPreference(n);
                if(containsPreferenceKey(section,"app_lang")||containsPreferenceKey(section,"player_lang")){after=n+1;break;}
            }
            ArrayList<Preference> sections=new ArrayList<>();
            for(int n=0;n<screen.getPreferenceCount();n++)sections.add(screen.getPreference(n));
            for(int n=0;n<sections.size();n++){Preference section=sections.get(n);int order=n*2;if(n>=after)order+=2;section.setOrder(order);}
            debug.setOrder(after*2-1);screen.addPreference(debug);
            Preference share=new Preference(a);share.setKey("nicoid_share_debug");share.setTitle("デバッグログの保存");
            share.setSummary("再生状況や通信エラーなどの診断ログを Download フォルダに保存します。不具合報告時に利用できます");
            share.setOnPreferenceClickListener(pref->{try{Class.forName("e.e.a.ModernDebug").getMethod("share",Context.class).invoke(null,a);}catch(Exception error){log(error);}return true;});debug.addPreference(share);
        }
        UiText.preferences(screen);
    }
    private static void showList(Activity a,State s){
        LinearLayout root=new LinearLayout(a);root.setOrientation(1);
        ((View)root).setPadding(dp(a,16),dp(a,12),dp(a,16),dp(a,12));
        GradientDrawable bg=new GradientDrawable();bg.setCornerRadius(dp(a,24));
        bg.setColor(color(a,0x1010031,0xff1b1d22));((View)root).setBackground(bg);
        TextView title=new TextView(a);title.setText("ショート動画");title.setTextSize(22);title.setTextColor(color(a,0x1010036,-1));root.addView(title);
        ScrollView scroll=new ScrollView(a);LinearLayout rows=new LinearLayout(a);rows.setOrientation(1);
        scroll.addView(rows);root.addView(scroll,new LinearLayout.LayoutParams(-1,dp(a,400)));
        AlertDialog dialog=UiDialogs.builder(a).setView(root).create();
        for(int n=0;n<s.feed.items.size();n++){
            final int index=n;Item item=s.feed.items.get(n);
            LinearLayout row=new LinearLayout(a);row.setGravity(16);((View)row).setPadding(dp(a,8),dp(a,8),dp(a,8),dp(a,8));
            GradientDrawable shape=new GradientDrawable();shape.setCornerRadius(dp(a,16));shape.setColor(color(a,0x1010031,0xff1b1d22));
            if(n==s.index)shape.setStroke(dp(a,2),color(a,0x7f03005e,0xff52cca3));
            ((View)row).setBackground(shape);
            FrameLayout card=new FrameLayout(a);ImageView image=new ImageView(a);image.setScaleType(ImageView.ScaleType.CENTER_CROP);
            card.addView(image,new FrameLayout.LayoutParams(-1,-1));
            TextView play=new TextView(a);play.setText("▶");play.setGravity(17);play.setTextColor(color(a,0x7f03005e,0xff52cca3));
            card.addView(play,new FrameLayout.LayoutParams(-1,-1));
            row.addView(card,new LinearLayout.LayoutParams(dp(a,70),dp(a,100)));
            PaidVideos.show(card,item.paid);loadThumbnail(item.thumbnail,image,play);
            TextView label=new TextView(a);label.setText(new StringBuilder(String.valueOf(n+1)).append("  ").append(item.title).toString());
            label.setTextSize(15);label.setMaxLines(3);label.setEllipsize(android.text.TextUtils.TruncateAt.END);
            ((View)label).setPadding(dp(a,12),0,0,0);label.setTextColor(color(a,0x1010036,-1));
            row.addView(label,new LinearLayout.LayoutParams(0,-2,1));
            ((View)row).setOnClickListener(v->{dialog.dismiss();if(index!=s.index&&!s.busy)launch(a,s,index);});PressFeedback.apply(row);
            LinearLayout.LayoutParams lp=new LinearLayout.LayoutParams(-1,-2);lp.topMargin=dp(a,8);rows.addView(row,lp);
        }
        LinearLayout footer=new LinearLayout(a);footer.setGravity(0x800005);
        Button refresh=button(a,"更新");
        ((View)refresh).setOnClickListener(v->{dialog.dismiss();extend(a,s,s.feed.items.get(s.index).id,false);});PressFeedback.apply(refresh);
        Button close=button(a,"閉じる");((View)close).setOnClickListener(v->dialog.dismiss());PressFeedback.apply(close);
        footer.addView(refresh);footer.addView(close);root.addView(footer);dialog.show();
        if(dialog.getWindow()!=null){dialog.getWindow().setBackgroundDrawable(new android.graphics.drawable.ColorDrawable(0));UiDialogs.glassCustom257(dialog,root);}
    }
    private static void retryHome(Activity a,State s,Home h){if(((Object)h.query.getText()).toString().trim().isEmpty())loadFeed(a,s,h,false);else search(a,s,h);}

    private static boolean containsPreferenceKey(Preference p,String key){return ShortsFlow276.containsPreferenceKey(p,key);}
    private static void tint(Context c,ProgressBar v){ShortsViewLogic277.tint(c,v);}

    public static boolean active(Activity a){return ShortsViewLogic277.active(STATES,a);}
    private static View find(Activity a,String name){return ModernShortsLogic279.find(a,name);}
    private static String thumbnail(JSONObject a,JSONObject b){return ShortsLogic275.thumbnail(a,b);}

    // Existing compatibility accessors: prove the exact old synthetic ABI
    // and executable body; no newly emitted accessor replaces the runtime.
    static int access$0(Context c,int n){return dp(c,n);}
    static WeakHashMap access$1(){return STATES;}
    static void access$2(Feed f){remember(f);}
    static Intent access$3(Context c,String id){return player(c,id);}
    static WeakHashMap access$4(){return REFRESH_MONITORS;}
    static void access$5(Activity a,int n){monitorRefresh(a,n);}
    static WeakHashMap access$6(){return MENU_STATE;}
    static SharedPreferences access$7(Context c){return prefs(c);}
    static View access$8(Activity a,String name){return find(a,name);}
    static void access$9(Exception e){log(e);}
    static void access$10(State s){cancelRequest(s);}
    private static void install(Activity a, State s, int attempt) {
        if(s.dead||a.isFinishing())return;
        View video=find(a,"videoLayout");
        if(video==null){
            if(attempt<40)MAIN.postDelayed(()->install(a,s,attempt+1),50L);
            return;
        }
        s.video=video;
        ViewGroup.LayoutParams vp=video.getLayoutParams();
        if(vp!=null){vp.width=-1;vp.height=-1;video.setLayoutParams(vp);}
        View picture=find(a,"video_view");
        fillVideo(a);
        if(picture!=null)try{
            java.lang.reflect.Method method=picture.getClass().getMethod("setMeasureBasedOnAspectRatioEnabled",boolean.class);
            Object[] args=new Object[1];args[0]=Boolean.valueOf(false);method.invoke(picture,args);
            ViewGroup.LayoutParams p=picture.getLayoutParams();
            if(p!=null){p.width=-1;p.height=-1;picture.setLayoutParams(p);}
        }catch(Exception e){log(e);}
        if(picture!=null)try{
            Class<?> type=Class.forName("com.devbrackets.android.exomedia.core.video.scale.ScaleType");
            @SuppressWarnings("unchecked") Object fit=Enum.valueOf((Class<? extends Enum>)type,"FIT_CENTER");
            picture.getClass().getMethod("setScaleType",type).invoke(picture,fit);
        }catch(Exception e){log(e);}
        View info=find(a,"info");if(info!=null)info.setVisibility(8);
        for(String id:new String[]{"prevbutton","nextbutton"}){
            View v=find(a,id);if(v!=null)v.setVisibility(8);
        }
        View full=find(a,"fullscbutton");
        if(full!=null){
            full.setVisibility(0);
            full.setOnClickListener(v->{try{normalPlayer(a);}catch(Exception e){log(e);}});
            PressFeedback.apply(full);
        }
        FrameLayout content=(FrameLayout)a.findViewById(0x1020002);
        LinearLayout bar=new LinearLayout(a);bar.setGravity(16);s.bar=bar;
        ImageButton prev=icon(a,"prev","前のショート");
        ((View)prev).setOnClickListener(v->step(a,s,-1));
        PressFeedback.apply(prev);
        bar.addView(prev,new LinearLayout.LayoutParams(0,-1,1f));
        FrameLayout cell=new FrameLayout(a);
        TextView number=new TextView(a);number.setGravity(17);number.setTextSize(14f);
        ((View)number).setContentDescription("ショート動画一覧");
        number.setTextColor(color(a,0x1010036,-1));s.number=number;
        cell.addView(number,new FrameLayout.LayoutParams(-1,-1));
        bar.addView(cell,new LinearLayout.LayoutParams(0,-1,1f));
        ProgressBar progress=NicoRepoProgress285.optional(a,ThemeChoice.accent(a));
        if(progress==null){progress=new ProgressBar(a);tint(a,progress);}
        s.progress=progress;((View)progress).setVisibility(s.busy?0:8);
        cell.addView(progress,new FrameLayout.LayoutParams(dp(a,18),dp(a,18),0x800035));
        ImageButton home=icon(a,"home","ショートのホーム");
        ((View)home).setOnClickListener(v->a.finish());PressFeedback.apply(home);
        bar.addView(home,new LinearLayout.LayoutParams(0,-1,1f));
        ImageButton details=icon(a,"info","動画情報");
        ((View)details).setOnClickListener(v->VideoDetails.shortDetails(a));PressFeedback.apply(details);
        bar.addView(details,new LinearLayout.LayoutParams(0,-1,1f));
        ImageButton next=icon(a,"next","次のショート");
        ((View)next).setOnClickListener(v->step(a,s,1));PressFeedback.apply(next);
        bar.addView(next,new LinearLayout.LayoutParams(0,-1,1f));
        ((View)number).setOnClickListener(v->showList(a,s));PressFeedback.apply(number);
        ((View)number).setClickable(true);((View)bar).setVisibility(8);
        View status=find(a,"statuslay");if(status!=null)status.setVisibility(4);
        s.controlsListener=()->{
        View fullscreenControl=find(a,"fullscbutton");
        if(fullscreenControl!=null){fullscreenControl.setOnClickListener(v->normalPlayer(a));PressFeedback.apply(fullscreenControl);}
        View controller=find(a,"controller");
        int visibility=(PlayerControlsDock.enabled(a)||s.controlsTapped)&&controller!=null&&controller.isShown()?0:8;
        if(((View)bar).getVisibility()!=visibility)((View)bar).setVisibility(visibility);
        float alpha=controller==null?1f:controller.getAlpha();
        if(bar.getAlpha()!=alpha)((View)bar).setAlpha(alpha);
        restoreLayout(a);Review181.shortControls(a,visibility,alpha);ShortsPlayer276.frame(a);return true;
        };
        content.getViewTreeObserver().addOnPreDrawListener(s.controlsListener);
        FrameLayout.LayoutParams lp=new FrameLayout.LayoutParams(-1,dp(a,64),80);
        Review181.shortOverlay(a);
        lp.setMargins(dp(a,12),0,dp(a,12),dp(a,8));content.addView(bar,lp);
        ShortsPlayer276.install(a,bar);update(s);
        s.listener=()->{
        if(s.normalPresentation||s.dead)return;
        fillVideo(a);liftController(a);
        ViewGroup.LayoutParams currentLayout=video.getLayoutParams();
        if(currentLayout!=null&&(currentLayout.width!=-1||currentLayout.height!=-1)){
            currentLayout.width=-1;currentLayout.height=-1;video.setLayoutParams(currentLayout);
        }
        View currentInfo=find(a,"info");if(currentInfo!=null&&currentInfo.getVisibility()!=8)currentInfo.setVisibility(8);
        View loading=find(a,"videopro");if(loading instanceof ProgressBar)tint(a,(ProgressBar)loading);
        };
        content.getViewTreeObserver().addOnGlobalLayoutListener(s.listener);s.listener.onGlobalLayout();
    }

    // Current playback path projections. Existing runtime bodies and hooks are retained.

    static void launch(Activity a,State s,int index){
        if(s.dead||s.launching||index<0||index>=s.feed.items.size())return;
        s.launching=true;
        int direction=index-s.index;
        s.index=index;
        if(!s.home)s.busy=true;
        Intent i=player(a,s.feed.items.get(index).id)
            .putExtra("nicoid_re_shorts",true).putExtra("nicoid_re_shorts_session",s.feed.key)
            .putExtra("nicoid_re_shorts_index",index).putExtra("title",s.feed.items.get(index).title);
        a.startActivity(i);
        if(!s.home){a.finish();slideShort(a,direction);return;}
        a.overridePendingTransition(0,0);
    }
    private static void launchFrom(Activity a,Feed f,int index){
        Intent i=player(a,f.items.get(index).id)
            .putExtra("nicoid_re_shorts",true).putExtra("nicoid_re_shorts_session",f.key)
            .putExtra("nicoid_re_shorts_index",index).putExtra("title",f.items.get(index).title);
        a.startActivity(i);a.overridePendingTransition(0,0);
    }
    public static boolean openVideos(Activity a,String[] ids,String[] titles,String[] thumbnails,int selected){
        return openVideos(a,ids,titles,thumbnails,selected,false,false);
    }
    public static boolean openVideos(Activity a,String[] ids,String[] titles,String[] thumbnails,int selected,boolean continuous,boolean shuffle){
        if(ids==null||ids.length==0||selected<0||selected>=ids.length)return false;
        Feed f=new Feed((Feed)null);f.fixed=true;
        for(int n=0;n<ids.length;n++){
            String id=ids[n];
            if(id==null||!id.matches("ss[0-9]+"))continue;
            String title=titles!=null&&n<titles.length&&titles[n]!=null?titles[n]:id;
            String thumbnail=thumbnails!=null&&n<thumbnails.length?thumbnails[n]:"";
            f.items.add(new Item(id,title,thumbnail));
        }
        int index=-1;String selectedId=ids[selected];
        for(int n=0,valid=0;n<ids.length&&valid<f.items.size();n++){
            if(ids[n]!=null&&ids[n].matches("ss[0-9]+")){
                if(n==selected){index=valid;break;}
                valid++;
            }
        }
        if(f.items.isEmpty()||index<0||selectedId==null)return false;
        f.continuous=continuous;
        if(shuffle){
            java.util.Collections.shuffle(f.items);
            for(int n=0;n<f.items.size();n++){
                if(f.items.get(n).id.equals(selectedId)){index=n;break;}
            }
        }
        remember(f);launchFrom(a,f,index);return true;
    }
    public static void normalPlayer(Activity a){
        State s=STATES.get(a);if(s!=null)PlaybackPresentation.normalShort(a,s);
    }
    private static void step(Activity a,State s,int direction){
        if(s.busy||s.dead||a.isFinishing())return;
        int n=s.index+direction;
        if(n<0){FeedbackHud219.makeText(a,"最初の動画です",0).show();return;}
        if(n>=s.feed.items.size()){
            if(s.feed.fixed){FeedbackHud219.makeText(a,"最後の動画です",0).show();return;}
            extend(a,s,s.feed.items.get(s.index).id,true);return;
        }
        launch(a,s,n);
    }
    public static boolean completed(Object event){
        try{
            Activity a=(Activity)Review181.field(event,"A1");
            State s=STATES.get(a);
            if(s==null||s.dead||s.busy||s.feed==null||!s.feed.continuous||s.index+1>=s.feed.items.size())return false;
            step(a,s,1);return true;
        }catch(Exception error){return false;}
    }
    private static void fillVideo(Activity a){
        for(String name:new String[]{"videoLayout","video","video_view"}){
            View v=find(a,name);if(v==null)continue;
            if("videoLayout".equals(name))try{
                Class.forName("e.e.a.CommentVisuals").getMethod("fullViewport",View.class).invoke(null,v);
            }catch(Exception error){log(error);}
            ViewGroup.LayoutParams lp=v.getLayoutParams();
            if(lp!=null&&(lp.width!=-1||lp.height!=-1)){
                lp.width=-1;lp.height=-1;v.setLayoutParams(lp);
            }
        }
    }
    @SuppressWarnings({"rawtypes","unchecked"})
    public static void restoreLayout(Activity a){
        State s=STATES.get(a);
        if(s==null||s.home||s.dead||!active(a))return;
        boolean changed=false;
        for(String name:new String[]{"info","tabinfo"}){
            View v=find(a,name);
            if(v!=null&&v.getVisibility()!=View.GONE){v.setVisibility(View.GONE);changed=true;}
        }
        View layout=find(a,"videoLayout");
        if(layout!=null&&layout.getLayoutParams()!=null&&
            (layout.getLayoutParams().width!=-1||layout.getLayoutParams().height!=-1)){
            layout.getLayoutParams().width=-1;layout.getLayoutParams().height=-1;
            layout.requestLayout();changed=true;
        }
        if(changed){
            fillVideo(a);liftController(a);
            View picture=find(a,"video_view");
            if(picture!=null)try{
                java.lang.reflect.Method measure=picture.getClass().getMethod("setMeasureBasedOnAspectRatioEnabled",boolean.class);
                Object[] args=new Object[1];args[0]=Boolean.valueOf(false);measure.invoke(picture,args);
                Class<?> type=Class.forName("com.devbrackets.android.exomedia.core.video.scale.ScaleType");
                Object fit=Enum.valueOf((Class<? extends Enum>)type,"FIT_CENTER");
                picture.getClass().getMethod("setScaleType",type).invoke(picture,fit);
            }catch(Exception error){log(error);}
        }
    }
    public static boolean touch(Activity a,MotionEvent e){
        boolean presentation=PlaybackPresentation.touch(a,e);
        if(presentation)return presentation;
        State s=STATES.get(a);
        if(s==null||s.video==null||s.dead)return false;
        if(s.normalPresentation)return false;
        int action=e.getActionMasked();
        if(action==MotionEvent.ACTION_DOWN){
            s.x=e.getRawX();s.y=e.getRawY();s.downTime=e.getDownTime();s.dragging=false;
            s.blocked=s.busy||interactive(a.getWindow().getDecorView(),s.x,s.y)
              ||e.getY()<dp(a,24)||e.getY()>a.getWindow().getDecorView().getHeight()-dp(a,24);
            return false;
        }
        if(e.getPointerCount()>1||action==MotionEvent.ACTION_POINTER_DOWN){
            boolean dragging=s.dragging;
            if(dragging)resetShortPreview(s);
            s.blocked=true;return dragging;
        }
        if(action==MotionEvent.ACTION_CANCEL){
            boolean consumed=s.dragging;
            if(!s.cancelling){resetShortPreview(s);s.dragging=false;s.blocked=true;}
            return consumed;
        }
        if(action==MotionEvent.ACTION_UP&&!s.dragging&&!s.busy&&Math.abs(e.getRawX()-s.x)<dp(a,16)&&Math.abs(e.getRawY()-s.y)<dp(a,16))s.controlsTapped=true;
        if(s.blocked||e.getDownTime()!=s.downTime){
            boolean dragging=s.dragging;
            if(action==MotionEvent.ACTION_UP)s.dragging=false;
            return dragging;
        }
        float dx=e.getRawX()-s.x,dy=e.getRawY()-s.y,density=a.getResources().getDisplayMetrics().density;
        float threshold=14f;
        if(action==MotionEvent.ACTION_UP)threshold=e.getEventTime()-s.downTime<=220?26f:44f;
        int direction=ShortsRules.direction(dx,dy,density,threshold);
        if((action==MotionEvent.ACTION_MOVE||action==MotionEvent.ACTION_UP)&&direction!=0&&!s.dragging){
            s.dragging=true;s.video.animate().cancel();
            MotionEvent cancel=MotionEvent.obtain(e);cancel.setAction(MotionEvent.ACTION_CANCEL);
            s.cancelling=true;
            try{a.getWindow().getDecorView().dispatchTouchEvent(cancel);}
            finally{s.cancelling=false;cancel.recycle();}
        }
        if(action==MotionEvent.ACTION_UP){
            if(s.dragging||direction!=0){
                s.dragging=false;
                if(direction!=0){step(a,s,direction);if(!s.launching)resetShortPreview(s);}
                else resetShortPreview(s);
                return true;
            }
        }else if(action==MotionEvent.ACTION_MOVE&&s.dragging){moveShortPreview(s,dy);return true;}
        return s.dragging;
    }
    // Current stable request semantics. Read-only boundary, account snapshot,
    // cancel/release, parser limits, and legacy response callback are preserved.
    private static void request(State s,String id,Result result){
        final String sessionCookie=cookie();s.requestAccount=sessionCookie;
        NetworkTask task=new NetworkTask();s.request=task;
        task.start(REQUESTS,()->{
            NetworkTask activeTask=task;
            ArrayList<Item> items=new ArrayList<>();Exception error=null;HttpURLConnection c=null;
            JSONArray completedRows=null;boolean parsed=false;
            try{
                String url="https://nvapi.nicovideo.jp/v1/playlist/recipe-id?recipeId=video_short_watch_recommendation&recipeVersion=1&site=nicovideo";
                if(id!=null)url+= "&videoId="+Uri.encode(id)+"&currentVideoId="+Uri.encode(id);
                c=(HttpURLConnection)nicoid.network238.ReadOnlyConnection239.openShortsGet(new URL(url),sessionCookie);
                if(!activeTask.bind(c))return;
                c.setConnectTimeout(8000);c.setReadTimeout(8000);((java.net.URLConnection)c).setUseCaches(false);
                c.setRequestProperty("X-Frontend-Id","6");c.setRequestProperty("X-Frontend-Version","0");
                c.setRequestProperty("Accept","application/json");c.setRequestProperty("Origin","https://www.nicovideo.jp");
                if(!sessionCookie.isEmpty())c.setRequestProperty("Cookie",sessionCookie);
                StringBuilder text=new StringBuilder();
                try(BufferedReader reader=new BufferedReader(new InputStreamReader(c.getInputStream(),"UTF-8"))){
                    String line;
                    while((line=reader.readLine())!=null){
                        if(activeTask.cancelled())return;
                        text.append(line);if(text.length()>2000000)throw new IllegalStateException("Oversized feed");
                    }
                }
                JSONObject json=new JSONObject(text.toString());
                if(json.getJSONObject("meta").getInt("status")!=200)throw new IllegalStateException("Feed unavailable");
                JSONArray rows=json.getJSONObject("data").getJSONArray("items");
                for(int n=0;n<rows.length();n++){
                    JSONObject row=rows.optJSONObject(n);if(row==null)continue;
                    String watch=row.optString("watchId");if(!ShortsRules.videoId(watch))continue;
                    JSONObject content=row.optJSONObject("content");
                    String title=content==null?watch:content.optString("title",watch);
                    String channel=ContentFilter.owner(content);if(channel.isEmpty())channel=ContentFilter.owner(row);
                    PaidVideos.remember(content);PaidVideos.remember(row);
                    if(content==null)content=row;
                    Item item=new Item(watch,title,thumbnail(row,content),channel);
                    ShortsHomeUi.readMeta(item,content);ShortsBrowser.date(item,row,content);items.add(item);
                }
                completedRows=rows;parsed=true;
            }catch(Exception e){error=e;if(!activeTask.cancelled())log(e);}
            finally{
                // Current response callback is outside the protected request
                // body and precedes connection release. Only reached on success.
                if(parsed)ShortsBrowser.response(completedRows,items,c);
                if(c!=null){activeTask.release(c);c.disconnect();}
            }
            complete(s,activeTask,result,items,error);
        });
    }
    private static void requestSearch(State s,String query,Result result){
        s.requestAccount=cookie();NetworkTask task=new NetworkTask();s.request=task;
        task.start(REQUESTS,()->{
            NetworkTask activeTask=task;
            ArrayList<Item> items=new ArrayList<>();Exception error=null;HttpURLConnection c=null;
            try{
                Uri uri=Uri.parse("https://nvapi.nicovideo.jp/v2/search/video").buildUpon()
                    .appendQueryParameter("keyword",query).appendQueryParameter("selectContentType","short")
                    .appendQueryParameter("sortKey","hot").appendQueryParameter("sortOrder","none")
                    .appendQueryParameter("pageSize","50").appendQueryParameter("page","1").build();
                URL target=new URL(uri.toString());String sessionCookie=cookie();
                c=(HttpURLConnection)nicoid.network238.ReadOnlyConnection239.openShortsGet(target,sessionCookie);
                if(!activeTask.bind(c))return;
                c.setConnectTimeout(8000);c.setReadTimeout(10000);
                c.setRequestProperty("Accept","application/json");c.setRequestProperty("User-Agent","nicoid Re");
                c.setRequestProperty("X-Frontend-Id","6");c.setRequestProperty("X-Frontend-Version","0");
                c.setRequestProperty("Origin","https://www.nicovideo.jp");
                if(!sessionCookie.isEmpty())c.setRequestProperty("Cookie",sessionCookie);
                StringBuilder body=new StringBuilder();
                try(BufferedReader reader=new BufferedReader(new InputStreamReader(c.getInputStream(),"UTF-8"))){
                    String line;
                    while((line=reader.readLine())!=null){
                        if(activeTask.cancelled())return;
                        body.append(line);if(body.length()>2000000)throw new IllegalStateException("Oversized search response");
                    }
                }
                JSONObject json=new JSONObject(body.toString());
                if(json.getJSONObject("meta").getInt("status")!=200)throw new IllegalStateException("Search unavailable");
                JSONArray rows=json.getJSONObject("data").getJSONArray("items");
                for(int n=0;n<rows.length();n++){
                    JSONObject row=rows.getJSONObject(n);String id=row.optString("id",row.optString("watchId",""));
                    if(!ShortsRules.videoId(id))continue;
                    Item item=new Item(id,row.optString("title",id),thumbnail(row,row),ContentFilter.owner(row));
                    ShortsHomeUi.readMeta(item,row);ShortsBrowser.date(item,row,row);items.add(item);
                }
            }catch(Exception e){error=e;if(!activeTask.cancelled())log(e);}
            finally{if(c!=null){activeTask.release(c);c.disconnect();}}
            complete(s,activeTask,result,items,error);
        });
    }
    // Historical generated card-selection adapter; retained only for source proof.
    private static View.OnClickListener launchClick(Activity a,State s,int index){return v->launch(a,s,index);}
}
