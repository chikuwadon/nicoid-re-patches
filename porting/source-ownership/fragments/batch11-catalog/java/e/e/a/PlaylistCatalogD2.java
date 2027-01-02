package e.e.a;

import android.content.Context;
import android.graphics.Canvas;
import android.view.View;
import android.view.KeyEvent;
import android.text.Editable;
import android.text.TextWatcher;
import android.widget.LinearLayout;
import java.util.HashMap;
import java.util.WeakHashMap;
import java.util.LinkedHashMap;
import org.json.JSONArray;
import android.widget.EditText;
import android.widget.ImageButton;
import android.widget.Spinner;
import android.widget.SpinnerAdapter;
import android.widget.AdapterView;
import android.widget.FrameLayout;
import android.text.TextUtils;
import android.view.ViewGroup;
import android.widget.ArrayAdapter;
import android.widget.ImageView;
import android.widget.TextView;

/** Current complete PlaylistCatalogD2 Java source; approved runtime definitions preserved. */
final class PlaylistCatalogD2 {
    static final WeakHashMap<LocalPlaylists.Page,LinkedHashMap<String,String>> SAVED=new WeakHashMap<>();
    final Context c;
    final TextView catalogCount, empty, folderSection, listSection, total;
    final EditText query;
    final ImageButton select;
    final LinearLayout searchBox;
    final Tail tail;
    final CatalogReorder98 host;
    final String scope;

