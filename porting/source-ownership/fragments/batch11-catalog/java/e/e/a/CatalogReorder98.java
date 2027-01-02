package e.e.a;

import android.content.SharedPreferences;
import android.app.AlertDialog;
import android.content.Context;
import android.app.Activity;
import android.preference.PreferenceManager;
import android.view.DragEvent;
import android.widget.FrameLayout;
import android.widget.ArrayAdapter;
import android.widget.ImageView;
import android.content.DialogInterface;
import android.content.ClipData;
import android.view.MotionEvent;
import android.widget.ImageButton;
import android.widget.CheckBox;
import android.widget.CompoundButton;
import android.widget.Button;
import android.widget.Spinner;
import android.widget.TextView;
import android.widget.Toast;
import java.util.*;
import java.text.Collator;
import org.json.*;
import android.view.View;
import android.widget.AdapterView;
import android.widget.LinearLayout;
import android.widget.ScrollView;

/** Current catalog source projection; original approved DEX remains the compatibility payload. */
public final class CatalogReorder98 {
    PlaylistCatalogD2 d2;
    TextView dropZone;
    View hovered;
    boolean saving, selecting;
    final LinearLayout head;
    final ImageButton mode;
    final ArrayList<View> original=new ArrayList<>(),shown=new ArrayList<>();
    final LinkedHashMap<String,String> moves=new LinkedHashMap<>();
    final String owner;
    final LinkedHashSet<String> selection=new LinkedHashSet<>();
    LinearLayout selectionBar;
    final LocalPlaylistData snapshot;
    final Spinner sort;
    final TextView status;
    final LocalPlaylists.Page page;
    final SharedPreferences pref;
    final String key;
    boolean editing;
    int order;

    CatalogReorder98(LocalPlaylists.Page page, LinearLayout root, ScrollView scroll,
                     View view, LocalPlaylistData data) {
        this.snapshot=data;
        this.page=page; this.rows=root; this.scroll=scroll; this.fab=view;
        Activity a=page.a;
        owner=page.group;
        pref=PreferenceManager.getDefaultSharedPreferences(a);
        key=new StringBuilder().append("local_catalog_sort98_").append(owner==null?"root":owner).toString();
        order=PlaylistRouteD5.order(this,Math.max(0,Math.min(2,pref.getInt(key,0))));
        while(rows.getChildCount()>0){
            View first=rows.getChildAt(0), second=rows.getChildAt(1);
            rows.removeView(first); rows.removeView(second);
            LinearLayout wrap=new LinearLayout(a);wrap.setOrientation(1);
            ((View)wrap).setTag(first.getTag());wrap.addView(first);wrap.addView(second);original.add(wrap);
        }
        shown.addAll(original);layout();
        head=new LinearLayout(a);head.setGravity(16);((View)head).setPadding(ReorderMotion98.dp(a,8),0,0,0);
        sort=new Spinner(a);
        String custom=tr(a,"カスタム順","Custom order","自訂順序");
        String asc=tr(a,"名前順（昇順）","Name (ascending)","名稱（升冪）");
        String desc=tr(a,"名前順（降順）","Name (descending)","名稱（降冪）");
        String[] labels=new String[3];labels[0]=custom;labels[1]=asc;labels[2]=desc;
        ArrayAdapter<String> adapter=new ArrayAdapter<>(a,0x1090008,labels);
        adapter.setDropDownViewResource(0x1090009);sort.setAdapter(adapter);sort.setSelection(order);
        head.addView(sort,new LinearLayout.LayoutParams(0,ReorderMotion98.dp(a,48),1f));
        status=new TextView(a);status.setText(tr(a,"並び替え中","Reordering","排序中"));status.setTextColor(PanelUi.ink(a));
        status.setTextSize(16f);((View)status).setVisibility(8);
        head.addView(status,new LinearLayout.LayoutParams(0,-2,1f));
        mode=new ImageButton(a);((View)mode).setBackgroundColor(0);mode.setImageDrawable(ReorderMotion98.glyph(a,0));
        mode.setScaleType(ImageView.ScaleType.CENTER);
        ((View)mode).setContentDescription(tr(a,"手動で並び替え","Reorder manually","手動排序"));
        head.addView(mode,new LinearLayout.LayoutParams(ReorderMotion98.dp(a,48),ReorderMotion98.dp(a,48)));
        PressFeedback.apply(mode);page.root.addView(head,page.root.getChildCount()-1,new LinearLayout.LayoutParams(-1,-2));
        sort.setOnItemSelectedListener(new AdapterView.OnItemSelectedListener() {
            public void onItemSelected(AdapterView<?> parent, View item, int position, long id) {
                if (!editing && position != order) {
                    order = position;
                    pref.edit().putInt(key, order).apply();
                    applySort();
                }
            }
            public void onNothingSelected(AdapterView<?> parent) {}
        });
        ((View)mode).setOnClickListener(new CatalogReorder98$8(this));
        applySort();
    }

