package e.e.a;

import android.content.Context;
import android.app.Activity;
import android.view.View;
import android.view.MenuItem;
import android.widget.TextView;
import android.widget.Button;
import android.widget.CheckBox;
import android.widget.FrameLayout;
import android.widget.LinearLayout;
import android.graphics.drawable.StateListDrawable;
import android.text.TextUtils;
import android.os.Build;
import android.graphics.Canvas;
import android.graphics.ColorFilter;
import android.graphics.Paint;
import android.graphics.Path;
import android.graphics.Rect;
import android.graphics.drawable.Drawable;

/** Current Selection UI Java source; approved runtime definitions retained. */
final class SelectionD4 { SelectionD4() {}
    static final class Mark extends Drawable {
        final int bg, fg, kind, n;
        final Paint p = new Paint(1);
        final Path path = new Path();
        Mark(Context context, int kind) {
            this.kind = kind;
            n = PlaylistVisualD2.dp(context, kind == 2 ? 19 : 22);
            int panel = PlaylistVisualD2.panel(context);
            bg = kind == 0 ? PlaylistVisualD2.surface(context) : PlaylistVisualD2.accent(context, panel);
            fg = PlaylistVisualD2.ink(bg);
            setBounds(0, 0, n, n);
        }
        @Override public void draw(Canvas c) {
            Rect r = getBounds();
            int save = c.save();
            c.translate(r.left, r.top);
            c.scale(r.width() / 24f, r.height() / 24f);
            p.setStyle(Paint.Style.FILL);
            p.setColor(bg);
            if (kind == 2) {
                p.setStrokeWidth(2.3f);
                p.setStrokeCap(Paint.Cap.ROUND);
                c.drawLine(12f, 4f, 12f, 20f, p);
                c.drawLine(4f, 12f, 20f, 12f, p);
            } else {
                c.drawRoundRect(2f, 2f, 22f, 22f, 4f, 4f, p);
                p.setStyle(Paint.Style.STROKE);
                p.setStrokeWidth(2f);
                p.setColor(fg);
                c.drawRoundRect(3f, 3f, 21f, 21f, 3f, 3f, p);
                if (kind == 1) {
                    p.setStrokeWidth(2.4f);
                    p.setStrokeCap(Paint.Cap.ROUND);
                    p.setStrokeJoin(Paint.Join.ROUND);
                    path.reset();
                    path.moveTo(6.5f, 12f);
                    path.lineTo(10f, 15.5f);
                    path.lineTo(17.5f, 7.8f);
                    c.drawPath(path, p);
                }
            }
            c.restoreToCount(save);
        }
        @Override public int getIntrinsicHeight() { return n; }
        @Override public int getIntrinsicWidth() { return n; }
        @Override public int getOpacity() { return -3; }
        @Override public void setAlpha(int alpha) {}
        @Override public void setColorFilter(ColorFilter filter) {}
    }