    PlaylistCatalogD2(final CatalogReorder98 h) {
        host = h;
        c = h.page.a;
        scope = h.page.group == null ? "#root" : new StringBuilder("group:").append(h.page.group).toString();
        int panel = PlaylistVisualD2.panel(c);
        LinearLayout root = h.page.root;
        int at = root.indexOfChild(h.head);
        searchBox = new LinearLayout(c);
        searchBox.setGravity(16);
        searchBox.setPaddingRelative(PlaylistVisualD2.dp(c,12),0,PlaylistVisualD2.dp(c,8),0);
        searchBox.setBackground(PlaylistVisualD2.shape(c,panel,24));
        LinearLayout.LayoutParams boxParams = new LinearLayout.LayoutParams(-1,-2);
        boxParams.setMargins(PlaylistVisualD2.dp(c,12),PlaylistVisualD2.dp(c,3),PlaylistVisualD2.dp(c,12),0);
        searchBox.setFocusableInTouchMode(true);
        ImageView icon = new ImageView(c);
        icon.setImageDrawable(new PlaylistVisualD2.Glyph(c,0,PlaylistVisualD2.accent(c,panel),20));
        icon.setImportantForAccessibility(2);
        searchBox.addView(icon,new LinearLayout.LayoutParams(PlaylistVisualD2.dp(c,26),PlaylistVisualD2.dp(c,24)));
        query = new EditText(c);
        query.setTag("nicoid-managed-input");
        query.setBackgroundColor(0);
        query.setTextColor(PlaylistVisualD2.ink(panel));
        query.setHintTextColor(PlaylistVisualD2.legible(PlaylistVisualD2.mix(PlaylistVisualD2.ink(panel),panel,30),panel));
        query.setTextSize(15f);
        query.setSingleLine(true);
        query.setInputType(1);
        query.setImeOptions(0x10000003);
        query.setPaddingRelative(PlaylistVisualD2.dp(c,6),PlaylistVisualD2.dp(c,3),0,PlaylistVisualD2.dp(c,3));
        query.setMinHeight(PlaylistVisualD2.dp(c,48));
        query.setHint(tr(c,"プレイリストを検索","Search playlists","搜尋播放清單"));
        String history = saved(h.page,scope);
        if (!history.isEmpty()) {
            query.setText(history);
            query.setSelection(query.length());
        }
        searchBox.addView(query,new LinearLayout.LayoutParams(0,-2,1f));
        root.addView(searchBox,at < 0 ? 0 : at,boxParams);
        total = new TextView(c);
        total.setTextSize(13f);
        total.setTextColor(PlaylistVisualD2.legible(PlaylistVisualD2.mix(PlaylistVisualD2.ink(PlaylistVisualD2.surface(c)),PlaylistVisualD2.surface(c),25),PlaylistVisualD2.surface(c)));
        total.setSingleLine(false);
        total.setPaddingRelative(PlaylistVisualD2.dp(c,4),0,PlaylistVisualD2.dp(c,4),0);
        h.head.addView(total,0,new LinearLayout.LayoutParams(-2,-2));
        h.head.setPaddingRelative(PlaylistVisualD2.dp(c,12),0,PlaylistVisualD2.dp(c,8),0);
        h.head.setMinimumHeight(PlaylistVisualD2.dp(c,48));
        h.sort.setMinimumHeight(PlaylistVisualD2.dp(c,48));
        h.mode.setLayoutParams(new LinearLayout.LayoutParams(PlaylistVisualD2.dp(c,48),PlaylistVisualD2.dp(c,48)));
        h.mode.setBackground(PlaylistVisualD2.ripple(c,0,16));
        ImageButton modeButton = h.mode;
        modeButton.setImageDrawable(new PlaylistVisualD2.Glyph(c,12,PlaylistVisualD2.accent(c,PlaylistVisualD2.surface(c)),21));
        ControlChrome270.bindImage(modeButton,0x24);
        select = new ImageButton(c);
        select.setContentDescription(tr(c,"複数選択","Select playlists","多選"));
        ImageButton selectButton=select;
        selectButton.setImageDrawable(new PlaylistVisualD2.Glyph(c,3,PlaylistVisualD2.accent(c,PlaylistVisualD2.surface(c)),21));
        ControlChrome270.bindImage(selectButton,0x26);
        select.setScaleType(ImageView.ScaleType.CENTER);
        select.setBackground(PlaylistVisualD2.ripple(c,0,16));
        h.head.addView(select,h.head.indexOfChild(h.mode),new LinearLayout.LayoutParams(PlaylistVisualD2.dp(c,48),PlaylistVisualD2.dp(c,48)));
        select.setOnClickListener(new View.OnClickListener() {
            public void onClick(View v) {
                if (normal(h)) h.toggleSelection();
            }
        });
        tools(h);
        tail = new Tail(h);
        folderSection=section(tr(c,"フォルダー","Folders","資料夾"));
        listSection=section(tr(c,"プレイリスト","Playlists","播放清單"));
        HashMap<String,Entry> table=index(h.snapshot.videos,ContentFilter.rules(c));
        for (View v : h.original) {
            CatalogReorder98.Item k=CatalogReorder98.item(v);
            if(k!=null)row(v,k,table);
        }
        empty = new TextView(c);
        empty.setTextSize(14f);
        empty.setTextColor(PlaylistVisualD2.ink(PlaylistVisualD2.surface(c)));
        empty.setGravity(17);
        empty.setPadding(0,PlaylistVisualD2.dp(c,18),0,PlaylistVisualD2.dp(c,18));
        empty.setAccessibilityLiveRegion(1);
        catalogCount = new TextView(c);
        query.addTextChangedListener(new TextWatcher() {
            public void afterTextChanged(Editable editable) {}
            public void beforeTextChanged(CharSequence text, int start, int count, int after) {}
            public void onTextChanged(CharSequence text, int start, int before, int count) {
                remember(h.page, scope, ((Object)text).toString());
                apply(true);
            }
        });
        query.setOnEditorActionListener(new TextView.OnEditorActionListener() {
            public boolean onEditorAction(TextView v, int action, KeyEvent event) {
                if (action != 3) return false;
                hideIme();
                return true;
            }
        });
        apply(false);
    }