    String currentGroup(){return CatalogLogic275.currentGroup(owner);}
    static boolean canMoveInto(int a,int b){return RuntimeLogic274.canMoveInto(a,b);}
    static boolean folderMiddle(float a,int b){return RuntimeLogic274.folderMiddle(a,b);}
    static void commitCatalog(JSONArray groups,JSONArray folders,List<String> a,List<String> b,List<String> c,List<String>d,String owner,Map<String,String> moves)throws JSONException{CatalogData281.commitCatalog(groups,folders,a,b,c,d,owner,moves);}
    static ScrollView find(View view){return ListLayout279.find(view);}
    static Item item(View view){return ListLayout279.item(view);}
    static void reorder(JSONArray a,List<String>b,List<String>c,String d)throws JSONException{CatalogData281.reorder(a,b,c,d);}
    static View row(View v){return ListLayout279.row(v);}
    static String tr(Context c,String ja,String en,String zh){return LocalPlaylists.tr(c,ja,en,zh);}
    static void validateOrder(JSONArray a,List<String>b,List<String>c,String d)throws JSONException{CatalogOrder276.validateOrder(a,b,c,d);}
    boolean changed(){return CatalogLogic275.changed(moves,shown,original);}
    void clearHover(){ListLayout279.clearHover(this);}
    ArrayList<String> ids(List<View> rows,int kind){return ListLayout279.ids(this,rows,kind);}
    void selectAll(boolean b){SelectionD4.catalogAll(this,b);}
    static boolean finish(LocalPlaylists.Page p){CatalogReorder98 h=p.catalog98;if(h==null||!h.editing)return false;if(!h.saving)h.save();return true;}
    static void onRender(LocalPlaylists.Page p){if(p.catalog98!=null){p.catalog98=null;p.reordering=false;}}
    void exit(boolean reset){clearHover();editing=false;page.reordering=false;page.reorderSaving=false;if(reset)pref.edit().putInt(key,0).apply();page.render();}
    static void lambda$addSelectionButton$12(Runnable callback,View v){callback.run();}
    static void lambda$back$0(CatalogReorder98 h,DialogInterface d,int n){h.exit(false);}
    static void lambda$save$13(ArrayList a,ArrayList b,ArrayList c,ArrayList d,String owner,LinkedHashMap moves,LocalPlaylistData data)throws Exception{commitCatalog(data.groups,data.folders,a,b,c,d,owner,moves);}
    static void lambda$toggleSelection$7(CheckBox c,View v){c.setChecked(!c.isChecked());}
    // Exact lowered virtual callback bodies use Java-safe source names, mapped to current DEX descriptors in the proof.
    int sortCompare(Collator collator,View a,View b){return order==1?collator.compare(item(a).name,item(b).name):collator.compare(item(b).name,item(a).name);}
    boolean enterDrag(Item item,View row,ImageButton button,View view,MotionEvent e){if(e.getActionMasked()==0&&!saving){ClipData data=ClipData.newPlainText("nicoid-catalog",item.id);View.DragShadowBuilder shadow=ReorderMotion98.shadow(row);if(android.os.Build.VERSION.SDK_INT>=24)button.startDragAndDrop(data,shadow,row,0);else button.startDrag(data,shadow,row,0);}return true;}
    void clickMode(View v){if(!editing)enter();else if(!saving)save();}
    void selectChecked(Item item,CompoundButton c,boolean b){SelectionD4.catalogChecked(c,b);LinkedHashSet<String> s=selection;String id=item.id;if(b)s.add(id);else s.remove(id);selectionCount();}
    void selectAllCallback(){selectAll(true);}
    void clearSelectionCallback(){selectAll(false);}
    void renderCallback(){page.render();}
    void catalogMoveCallback(){ArrayList<String> ids=new ArrayList<>();for(View v:shown)if(selection.contains(item(v).id))ids.add(item(v).id);PlaylistTransfer100.catalogMove(page,ids,currentGroup());}
    void savedCallback(Boolean b){saving=false;page.reorderSaving=false;if(page.catalog98==this&&page.folder==null&&LocalePatch215.isActivePlaylist(page.a)){if(b.booleanValue()){exit(true);PlaylistTransfer100.refreshOthers(page);}else{((View)mode).setEnabled(true);Toast.makeText(page.a,tr(page.a,"並び替えを保存できませんでした","Could not save the order","無法儲存排序"),0).show();}}}
    void layout(){rows.removeAllViews();for(View row:shown)rows.addView(row,new LinearLayout.LayoutParams(-1,-2));PlaylistCatalogD2.mode(this);}
    void selectionCount(){status.setText(new StringBuilder().append(tr(page.a,"選択中: ","Selected: ","已選取：")).append(selection.size()).toString());SelectionD4.catalogUpdate(this);}
    void stage(View v,String group){if(shown.contains(v)&&item(v).kind==2&&!group.equals(currentGroup())){moves.put(item(v).id,group);shown.remove(v);rows.removeView(v);updateCounts();}}
    static void attach(LocalPlaylists.Page p,LocalPlaylistData data){
        if(p.catalog98!=null){p.reordering=false;p.catalog98=null;}
        if(p.root.getChildCount()==0)return;
        View last=p.root.getChildAt(p.root.getChildCount()-1);
        if(!(last instanceof FrameLayout))return;
        ScrollView scroll=find(last);
        if(scroll==null||scroll.getChildCount()!=1||!(scroll.getChildAt(0) instanceof LinearLayout))return;
        LinearLayout rows=(LinearLayout)scroll.getChildAt(0);
        for(int i=0;i<rows.getChildCount();i+=2){
            if(i+1>=rows.getChildCount()||!(rows.getChildAt(i).getTag() instanceof Item))return;
        }
        FrameLayout frame=(FrameLayout)last;
        View fab=frame.getChildCount()>1?frame.getChildAt(frame.getChildCount()-1):null;
        CatalogReorder98 h=new CatalogReorder98(p,rows,scroll,fab,data);p.catalog98=h;PlaylistCatalogD2.install(h);
    }
    static boolean back(LocalPlaylists.Page p){
        CatalogReorder98 h=p.catalog98;
        if(h==null)return false;
        if(h.selecting){h.page.render();return true;}
        if(!h.editing)return false;
        if(h.saving)return true;
        if(!h.changed()){h.exit(false);return true;}
        UiDialogs.show(UiDialogs.builder(p.a)
            .setMessage(tr(p.a,"並び替えを保存せずに終了しますか？","Discard changes to the order?","要捨棄排序變更嗎？"))
            .setNegativeButton(tr(p.a,"キャンセル","Cancel","取消"),null)
            .setPositiveButton(tr(p.a,"破棄","Discard","捨棄"),new CatalogReorder98$12(h)).create());
        return true;
    }
    static void tag(View view,Runnable callback){
        int kind;String id="";
        if(callback instanceof LocalPlaylists$Page$17)kind=3;
        else if(callback instanceof LocalPlaylists$Page$18){id=((LocalPlaylists$Page$18)callback).f$1;kind=1;}
        else if(callback instanceof LocalPlaylists$Page$21){id=((LocalPlaylists$Page$21)callback).f$1;kind=2;}
        else kind=0;
        String name=((TextView)((LinearLayout)((LinearLayout)view).getChildAt(1)).getChildAt(0)).getText().toString();
        view.setTag(new Item(id,name,kind));
    }
    void addSelectionButton(String label,Runnable callback){
        Button b=CatalogSelectionStyle292.create(page.a,label,selectionBar);
        ((View)b).setOnClickListener(new CatalogReorder98$0(callback));selectionBar.addView(b);
    }
    void applySort(){
        shown.clear();shown.addAll(original);
        if(order!=0){
            Collator collator=Collator.getInstance();
            for(int kind=1;kind<=2;kind++){
                ArrayList<View> list=new ArrayList<>();
                for(View v:shown)if(item(v).kind==kind)list.add(v);
                Collections.sort(list,new CatalogReorder98$11(this,collator));
                int j=0;
                for(int i=0;i<shown.size();i++)if(item(shown.get(i)).kind==kind)shown.set(i,list.get(j++));
            }
        }
        layout();
    }
    void enter(){
        if(page.folder==null&&!page.reorderSaving&&!selecting){
            editing=true;page.reordering=true;order=0;sort.setSelection(0);shown.clear();shown.addAll(original);layout();
            sort.setVisibility(8);((View)status).setVisibility(0);
            ImageButton b=mode;b.setImageDrawable(ReorderMotion98.glyph(page.a,1));ControlChrome270.bindImage(b,38);
            ((View)mode).setContentDescription(tr(page.a,"並び替え完了","Finish reordering","完成排序"));
            if(fab!=null)fab.setVisibility(8);
            for(View v:shown){
                LinearLayout r=(LinearLayout)row(v);((View)r).setClickable(false);r.setLongClickable(false);
                Item k=item(v);
                if(k.kind!=0&&k.kind!=3){
                    r.getChildAt(r.getChildCount()-1).setVisibility(8);
                    ImageButton grip=new ImageButton(page.a);grip.setImageDrawable(PlaylistVisualD2.grip(page.a));grip.setScaleType(ImageView.ScaleType.CENTER);
                    ((View)grip).setBackgroundColor(0);((View)grip).setContentDescription(tr(page.a,"並び替え","Reorder","排序"));
                    r.addView(grip,new LinearLayout.LayoutParams(ReorderMotion98.dp(page.a,48),ReorderMotion98.dp(page.a,48)));
                    ((View)grip).setOnTouchListener(new CatalogReorder98$13(this,k,v,grip));
                    ReorderMotion98.install(v,new CatalogReorder98$14(this,k,v));
                }else if(k.kind==3)installUnfiled(v);
            }
            if(owner!=null&&!"@unfiled".equals(owner)){
                dropZone=PlaylistTransfer100.zone(page.a,tr(page.a,"上の階層へ移動","Move to parent","移動至上一層"));
                page.root.addView(dropZone,page.root.indexOfChild(head)+1,new LinearLayout.LayoutParams(-1,ReorderMotion98.dp(page.a,52)));
                installUnfiled(dropZone);
            }
        }
        PlaylistCatalogD2.mode(this);
    }
    void installUnfiled(View v){v.setOnDragListener(new CatalogReorder98$15(this));}
    boolean enterDrop(Item target,View row,View ignored,DragEvent event){
        Object raw=event.getLocalState();
        if(event.getAction()==4){clearHover();return true;}
        if(!(raw instanceof View)||!shown.contains(raw)||saving)return false;
        View v=(View)raw;
        boolean middle=canMoveInto(item(v).kind,target.kind)&&folderMiddle(event.getY(),row.getHeight());
        if(item(v).kind!=target.kind&&!canMoveInto(item(v).kind,target.kind))return false;
        if(event.getAction()==6){if(hovered==row)clearHover();return true;}
        if(middle&&(event.getAction()==5||event.getAction()==2)){
            if(hovered!=row){clearHover();hovered=row;row.setBackgroundColor((UiDialogs.accent(page.a)&0xffffff)|0x44000000);ReorderMotion98.folderHover(v);}
        }else if(!middle&&(event.getAction()==5||event.getAction()==2))clearHover();
        if(event.getAction()==2){
            int[] a=new int[2],b=new int[2];row.getLocationOnScreen(a);scroll.getLocationOnScreen(b);
            float y=a[1]+event.getY()-b[1];int edge=ReorderMotion98.dp(page.a,48);
            if(y<(float)edge)scroll.smoothScrollBy(0,-Math.max(1,(int)(((float)edge-y)/2f)));
            else if(y>((View)scroll).getHeight()-edge)scroll.smoothScrollBy(0,Math.max(1,(int)((y-((View)scroll).getHeight()+edge)/2f)));
        }
        if(event.getAction()==3){
            clearHover();
            if(middle){stage(v,target.id);return true;}
            if(item(v).kind!=target.kind)return false;
            int from=shown.indexOf(v),to=shown.indexOf(row);
            if(from!=to){shown.remove(from);shown.add(to,v);rows.removeView(v);rows.addView(v,to);}
        }
        return true;
    }
    boolean unfiledDrop(View target,DragEvent e){
        Object raw=e.getLocalState();
        if(!(raw instanceof View)||!shown.contains(raw))return false;
        View v=(View)raw;
        if(item(v).kind!=2||currentGroup().isEmpty()||saving)return false;
        int action=e.getAction();
        if(action==5){target.setBackgroundColor((UiDialogs.accent(page.a)&0xffffff)|0x44000000);ReorderMotion98.folderHover(v);}
        else if(action==6||action==4)target.setBackgroundColor(0);
        else if(action==3){target.setBackgroundColor(0);stage(v,"");}
        return true;
    }
    void save(){
        if(!changed()){exit(true);return;}
        saving=true;page.reorderSaving=true;((View)mode).setEnabled(false);
        ArrayList<String> a=ids(original,1),b=ids(shown,1),c=ids(original,2),d=ids(shown,2);
        String group=owner!=null&&!"@unfiled".equals(owner)?owner:"";
        LinkedHashMap<String,String> copy=new LinkedHashMap<>(moves);
        LocalPlaylists.change(page.a,new CatalogReorder98$9(a,b,c,d,group,copy),new CatalogReorder98$10(this));
    }
    void toggleSelection(){
        if(!editing&&!saving&&!page.reorderSaving){
            if(selecting){page.render();PlaylistCatalogD2.mode(this);SelectionD4.catalogGeometry(this);return;}
            selecting=true;sort.setVisibility(8);((View)status).setVisibility(0);((View)mode).setVisibility(8);
            if(fab!=null)fab.setVisibility(8);
            for(View v:shown){
                LinearLayout r=(LinearLayout)row(v);r.setLongClickable(false);Item k=item(v);
                if(k.kind!=2){((View)r).setClickable(false);continue;}
                r.getChildAt(r.getChildCount()-1).setVisibility(8);
                CheckBox check=RankingMaterialCheck44.create(page.a);((View)check).setContentDescription(k.name);
                // Preserve the original allocation and dp evaluation even though catalogCheck owns the layout.
                new LinearLayout.LayoutParams(ReorderMotion98.dp(page.a,48),-2);
                SelectionD4.catalogCheck(r,check);
                check.setOnCheckedChangeListener(new CatalogReorder98$2(this,k));
                ((View)r).setOnClickListener(new CatalogReorder98$3(check));
            }
            selectionBar=new SelectionFooter288(page.a);
            addSelectionButton(tr(page.a,"全選択","Select all","全選"),new CatalogReorder98$4(this));
            addSelectionButton(tr(page.a,"全解除","Clear","全解除"),new CatalogReorder98$5(this));
            addSelectionButton(tr(page.a,"移動","Move","移動"),new CatalogReorder98$6(this));
            addSelectionButton(tr(page.a,"完了","Done","完成"),new CatalogReorder98$7(this));
            LinearLayout root=page.root;LinearLayout bar=selectionBar;
            root.addView(bar,new LinearLayout.LayoutParams(-1,-2));SelectionGlass291.apply(bar,true);
            SelectionD4.catalogMount(this);selectionCount();
        }
        PlaylistCatalogD2.mode(this);SelectionD4.catalogGeometry(this);
    }
    void updateCounts(){
        for(View v:shown){
            Item k=item(v);if(k.kind!=1&&k.kind!=3)continue;
            String group=k.kind==3?"":k.id;
            int count=0;
            for(int i=0;i<snapshot.folders.length();i++){
                JSONObject f=snapshot.folders.optJSONObject(i);
                if(f!=null&&group.equals(moves.containsKey(f.optString("id"))?moves.get(f.optString("id")):f.optString("group","")))count++;
            }
            TextView text=(TextView)((LinearLayout)((LinearLayout)row(v)).getChildAt(1)).getChildAt(1);
            text.setText(new StringBuilder().append(tr(page.a,"プレイリスト ","Playlists: ","播放清單 ")).append(count).toString());
        }
    }

    static final class Item {
        final String id, name;
        final int kind;

        Item(String id, String name, int kind) {
            this.id = id;
            this.name = name;
            this.kind = kind;
        }
    }
    final View fab;
    final ScrollView scroll;
    final LinearLayout rows;
}
