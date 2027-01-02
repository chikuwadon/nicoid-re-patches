package e.e.a;

import android.content.SharedPreferences;
import android.content.Context;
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

/** Current Item/adapter plus explicitly verified outer source methods; remaining bodies are compile-only. */
public final class CatalogReorder98 {
    PlaylistCatalogD2 d2;
    TextView dropZone;
    View hovered;
    boolean saving, selecting;
    final LinearLayout head=null;
    final ImageButton mode=null;
    final LinkedHashMap<String,String> moves=null;
    final ArrayList<View> original=null,shown=null;
    final String owner=null;
    final LinkedHashSet<String> selection=null;
    LinearLayout selectionBar;
    final LocalPlaylistData snapshot=null;
    final Spinner sort=null;
    final TextView status=null;
    final LocalPlaylists.Page page;
    final SharedPreferences pref;
    final String key;
    boolean editing;
    int order;

    CatalogReorder98(LocalPlaylists.Page page, LinearLayout root, ScrollView scroll,
                     View view, LocalPlaylistData data) {
        this.page=page;
        this.pref=null;
        this.key=null; this.fab=view; this.scroll=scroll; this.rows=root;
        new AdapterView.OnItemSelectedListener() {
            public void onItemSelected(AdapterView<?> parent, View item, int position, long id) {
                if (!editing && position != order) {
                    order = position;
                    pref.edit().putInt(key, order).apply();
                    applySort();
                }
            }
            public void onNothingSelected(AdapterView<?> parent) {}
        };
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
    // Remaining methods retain existing raw DEX and are not claimed as proved source.
    void enter(){throw new AssertionError();}
    void save(){throw new AssertionError();}
    void updateCounts(){throw new AssertionError();}
    void toggleSelection() { throw new AssertionError(); }
    void applySort() { throw new AssertionError(); }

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