    void row(View view, final CatalogReorder98.Item k, HashMap<String,Entry> table) {
        final LinearLayout r=(LinearLayout)CatalogReorder98.row(view);
        if(r.getChildCount()!=3 || !(r.getChildAt(1) instanceof LinearLayout))return;
        boolean list=k.kind==2||k.kind==0;
        Entry item=list?table.get(k.id):null;
        if(item!=null){int ignored=item.count;}
        int panel=PlaylistVisualD2.panel(c);
        PlaylistVisualD2.accent(c,panel);
        int surface=PlaylistVisualD2.surface(c);
        r.setGravity(16);
        r.setMinimumHeight(PlaylistVisualD2.dp(c,54));
        r.setPaddingRelative(PlaylistVisualD2.dp(c,1),PlaylistVisualD2.dp(c,3),0,PlaylistVisualD2.dp(c,3));
        r.setBackground(PlaylistVisualD2.ripple(c,0,12));
        int width=c.getResources().getConfiguration().screenWidthDp;
        int w=width>0&&width<355?64:80;
        int h=w*9/16;
        r.removeViewAt(0);
        FrameLayout frame=new FrameLayout(c);
        frame.setImportantForAccessibility(4);
        int size=PlaylistVisualD2.dp(c,Math.min(h,36));
        ImageView glyph=new ImageView(c);
        glyph.setScaleType(ImageView.ScaleType.CENTER);
        if(!list)panel=PlaylistVisualD2.mix(panel,UiDialogs.accent(c),12);
        glyph.setBackground(PlaylistVisualD2.shape(c,panel,10));
        glyph.setImageDrawable(new PlaylistVisualD2.Glyph(c,list?9:10,PlaylistVisualD2.accent(c,panel),22));
        frame.addView(glyph,new FrameLayout.LayoutParams(size,size,17));
        if(item!=null&&!item.cover.isEmpty()){
            Cover cover=new Cover(c,item.cover);
            cover.setBackground(PlaylistVisualD2.shape(c,0,7));
            cover.setClipToOutline(true);
            frame.addView(cover,new FrameLayout.LayoutParams(-1,-1));
        }
        r.addView(frame,0,new LinearLayout.LayoutParams(PlaylistVisualD2.dp(c,w),PlaylistVisualD2.dp(c,h)));
        if(view instanceof LinearLayout&&((LinearLayout)view).getChildCount()==2){
            View rule=((LinearLayout)view).getChildAt(1);
            rule.setBackgroundColor(PlaylistVisualD2.mix(surface,PlaylistVisualD2.ink(surface),9));
            rule.setAlpha(1f);
            LinearLayout.LayoutParams p=new LinearLayout.LayoutParams(-1,1);
            p.setMarginStart(PlaylistVisualD2.dp(c,w+9));
            rule.setLayoutParams(p);
        }
        LinearLayout texts=(LinearLayout)r.getChildAt(1);
        texts.setPaddingRelative(PlaylistVisualD2.dp(c,8),0,PlaylistVisualD2.dp(c,3),0);
        if(texts.getChildCount()>1&&texts.getChildAt(0) instanceof TextView&&texts.getChildAt(1) instanceof TextView){
            TextView title=(TextView)texts.getChildAt(0);
            TextView meta=(TextView)texts.getChildAt(1);
            title.setSingleLine(false);
            title.setMaxLines(2);
            title.setEllipsize(TextUtils.TruncateAt.END);
            title.setTextSize(16f);
            title.setTextColor(PlaylistVisualD2.ink(surface));
            meta.setSingleLine(false);
            meta.setMaxLines(Integer.MAX_VALUE);
            meta.setEllipsize(null);
            meta.setTextSize(12f);
            meta.setAlpha(1f);
            meta.setTextColor(PlaylistVisualD2.legible(PlaylistVisualD2.mix(PlaylistVisualD2.ink(surface),surface,26),surface));
        }
        r.removeViewAt(2);
        LinearLayout end=new LinearLayout(c);
        end.setTag("nicoid-catalog-end-D2");
        end.setGravity(16);
        if(item!=null&&item.playable){
            ImageButton play=new ImageButton(c);
            play.setImageDrawable(new PlaylistVisualD2.Glyph(c,1,PlaylistVisualD2.accent(c,surface),21));
            ControlChrome270.bindImage(play,0x1c);
            play.setBackground(PlaylistVisualD2.ripple(c,0,16));
            play.setPadding(0,0,0,0);
            play.setScaleType(ImageView.ScaleType.CENTER);
            play.setContentDescription(tr(c,"再生: ","Play: ","播放：")+k.name);
            play.setOnClickListener(new View.OnClickListener() {
            public void onClick(View v) {
                if (normal(host) && host.page.catalog98 == host && r.performClick()
                        && k.id.equals(host.page.folder)) {
                    PlaylistModesD5.playCatalog(host.page);
                }
            }
        });
            end.addView(play,new LinearLayout.LayoutParams(PlaylistVisualD2.dp(c,48),PlaylistVisualD2.dp(c,48)));
        }
        r.addView(end,new LinearLayout.LayoutParams(-2,-2));
    }