    // Compiler-only exact enclosing call boundary.
    static void a11y(android.view.View view, boolean selected) {
        view.setSelected(selected);
        if(android.os.Build.VERSION.SDK_INT>=30) {
            String text=selected?tr(view.getContext(),"選択済み","Selected","已選取"):tr(view.getContext(),"未選択","Not selected","未選取");
            State30.set(view,text);
        }
    }
    static final class State30 {
        static java.lang.reflect.Method get, set;
        static {
            try {
                get = android.view.View.class.getMethod("getStateDescription", new Class<?>[0]);
                set = android.view.View.class.getMethod("setStateDescription", new Class<?>[]{CharSequence.class});
            } catch (ReflectiveOperationException ignored) {}
        }
        State30() {}
        static CharSequence get(android.view.View v) {
            CharSequence result = null;
            try { if (get != null) result = (CharSequence)get.invoke(v, new Object[0]); }
            catch (ReflectiveOperationException ignored) {}
            return result;
        }
        static void set(android.view.View v, CharSequence state) {
            try { if (set != null) set.invoke(v, new Object[]{state}); }
            catch (ReflectiveOperationException ignored) {}
        }
    }
    static final class Anchor implements android.view.View.OnLayoutChangeListener {
        final int[] a = new int[2], b = new int[2];
        final Mark img;
        final CharSequence oldState;
        final android.view.View row, target;
        final boolean wasSelected;
        Anchor(android.view.View row, boolean selected) {
            this.row=row;
            oldState=android.os.Build.VERSION.SDK_INT>=30 ? State30.get(row):null;
            wasSelected=row.isSelected();
            a11y(row,selected);
            android.view.View found=row.findViewById(0x7f0800cd);
            target=found==null?row:found;
            img=new Mark(row.getContext(),selected?1:0);
            this.row.getOverlay().add(img);
            this.row.addOnLayoutChangeListener(this);
            if(target!=this.row) target.addOnLayoutChangeListener(this);
            position();
        }
        void clear() {
            row.removeOnLayoutChangeListener(this);
            if(target!=row)target.removeOnLayoutChangeListener(this);
            row.getOverlay().remove(img);
            row.setSelected(wasSelected);
            if(android.os.Build.VERSION.SDK_INT>=30) State30.set(row,oldState);
        }
        @Override public void onLayoutChange(android.view.View v,int l,int t,int r,int b,int ol,int ot,int or,int ob) {position();}
        void position() {
            int x=0,y=0;
            if(row!=target) {
                row.getLocationInWindow(a);
                target.getLocationInWindow(b);
                x=b[0]-a[0]; y=b[1]-a[1];
            }
            int size=Math.min(img.n,Math.min(target.getWidth(),target.getHeight()));
            if(size<=0) { img.setBounds(0,0,0,0); return; }
            int offset=target.getLayoutDirection()==1 ? target.getWidth()-size:0;
            x+=offset;
            img.setBounds(x,y,x+size,y+size);
        }
    }

