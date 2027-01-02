// Current-source proof projection. Only listed methods/nested types are owned;
// no omitted outer layout methods are implied or shipped.
package e.e.a;
import android.content.Context;
import android.content.res.ColorStateList;
import android.graphics.*;
import android.graphics.drawable.*;
import android.view.*;
import android.widget.*;
import java.util.*;
import android.text.TextUtils;
import org.json.JSONObject;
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
    static int selectedWidth(Spinner spinner){
        int pos=spinner.getSelectedItemPosition();SpinnerAdapter adapter=spinner.getAdapter();int min=d(spinner.getContext(),48);
        if(adapter==null||adapter.getCount()<=0)return min;
        View selected=adapter.getView(Math.max(0,Math.min(pos,adapter.getCount()-1)),null,spinner);
        if(selected==null)return min;selected.measure(0,0);
        return Math.max(min,selected.getMeasuredWidth()+spinner.getPaddingLeft()+spinner.getPaddingRight());
    }
    static void icon(TextView b,int kind,boolean active){
        Context c=b.getContext();int color=PlaylistVisualD2.accent(c,PlaylistVisualD2.surface(c));b.setText("");b.setCompoundDrawablesRelative(null,null,null,null);b.setPadding(0,0,0,0);b.setGravity(17);
        b.setBackgroundTintList(null);b.setStateListAnimator(null);b.setElevation(0);b.setMinWidth(0);b.setMinimumWidth(0);b.setMinHeight(d(c,48));b.setMinimumHeight(d(c,48));
        Drawable shape=PlaylistVisualD2.shape(c,active?PlaylistVisualD2.panel(c):0,24);
        LayerDrawable layer=new LayerDrawable(new Drawable[]{shape,IconMotion265.wrap(b,new Center(basic(c,kind,color,21),d(c,21)),kind==0?IconMotion265.SEARCH:kind==12?IconMotion265.SORT:IconMotion265.SELECT)});
        b.setBackground(new RippleDrawable(ColorStateList.valueOf((color&0xffffff)|0x1a000000),layer,PlaylistVisualD2.shape(c,-1,24)));
    }
    static void mode(CheckBox b,int kind,String label){
        Context c=b.getContext();int panel=PlaylistVisualD2.panel(c),chosen=PlaylistVisualD2.mix(panel,InfoActions262.playBg(ThemeChoice.isNight(c)),32),normal=PlaylistVisualD2.ink(panel),selected=PlaylistVisualD2.ink(chosen);
        common(b,13);b.setButtonDrawable((Drawable)null);b.setButtonTintList(null);b.setText(label);b.setContentDescription(label);
        StateListDrawable bg=new StateListDrawable();bg.addState(new int[]{0x10100a0},fill(c,chosen,28,4));bg.addState(new int[0],fill(c,panel,28,4));b.setBackground(bg);
        // Preserve the existing constructor argument evaluation/allocation order.
        int[] empty;int[][] states;
        b.setTextColor(new ColorStateList((empty=new int[0])!=null&&(states=new int[2][])!=null&&(states[0]=new int[]{0x10100a0})!=null&&(states[1]=empty)!=null?states:null,new int[]{selected,normal}));
        StateListDrawable glyph=new StateListDrawable();glyph.addState(new int[]{0x10100a0},basic(c,7,selected,18));glyph.addState(new int[0],new ModeGlyph(c,kind,normal,18));glyph.setBounds(0,0,d(c,18),d(c,18));b.setCompoundDrawablesRelative(glyph,null,null,null);b.setPaddingRelative(d(c,8),d(c,6),d(c,8),d(c,6));
    }
    static void shelves(LinearLayout root,LinearLayout header){
        if(root.getChildCount()!=3||root.getChildAt(0)!=header||!(root.getChildAt(2) instanceof Bar))return;
        Context c=root.getContext();Shelf shelf=new Shelf(c);LinearLayout column=new LinearLayout(c);column.setOrientation(1);
        for(int i=0;i<3;i++){View child=root.getChildAt(0);root.removeViewAt(0);column.addView(child,new LinearLayout.LayoutParams(-1,-2));}
        shelf.addView(column,new FrameLayout.LayoutParams(-1,-2));root.addView(shelf,0,new LinearLayout.LayoutParams(-1,-2));
    }
    static void tools(LocalPlaylists.Page p,Spinner sort){
        Context c=p.a;Bar bar=new Bar(c,true);sort.setMinimumHeight(d(c,48));sort.setPaddingRelative(d(c,2),0,d(c,24),0);bar.sortWidth=selectedWidth(sort);sort.setContentDescription(tr(c,"並び順","Sort order","排序方式"));bar.put(sort);
        Button search=new Button(c);icon(search,0,false);search.setTag("nicoid-detail-search-d2");search.setContentDescription(tr(c,"リスト内を検索","Search this playlist","搜尋此播放清單"));search.setOnClickListener(v->PlaylistDetailD2.search(p));bar.put(search);
        Button select=new Button(c);icon(select,3,false);select.setTag("nicoid-detail-select-d2");select.setContentDescription(tr(c,"複数選択","Select videos","選取多部影片"));select.setOnClickListener(v->PlaylistDetailD2.select(p));bar.put(select);
        View preceding=p.root.getChildAt(p.root.getChildCount()-1);TextView reorder=(TextView)preceding.getTag(0x7f0800cd);preceding.setTag(0x7f0800cd,null);
        if(reorder!=null){icon(reorder,p.reordering?7:12,p.reordering);bar.put(reorder);}
        p.root.addView(bar,new LinearLayout.LayoutParams(-1,-2));
    }
    static void playbackBar(LocalPlaylists.Page p,LinearLayout container,CheckBox repeat,CheckBox shuffle,TextView reorder){
        Context c=p.a;container.removeAllViews();container.setPadding(0,0,0,0);
        Bar bar=new Bar(c,false);boolean night=ThemeChoice.isNight(c);int bg=InfoActions262.playBg(night),fg=InfoActions262.playFg(night);
        String label=tr(c,"再生","Play","播放");Button play=new Button(c);common(play,14);play.setTag("nicoid-playall-d2");play.setBackground(fill(c,bg,28,5));play.setTextColor(fg);play.setText(label);play.setContentDescription(label);
        play.setCompoundDrawablesRelative(basic(c,1,fg,18),null,null,null);play.setPaddingRelative(d(c,8),d(c,6),d(c,8),d(c,6));PlaylistSplitD6.mount(bar,p,play);
        mode(repeat,0,tr(c,"連続再生","Continuous play","連續播放"));mode(shuffle,1,tr(c,"シャッフル","Shuffle","隨機播放"));bar.put(repeat);bar.put(shuffle);
        container.addView(bar,new LinearLayout.LayoutParams(-1,-2));p.root.addView(container,new LinearLayout.LayoutParams(-1,-2));reorder.setTag("nicoid-reorder-d2");container.setTag(0x7f0800cd,reorder);
    }
    static void header(LocalPlaylists.Page p){
        Context c=p.a;int surface=PlaylistVisualD2.surface(c),ink=PlaylistVisualD2.ink(surface),muted=PlaylistVisualD2.legible(PlaylistVisualD2.mix(ink,surface,25),surface);
        int count=p.visible.size();boolean complete=count>0;
        long total=0;JSONObject cover=null;
        for(Object value:p.visible){
            JSONObject item=(JSONObject)value;long duration=PlaylistSummary262.seconds(item.optString("length"));
            if(duration<0)complete=false;else total+=duration;
            if(cover==null&&(item.optString("thumbnail").startsWith("https://")||item.optString("thumbnailUrl").startsWith("https://")||item.optString("thumbnail_url").startsWith("https://")))cover=item;
        }
        String query=PlaylistDetailD2.query(p);
        if(!query.isEmpty()){
            String normalized=query.toLowerCase(Locale.ROOT);ArrayList<JSONObject> filtered=new ArrayList<>();
            for(Object value:p.visible){
                JSONObject item=(JSONObject)value;if(PlaylistDetailD2.matches(item,normalized))filtered.add(item);
            }
            p.visible=filtered;
        }
        int height=c.getResources().getConfiguration().screenHeightDp,width=c.getResources().getConfiguration().screenWidthDp;boolean compact=height>0&&height<340;
        LinearLayout header=new LinearLayout(c);header.setPaddingRelative(d(c,10),d(c,compact?2:4),d(c,10),d(c,compact?2:4));header.setGravity(0x800013);p.root.addView(header,0,new LinearLayout.LayoutParams(-1,-2));
        if(!compact){
            int dp=width>0&&width<330?64:80;FrameLayout artwork=new FrameLayout(c);
            int panel=PlaylistVisualD2.mix(surface,InfoActions262.playBg(ThemeChoice.isNight(c)),19);
            LinearLayout.LayoutParams lp=new LinearLayout.LayoutParams(d(c,dp),d(c,dp*9/16));lp.setMarginEnd(d(c,9));
            artwork.setBackground(PlaylistVisualD2.shape(c,panel,8));artwork.setClipToOutline(true);header.addView(artwork,lp);
            ImageView fallback=new ImageView(c);fallback.setImageDrawable(basic(c,9,PlaylistVisualD2.accent(c,panel),23));fallback.setScaleType(ImageView.ScaleType.CENTER);fallback.setImportantForAccessibility(2);artwork.addView(fallback,new FrameLayout.LayoutParams(-1,-1));
            if(cover!=null){ImageView image=new ImageView(c);image.setId(0x7f0800cd);image.setScaleType(ImageView.ScaleType.CENTER_CROP);image.setImportantForAccessibility(2);artwork.addView(image,new FrameLayout.LayoutParams(-1,-1));Dev116.playlistThumbnail(image,null,cover);}
        }
        LinearLayout names=new LinearLayout(c);names.setOrientation(1);header.addView(names,new LinearLayout.LayoutParams(0,-2,1));
        TextView title=PlaylistDetailD2.text(c,p.detailTitleD2,compact?15:17,ink,true);title.setMaxLines(compact?1:2);title.setEllipsize(TextUtils.TruncateAt.END);names.addView(title);
        String summary=new StringBuilder(String.valueOf(count)).append(tr(c,"本の動画"," videos"," 部影片")).toString();
        if(complete)summary=new StringBuilder(String.valueOf((Object)summary)).append(" · ").append(tr(c,"合計 ","Total ","總計 ")).append(PlaylistSummary262.time(total)).toString();
        if(!query.isEmpty())summary=new StringBuilder(String.valueOf((Object)summary)).append(" · ").append(tr(c,"検索 ","Matches ","符合 ")).append(p.visible.size()).append("/").append(count).toString();
        names.addView(PlaylistDetailD2.text(c,summary,12,muted,false));
        Button play=(Button)p.root.findViewWithTag("nicoid-playall-d2");
        if(play!=null&&!query.isEmpty()){
            String label=tr(c,"結果を再生","Play results","播放結果");play.setText(label);play.setContentDescription(label);
        }
        shelves(p.root,header);
    }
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
        protected void onMeasure(int w,int h){
            int count=getChildCount();
            int room=Math.max(0,MeasureSpec.getSize(w)-getPaddingLeft()-getPaddingRight());
            if(MeasureSpec.getMode(w)==0)room=d(getContext(),800);
            int minimum=d(getContext(),48);
            for(int i=0;i<count;i++){
                View child=getChildAt(i);
                if(tools)child.measure(MeasureSpec.makeMeasureSpec(cap(i==0?Math.max(minimum,sortWidth):minimum,room),MeasureSpec.EXACTLY),MeasureSpec.makeMeasureSpec(0,0));
                else child.measure(MeasureSpec.makeMeasureSpec(room,MeasureSpec.AT_MOST),MeasureSpec.makeMeasureSpec(0,0));
                widths[i]=child.getMeasuredWidth();heights[i]=Math.max(minimum,child.getMeasuredHeight());
            }
            int total=gap*Math.max(0,count-1);for(int i=0;i<count;i++)total+=widths[i];boolean fits=total<=room;
            if(!tools&&count>0){
                widths[0]=fits?widths[0]+room-total:room;
                View child=getChildAt(0);child.measure(MeasureSpec.makeMeasureSpec(widths[0],MeasureSpec.EXACTLY),0);heights[0]=Math.max(minimum,child.getMeasuredHeight());
            }
            int top=0,rowHeight=0,left=0;
            for(int i=0;i<count;i++){
                if(i>0&&((i==1&&!fits)||widths[i]+left>room)){top+=rowHeight;rowHeight=0;left=0;}
                if(tools&&fits&&i==1)left+=room-total;
                x[i]=left;y[i]=top;left+=widths[i]+gap;rowHeight=Math.max(rowHeight,heights[i]);
            }
            for(int i=0;i<count;){
                int end=i+1,row=heights[i];
                for(;end<count&&y[end]==y[i];end++)row=Math.max(row,heights[end]);
                for(int j=i;j<end;j++){heights[j]=row;getChildAt(j).measure(MeasureSpec.makeMeasureSpec(widths[j],MeasureSpec.EXACTLY),MeasureSpec.makeMeasureSpec(row,MeasureSpec.EXACTLY));}i=end;
            }
            setMeasuredDimension(resolveSize(room+getPaddingLeft()+getPaddingRight(),w),resolveSize(top+rowHeight+getPaddingTop()+getPaddingBottom(),h));
        }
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