    static boolean normal(CatalogReorder98 h) { return CatalogOrder276.normal(h); }
    static void remember(LocalPlaylists.Page p, String scope, String text) { PlaylistRouteD5.remember(p,scope,text); }
    static String saved(LocalPlaylists.Page p,String scope){return PlaylistRouteD5.saved(p,scope);}
    static void install(CatalogReorder98 h){h.d2=new PlaylistCatalogD2(h);}
    static String breakdown(Context c,boolean group,boolean filtered,int lists,int folders){return ListLayout279.breakdown(c,group,filtered,lists,folders);}
    static void catalogSelection(CatalogReorder98 h){SelectionLogic280.catalogSelection(h);}
    static void mode(CatalogReorder98 h){SelectionLogic280.mode(h);}
    static void detach(View v){ListLayout279.detach(v);}
    static String fold(String text){return CatalogLogic275.fold(text);}
    static String normalize(String text){return CatalogLogic275.normalize(text);}
    static boolean match(String a,String b){return CatalogLogic275.match(a,b);}
    static HashMap<String,Entry> index(JSONArray data,ContentFilter.Rules rules){return CatalogData281.index(data,rules);}
    static String tr(Context c,String ja,String en,String zh){return LocalPlaylists.tr(c,ja,en,zh);}
    void hideIme(){ListLayout279.hideIme(this);}
    void place(View child,View anchor){ListLayout279.place(this,child,anchor);}
    TextView section(String title){return ListLayout279.section(this,title);}
    void updateSelection(){SelectionLogic280.updateSelection(this);}
    static void startBar(CatalogReorder98 h){
        if(h.selectionBar!=null&&h.d2!=null){
            PlaylistVisualD2.bar(h.selectionBar,true);
            TextView count=h.d2.catalogCount;
            PlaylistVisualD2.count(count);
            if(count.getParent()==null) PlaylistVisualD2.mount(h.page.root,count,h.selectionBar);
        }
    }
    void apply(boolean flag) {
        boolean plain=normal(host);
        if(!plain && query.hasFocus()) hideIme();
        if(host.selecting)host.head.setVisibility(View.GONE);else host.head.setVisibility(View.VISIBLE);
        searchBox.setVisibility(plain?View.VISIBLE:View.GONE);
        select.setVisibility(plain?View.VISIBLE:View.GONE);
        total.setVisibility(plain?View.VISIBLE:View.GONE);
        String q=plain?fold(query.getText().toString()):"";
        int folders=0, lists=0;
        for(View v:host.shown){
            CatalogReorder98.Item item=CatalogReorder98.item(v);
            if(item==null)continue;
            boolean match=match(item.name,q);
            v.setVisibility(match?View.VISIBLE:View.GONE);
            View end=v.findViewWithTag("nicoid-catalog-end-D2");
            if(end!=null)end.setVisibility(plain?View.VISIBLE:View.GONE);
            if(match){
                if(item.kind==0||item.kind==2)lists++;else folders++;
            }
        }
        String summary=breakdown(c,host.page.group==null||folders>0,!q.isEmpty(),folders,lists);
        total.setText(summary);
        total.setContentDescription(summary);
        if(plain && lists+folders==0){
            empty.setText(q.isEmpty()?tr(c,"プレイリストはありません","No playlists yet","沒有播放清單"):tr(c,"一致する項目はありません","No matching items","沒有符合的項目"));
            if(empty.getParent()==null)host.rows.addView(empty);
        }else if(empty.getParent()==host.rows)host.rows.removeView(empty);
        sections(plain&&q.isEmpty()&&host.order==0,lists,folders);
        rules();
        tail.update();
        if(flag)host.scroll.scrollTo(0,0);
    }
    void rules(){
        LinearLayout rows=host.rows;
        boolean following=false;
        for(int i=rows.getChildCount()-1;i>=0;i--){
            View v=rows.getChildAt(i);
            if(v.getVisibility()==View.GONE)continue;
            if(v==folderSection||v==listSection){following=false;continue;}
            if(v instanceof LinearLayout&&v.getTag() instanceof CatalogReorder98.Item){
                LinearLayout line=(LinearLayout)v;
                if(line.getChildCount()==2){
                    View rule=line.getChildAt(1);
                    if(rule!=null&&rule.getClass()==View.class){
                        int vis=following?View.VISIBLE:View.INVISIBLE;
                        if(rule.getVisibility()!=vis)rule.setVisibility(vis);
                    }
                }
                following=true;
            }
        }
    }
    void sections(boolean enabled,int lists,int folders){
        View firstList=null,firstFolder=null;
        if(enabled&&lists>0&&folders>0){
            for(View v:host.shown){
                CatalogReorder98.Item item=CatalogReorder98.item(v);
                if(item==null)continue;
                boolean isList=item.kind==0||item.kind==2;
                if(isList){if(firstList==null)firstList=v;}
                else {if(firstList!=null){firstFolder=null; break;} if(firstFolder==null)firstFolder=v;}
            }
        }
        if(firstFolder!=null&&firstList!=null){place(folderSection,firstFolder);place(listSection,firstList);}
        else{detach(folderSection);detach(listSection);}
    }
    void tools(CatalogReorder98 h){
        Spinner sort=h.sort;
        SpinnerAdapter adapter=sort.getAdapter();
        int count=adapter.getCount();
        String[] values=new String[count];
        for(int i=0;i<count;i++)values[i]=String.valueOf(adapter.getItem(i));
        AdapterView.OnItemSelectedListener listener=sort.getOnItemSelectedListener();
        int order=h.order;
        sort.setOnItemSelectedListener(null);
        sort.setAdapter(new Labels(c,values));
        sort.setSelection(Math.max(0,order));
        sort.setOnItemSelectedListener(listener);
        sort.setContentDescription(tr(c,"並び順","Sort order","排序方式"));
        h.head.removeAllViews();
        Tools tools=new Tools(c,total,sort,h.status,select,h.mode);
        h.head.addView(tools,new LinearLayout.LayoutParams(-1,-2));
    }

