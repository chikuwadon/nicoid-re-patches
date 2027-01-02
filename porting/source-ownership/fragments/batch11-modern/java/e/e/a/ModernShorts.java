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

/** Current ModernShorts source projection. Only explicitly proved methods are authoritative.
 * Nested data layouts and unproved collaborators are compile-only ABI. Never a runtime DEX donor.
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
    // Existing ABI collaborators, verified separately or retained unchanged.
    private static SharedPreferences prefs(Context c){throw new AssertionError();}
    private static int dp(Context c,int n){throw new AssertionError();}
    private static int color(Context c,int attr,int fallback){throw new AssertionError();}
    private static void register(Context c){throw new AssertionError();}
    private static void removeMovedMenuRows(ArrayList<?> rows){throw new AssertionError();}
    private static void addMenuRow(ArrayList<?> rows,boolean header,String title,String desc,Intent intent,int kind){throw new AssertionError();}
    private static boolean hasTitle(Object row,String title){throw new AssertionError();}
    private static void step(Activity a,State s,int offset){throw new AssertionError();}
    private static boolean isRefreshing(View v){throw new AssertionError();}
    private static void setRefreshing(View v,boolean b){throw new AssertionError();}
    private static void log(Exception e){throw new AssertionError();}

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
    private static Runnable homeRedraw(State s,Activity a,Home h){
        return ()->{
            State state=s;
            if(scopeHome277(a,state,h)){loadFeed(a,state,h,false);return;}
            if(!state.feed.items.isEmpty())renderHome(a,state,h);
            fillInitialHome(a,state,h);
        };
    }
    private static View.OnClickListener searchClick(Home h,Activity a,State s){
        return v->{if(((Object)h.query.getText()).toString().trim().isEmpty()) loadFeed(a,s,h,false);
            else search(a,s,h);};
    }
    private static TextView.OnEditorActionListener editorAction(Activity a,State s,Home h){
        return (v,action,event)->{if(action==3||action==2){search(a,s,h);return true;}return false;};
    }
    static int append(Context c,Feed f,ArrayList<Item> items){throw new AssertionError();}
    static void launch(Activity a,State s,int index){throw new AssertionError();}
    private static void request(State s,String anchor,Result result){throw new AssertionError();}
    private static void requestSearch(State s,String query,Result result){throw new AssertionError();}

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
    private static View.OnClickListener refreshClick(AlertDialog dialog,Activity a,State s){
        return v->{dialog.dismiss();extend(a,s,s.feed.items.get(s.index).id,false);};
    }
    private static Preference.OnPreferenceClickListener unlockClick(long[] last,int[] count,PreferenceActivity a){
        return pref->{
            long now=SystemClock.uptimeMillis();if(now-last[0]>5000)count[0]=0;last[0]=now;
            if(++count[0]==8){count[0]=0;GameLauncher219.unlock(a);}return true;
        };
    }
    private static Preference.OnPreferenceClickListener debugClick(PreferenceActivity a){
        return pref->{
            try{Class.forName("e.e.a.ModernDebug").getMethod("share",Context.class).invoke(null,a);}
            catch(Exception error){log(error);}return true;
        };
    }
}