    // Compiler-only enclosing ABI (runtime methods owned independently).
    static final int ADD=13, MARK_KEY=0x7e040d41;
    static final String CHECK="nicoid-checked-D4", SEL="nicoid-detail-select-d2", SORT="nicoid_multi_select_sort_row", STD="selection-header";
    static String tr(Context c,String ja,String en,String zh) { return LocalPlaylists.tr(c,ja,en,zh); }
    static void on(android.view.View view,boolean enabled) { SelectionLogic280.on(view,enabled); }
    static void detach(android.view.View view) {
        if(view!=null && view.getParent() instanceof android.view.ViewGroup) ((android.view.ViewGroup)view.getParent()).removeView(view);
    }
    static Header head(android.widget.TextView text) {return SelectionLogic280.head(text);}
    static boolean local(android.app.Activity activity){return SelectionLogic280.local(activity);}
    static void catalogChecked(android.widget.CompoundButton button,boolean checked){SelectionLogic280.catalogChecked(button,checked);}
    static void nativeEnabled(android.widget.LinearLayout footer,int count){SelectionLogic280.nativeEnabled(footer,count);}
    static void unmark(android.view.View view){SelectionLogic280.unmark(view);}
    static void mark(android.view.View view,boolean selected){
        unmark(view); Anchor anchor=new Anchor(view,selected);view.setTag(MARK_KEY,anchor);
    }
    static void action(TextView text,int role){
        Context c=text.getContext();
        int panel=PlaylistVisualD2.panel(c);
        int ink=PlaylistVisualD2.ink(panel);
        int accent=PlaylistVisualD2.accent(c,panel);
        if(text instanceof Button)((Button)text).setAllCaps(false);
        text.setBackgroundTintList(null);
        text.setStateListAnimator(null);
        text.setElevation(0f);
        text.setMinWidth(0);text.setMinimumWidth(0);
        text.setMinimumHeight(PlaylistVisualD2.dp(c,48));text.setMinHeight(PlaylistVisualD2.dp(c,48));
        text.setMaxLines(2);text.setSingleLine(false);text.setMaxLines(2);
        text.setEllipsize(TextUtils.TruncateAt.END);
        text.setGravity(17);text.setTextSize(12f);text.setIncludeFontPadding(false);text.setTextColor(ink);
        text.setBackground(ExpressiveControl264.action(c,0,12));
        text.setPaddingRelative(PlaylistVisualD2.dp(c,2),PlaylistVisualD2.dp(c,4),PlaylistVisualD2.dp(c,2),PlaylistVisualD2.dp(c,4));
        if(Build.VERSION.SDK_INT>=23)text.setCompoundDrawableTintList(null);
        Drawable d=role==13?new Mark(c,2):new PlaylistVisualD2.Glyph(c,role,accent,19);
        IconMotion265 motion=IconMotion265.adopt(text,d,38);
        if(motion!=null)d=motion;
        text.setCompoundDrawablesRelative(null,d,null,null);
        text.setCompoundDrawablePadding(PlaylistVisualD2.dp(c,2));
        text.setLayoutParams(new LinearLayout.LayoutParams(0,-2,1f));
    }
    static void catalogCheck(LinearLayout row,CheckBox check){
        View first=row.getChildAt(0);
        if(!(first instanceof FrameLayout)){
            row.addView(check,new LinearLayout.LayoutParams(PlaylistVisualD2.dp(row.getContext(),40),-2));return;
        }
        FrameLayout frame=(FrameLayout)first;
        Context c=row.getContext();
        row.setImportantForAccessibility(1);a11y(row,false);
        check.setTag(CHECK);check.setMinWidth(0);check.setMinimumWidth(0);check.setMinHeight(0);check.setMinimumHeight(0);
        check.setBackgroundColor(0);check.setPadding(0,0,0,0);
        StateListDrawable states=new StateListDrawable();
        states.addState(new int[]{0x10100a0},new Mark(c,1));
        states.addState(new int[0],new Mark(c,0));
        check.setButtonDrawable(states);check.setButtonTintList(null);
        check.setClickable(false);check.setFocusable(false);check.setImportantForAccessibility(2);
        FrameLayout.LayoutParams lp=new FrameLayout.LayoutParams(PlaylistVisualD2.dp(c,22),PlaylistVisualD2.dp(c,22),0x800033);
        lp.setMarginStart(PlaylistVisualD2.dp(c,1));frame.addView(check,lp);
    }
    static void menuStart(Activity activity,MenuItem item){
        item.setIcon(new PlaylistVisualD2.Glyph(activity,3,PlaylistVisualD2.accent(activity,PlaylistVisualD2.surface(activity)),22));
        item.setShowAsAction(0);
    }
    static Header nativeHeader(TextView count,Runnable all,Runnable clear,Object context){
        return new Header(count,all,clear,new SelectionD4$4(context));
    }
    static void nativeUpdate(TextView text,int count,int total,Object context) {
        Header h=head(text);
        if(h==null){SelectionUi191.selection(text,count,total);return;}
        h.update(count,total);
        try {
            if(!BulkSelection.selecting(context)){h.restore();return;}
            if(NativeSelectD5.eligible(context)){h.replace(NativeSelectD5.row(context));return;}
            View root=(View)BulkSelection.get(context,BulkSelection.cache(context)?"y":"Z");
            View sort=root==null?null:root.findViewWithTag(SORT);
            Activity activity=BulkSelection.activity(context);
            if(sort==null&&(context==activity||BulkVideoActions215.fragment(activity)==context)){
                View cache=BulkVideoActions215.cacheSortRoot(activity);
                if(cache!=null)sort=cache.findViewWithTag(SORT);
            }
            h.replace(sort);
        }catch(Exception e){BulkSelection.log(e);}
    }
    static void nativeFooter(LinearLayout row,Object context) throws Exception {
        footerStyle(row);
        boolean discovery=BulkVideoActions215.discovery(BulkVideoActions215.kind(context),BulkVideoActions215.type(context));
        for(int i=0;i<row.getChildCount();i++){
            View v=row.getChildAt(i);
            if(!(v instanceof TextView)){v.setVisibility(8);continue;}
            TextView button=(TextView)v;
            int role=i==0?(discovery?13:4):("nicoid-v211-bulk-move".equals(button.getTag())?5:7);
            action(button,role);
            if(role==13){
                Activity activity=BulkSelection.activity(context);
                if(activity==null){on(button,false);continue;}
                button.setText(tr(activity,"登録","Add","加入"));
                button.setContentDescription(tr(activity,"選択した動画を登録","Add selected videos","加入已選影片"));
                button.setOnClickListener(new SelectionD4$0(activity,context));
            }
        }
    }
    static void detailMount(LocalPlaylists.Page page) {
        TextView count=page.count;
        LinearLayout footer=page.footer;
        View old=page.root.findViewWithTag(SEL);
        View unused=old!=null&&old.getParent() instanceof View?(View)old.getParent():null;
        Header h=new Header(count,new SelectionD4$1(page),new SelectionD4$2(page),new SelectionD4$3(page,footer));
        int index=page.root.indexOfChild(page.videoList);
        page.root.addView(h,Math.max(0,index),new LinearLayout.LayoutParams(-1,-2));
        SelectionGlass291.apply(h,false);NavigationEntrance264.controls(h);
        int[] roles={4,5,6,7};
        for(int i=0;i<footer.getChildCount()&&i<4;i++){
            if(footer.getChildAt(i) instanceof TextView)action((TextView)footer.getChildAt(i),roles[i]);
        }
        footerStyle(footer);page.root.addView(footer,new LinearLayout.LayoutParams(-1,-2));
        SelectionGlass291.apply(footer,true);NavigationEntrance264.controls(footer);
    }
    static void catalogMount(CatalogReorder98 host) {
        LinearLayout bar=host.selectionBar;
        if(bar==null||bar.getChildCount()!=4)return;
        View move=bar.getChildAt(2),close=bar.getChildAt(3),all=bar.getChildAt(0),clear=bar.getChildAt(1);
        bar.removeView(all);bar.removeView(clear);
        Header h=new Header(host.d2.catalogCount,new SelectionD4$5(all),new SelectionD4$6(clear),new SelectionD4$7(close));
        int capacity=0;
        for(Object value:host.shown){CatalogReorder98.Item item=CatalogReorder98.item((View)value);if(item!=null&&item.kind==2)capacity++;}
        h.capacity=capacity;
        int index=host.page.root.indexOfChild(host.head);
        host.page.root.addView(h,Math.max(0,index),new LinearLayout.LayoutParams(-1,-2));
        SelectionGlass291.apply(h,false);NavigationEntrance264.controls(h);
        footerStyle(bar);NavigationEntrance264.controls(bar);
        action((TextView)move,5);action((TextView)close,7);catalogUpdate(host);
    }
    static void lambda$0(Object context){BulkSelection.done(context);}
    static void lambda$1(Activity activity,Object context,View view){BulkVideoActions215.chooseAction(activity,context);}
    static void lambda$2(LocalPlaylists.Page page){LocalPlaylists.lambda$14(page);}
    static void lambda$3(LocalPlaylists.Page page){LocalPlaylists.lambda$15(page);}
    static void lambda$4(LocalPlaylists.Page page,LinearLayout footer){if(page.selecting&&footer.getParent()!=null)footer.getChildAt(footer.getChildCount()-1).performClick();}
    static void lambda$5(View v){v.performClick();}
    static void lambda$6(View v){v.performClick();}
    static void lambda$7(View v){v.performClick();}
    static void added(android.widget.TextView text){action(text,ADD);}
    static void startIcon(android.widget.ImageButton view,boolean exit){
        Context c=view.getContext();
        int role;
        view.setImageDrawable(new PlaylistVisualD2.Glyph(c,role=exit?8:3,PlaylistVisualD2.accent(c,PlaylistVisualD2.surface(c)),22));
        ControlChrome270.bindImage(view,role==8?27:38);
    }
    static void detailMark(android.widget.FrameLayout row,android.widget.TextView badge,boolean selected){
        badge.setVisibility(8);mark(row,selected);row.setSelected(selected);
    }
    static void detailExit(LocalPlaylists.Page page){
        Header h=head(page.count);
        if(h!=null){h.restore();detach(h);}
        detach(page.footer);
    }
    static void detailUpdate(LocalPlaylists.Page page){
        Header h=head(page.count);
        if(h!=null)h.update(page.selected.size(),page.visible.size());
    }
    static void footerStyle(android.widget.LinearLayout row){
        row.setOrientation(0);row.setGravity(16);
        int bottom=row.getPaddingBottom();
        row.setPadding(PlaylistVisualD2.dp(row.getContext(),5),PlaylistVisualD2.dp(row.getContext(),2),PlaylistVisualD2.dp(row.getContext(),5),bottom);
    }
    static void catalogUpdate(CatalogReorder98 host){
        if(host.d2!=null && host.selectionBar!=null){
            Header h=head(host.d2.catalogCount);
            if(h!=null){
                int count=host.selection.size();h.update(count,h.capacity);
                on(host.selectionBar.getChildAt(0),count>0);
                on(host.selectionBar.getChildAt(1),true);
            }
        }
    }
    static void catalogGeometry(CatalogReorder98 host){
        if(!host.selecting)return;
        for(Object value:host.shown) {
            android.view.View end=((android.view.View)value).findViewWithTag("nicoid-catalog-end-D2");
            if(end!=null)end.setVisibility(4);
        }
    }
    static void catalogAll(CatalogReorder98 host,boolean checked){
        for(Object value:host.shown) {
            android.view.View row=CatalogReorder98.row((android.view.View)value);
            android.view.View button=row.findViewWithTag(CHECK);
            if(!(button instanceof android.widget.CheckBox)&&row instanceof android.widget.LinearLayout){
                android.widget.LinearLayout list=(android.widget.LinearLayout)row;
                button=list.getChildAt(list.getChildCount()-1);
            }
            if(button instanceof android.widget.CheckBox)((android.widget.CheckBox)button).setChecked(checked);
        }
    }