    static class Entry { Entry() {}
        int count;
        String cover = "";
        boolean playable;
    }

    static final class Labels extends ArrayAdapter<String> {
        Labels(Context context, String[] values) {
            super(context, 0x01090008, values);
            setDropDownViewResource(0x01090009);
        }
        @Override
        public View getView(int position, View convertView, ViewGroup parent) {
            TextView text = (TextView) super.getView(position, convertView, parent);
            text.setSingleLine(false);
            text.setHorizontallyScrolling(false);
            text.setMaxLines(Integer.MAX_VALUE);
            text.setEllipsize(null);
            text.setTextSize(15f);
            text.setTextColor(PlaylistVisualD2.ink(PlaylistVisualD2.surface(getContext())));
            text.setGravity(0x00800013);
            return text;
        }
    }

    static final class Cover extends ImageView implements Runnable {
        boolean queued;
        boolean started;
        final String url;
        Cover(Context context, String url) {
            super(context);
            this.url = url;
            setScaleType(ScaleType.CENTER_CROP);
            setWillNotDraw(false);
        }
        @Override protected void onDraw(Canvas canvas) {
            super.onDraw(canvas);
            if (!started && !queued) queued = post(this);
        }
        @Override public void run() {
            queued = false;
            if (!started && isShown() && getWindowToken() != null) {
                started = true;
                ShortImages.load(url, this, null);
            }
        }
        @Override protected void onDetachedFromWindow() {
            if (queued) {
                removeCallbacks(this);
                queued = false;
            }
            super.onDetachedFromWindow();
        }
    }

    static int outside(int a,int b) { return CatalogLogic275.outside(a,b); }
    static int tailPadding(int a,int b,int c,int d,boolean shown) { return CatalogLogic275.tailPadding(a,b,c,d,shown); }

    static final class Tail implements View.OnLayoutChangeListener, View.OnApplyWindowInsetsListener {
        final int baseMargin,gap;
        final CatalogReorder98 h;
        int nav;
        final int[] pos = new int[2];
        Tail(CatalogReorder98 h) {
            this.h = h;
            gap = PlaylistVisualD2.dp(h.page.a, 8);
            View f = h.fab;
            baseMargin = f != null && f.getLayoutParams() instanceof android.widget.FrameLayout.LayoutParams
                    ? ((android.widget.FrameLayout.LayoutParams)f.getLayoutParams()).bottomMargin : 0;
            h.scroll.addOnLayoutChangeListener(this);
            if (f != null) f.addOnLayoutChangeListener(this);
            h.scroll.setOnApplyWindowInsetsListener(this);
            h.scroll.requestApplyInsets();
        }
        @Override public android.view.WindowInsets onApplyWindowInsets(View v, android.view.WindowInsets insets) {
            nav = insets.getSystemWindowInsetBottom();
            update();
            return v.onApplyWindowInsets(insets);
        }
        @Override public void onLayoutChange(View v,int l,int t,int r,int b,int ol,int ot,int or,int ob) { update(); }
        void update() {
            View s = h.scroll;
            if (s.getHeight() <= 0 || s.getWindowToken() == null) return;
            View root = s.getRootView();
            root.getLocationInWindow(pos);
            int bottom = pos[1] + root.getHeight();
            int inset = nav;
            if (android.os.Build.VERSION.SDK_INT >= 23) {
                android.view.WindowInsets wi = s.getRootWindowInsets();
                if (wi != null) inset = wi.getSystemWindowInsetBottom();
            }
            bottom -= inset;
            s.getLocationInWindow(pos);
            int edge = pos[1] + s.getHeight();
            View f = h.fab;
            boolean shown = f != null && f.getVisibility() == View.VISIBLE;
            int top;
            if (shown && f.getParent() instanceof View && f.getLayoutParams() instanceof android.widget.FrameLayout.LayoutParams) {
                View parent = (View)f.getParent();
                parent.getLocationInWindow(pos);
                int pb = pos[1] + parent.getHeight() - parent.getPaddingBottom();
                android.widget.FrameLayout.LayoutParams lp = (android.widget.FrameLayout.LayoutParams)f.getLayoutParams();
                int m = baseMargin + outside(pb,bottom);
                if (lp.bottomMargin != m) { lp.bottomMargin = m; f.setLayoutParams(lp); }
                int height = f.getHeight() > 0 ? f.getHeight() : Math.max(0,lp.height);
                top = pb - m - height;
            } else if (shown) { f.getLocationInWindow(pos); top = pos[1]; }
            else top = edge;
            int padding = tailPadding(edge,bottom,top,gap,shown);
            LinearLayout rows = h.rows;
            if (padding != rows.getPaddingBottom()) rows.setPaddingRelative(rows.getPaddingStart(),rows.getPaddingTop(),rows.getPaddingEnd(),padding);
        }
    }

