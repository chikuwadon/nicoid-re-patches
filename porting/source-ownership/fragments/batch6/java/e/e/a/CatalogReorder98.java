package e.e.a;

import android.content.SharedPreferences;
import android.view.View;
import android.widget.AdapterView;
import android.widget.LinearLayout;
import android.widget.ScrollView;

/** Compile-only enclosing shell. Only Item and its current anonymous adapter are emitted. */
final class CatalogReorder98 {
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

    String currentGroup() { throw new AssertionError(); }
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