    static final class Header extends android.widget.LinearLayout {
        final android.widget.TextView all,clear,count;
        final android.widget.ImageButton close;
        int capacity;
        android.view.View hidden;
        int was=-1;
        Header(android.widget.TextView label,Runnable select,Runnable deselect,Runnable exit) {
            super(label.getContext());
            Context c=getContext();
            setTag("selection-header");
            setOrientation(0);
            setGravity(16);
            setBackgroundColor(PlaylistVisualD2.panel(c));
            setPaddingRelative(PlaylistVisualD2.dp(c,5),0,PlaylistVisualD2.dp(c,3),0);
            detach(label); count=label;
            label.setSingleLine(false); label.setMaxLines(2);
            label.setEllipsize(android.text.TextUtils.TruncateAt.END);
            label.setGravity(0x800013);
            label.setTextColor(PlaylistVisualD2.ink(PlaylistVisualD2.panel(c)));
            label.setTextSize(14f);
            label.setPaddingRelative(PlaylistVisualD2.dp(c,5),0,0,0);
            label.setMinHeight(PlaylistVisualD2.dp(c,48));
            label.setAccessibilityLiveRegion(1);
            addView(label,new LayoutParams(0,-2,1.25f));
            all=cmd(tr(c,"全選択","Select all","全選"),select);
            clear=cmd(tr(c,"全解除","Clear all","全解除"),deselect);
            close=new android.widget.ImageButton(c);
            close.setScaleType(android.widget.ImageView.ScaleType.CENTER);
            close.setImageDrawable(new PlaylistVisualD2.Glyph(c,8,PlaylistVisualD2.accent(c,PlaylistVisualD2.panel(c)),21));
            ControlChrome270.bindImage(close,27);
            close.setBackground(ExpressiveControl264.action(c,0,12));
            close.setContentDescription(tr(c,"複数選択を終了","Exit selection","結束多選"));
            close.setOnClickListener(new SelectionD4$Header$1(exit));
            addView(close,new LayoutParams(PlaylistVisualD2.dp(c,48),PlaylistVisualD2.dp(c,48)));
        }
        static void lambda$0(Runnable cb,android.view.View v){ cb.run(); }
        static void lambda$1(Runnable cb,android.view.View v){ cb.run(); }
        android.widget.TextView cmd(String text,Runnable run) {
            Context c=getContext();
            android.widget.TextView v=new android.widget.TextView(c);
            v.setGravity(17); v.setText(text); v.setTextSize(13f);
            v.setTextColor(PlaylistVisualD2.accent(c,PlaylistVisualD2.panel(c)));
            v.setMinHeight(PlaylistVisualD2.dp(c,48));
            v.setMaxLines(2); v.setEllipsize(android.text.TextUtils.TruncateAt.END);
            v.setBackground(ExpressiveControl264.action(c,0,12));
            v.setOnClickListener(new SelectionD4$Header$0(run));
            addView(v,new LayoutParams(0,-2,1f));
            return v;
        }
        @Override protected void onDetachedFromWindow(){restore();super.onDetachedFromWindow();}
        @Override protected void onVisibilityChanged(android.view.View v,int visibility){super.onVisibilityChanged(v,visibility);if(v==this&&visibility!=0)restore();}
        void replace(android.view.View view){SelectionLogic280.replace(this,view);}
        void restore(){SelectionLogic280.restore(this);}
        void update(int selected,int count){SelectionLogic280.update(this,selected,count);}
    }
}