    static boolean wraps(int a,int b,int c,int d) { return RuntimeLogic274.wraps(a,b,c,d); }

    static final class Tools extends ViewGroup {
        int a,b,n;
        final View count,mode,select,sort,status;
        boolean split;
        final int tap;
        int y1,y2;
        Tools(Context context, View count, View sort, View status, View select, View mode) {
            super(context);
            this.count=count; this.sort=sort; this.status=status; this.select=select; this.mode=mode;
            tap=PlaylistVisualD2.dp(context,48);
            for (View v : new View[]{count,sort,status,select,mode}) addView(v,new LayoutParams(-2,-2));
        }
        int loose(View v,int w) {
            if (v.getVisibility()==GONE) return 0;
            v.measure(MeasureSpec.makeMeasureSpec(w,w==0?0:MeasureSpec.AT_MOST),0);
            return v.getMeasuredWidth();
        }
        void fit(View v,int w) {
            if (v.getVisibility()!=GONE) v.measure(MeasureSpec.makeMeasureSpec(Math.max(0,w),MeasureSpec.EXACTLY),0);
        }
        void button(View v,int w) {
            if (v.getVisibility()!=GONE) v.measure(MeasureSpec.makeMeasureSpec(w,MeasureSpec.EXACTLY),MeasureSpec.makeMeasureSpec(tap,MeasureSpec.EXACTLY));
        }
        int ht(View v) { return v.getVisibility()==GONE?0:v.getMeasuredHeight(); }
        @Override protected void onMeasure(int ws,int hs) {
            int w=MeasureSpec.getSize(ws);
            boolean show=sort.getVisibility()!=GONE;
            a=select.getVisibility()==GONE?0:Math.min(tap,w/2);
            b=mode.getVisibility()==GONE?0:Math.min(tap,w-a);
            n=loose(count,w);
            int sw=loose(sort,0);
            split=show && wraps(w,n,sw,a+b);
            int avail=Math.max(0,w-a-b);
            n=Math.min(n,avail);
            fit(count,n);
            fit(sort,split?w:Math.max(0,avail-n));
            fit(status,avail);
            button(mode,b);
            button(select,a);
            y1=Math.max(tap,Math.max(ht(sort),split?0:Math.max(ht(count),ht(status))));
            y2=split?Math.max(tap,ht(count)):0;
            setMeasuredDimension(resolveSize(w,ws),resolveSize(y1+y2,hs));
        }
        void cell(View v,int x,int y,int height) {
            if(v.getVisibility()==GONE) return;
            int w=v.getMeasuredWidth(), h=v.getMeasuredHeight();
            if(getLayoutDirection()==1) x=getWidth()-x-w;
            y+=(height-h)/2;
            v.layout(x,y,x+w,y+h);
        }
        @Override protected void onLayout(boolean changed,int l,int t,int r,int btm) {
            int w=r-l;
            cell(sort,split?0:n,0,y1);
            int y=split?y1:0, height=split?y2:y1;
            cell(count,0,y,height); cell(status,0,0,y1);
            cell(select,w-a-b,y,height);cell(mode,w-b,y,height);
        }
    }
}
