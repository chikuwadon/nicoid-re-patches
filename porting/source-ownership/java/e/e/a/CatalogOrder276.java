package e.e.a;

import java.util.ArrayList;
import java.util.HashSet;
import java.util.List;
import org.json.JSONArray;
import org.json.JSONException;
import org.json.JSONObject;

/** Exact data validation and state guard from the approved catalog implementation. */
final class CatalogOrder276 {
    private CatalogOrder276() {}

    static void validateOrder(JSONArray array, List<String> original,
                              List<String> reordered, String group) throws JSONException {
        // Keep the order, repeated list accesses, and exception precedence.
        if (original.size() != reordered.size()
                || new HashSet<String>(original).size() != original.size()
                || !new HashSet<String>(original).equals(new HashSet<String>(reordered))) {
            throw new JSONException("Invalid reorder");
        }
        ArrayList<String> current = new ArrayList<String>();
        HashSet<String> seen = new HashSet<String>();
        for (int i = 0; i < array.length(); i++) {
            JSONObject item = array.getJSONObject(i);
            String id = item.optString("id");
            if (!seen.add(id)) throw new JSONException("Duplicate ID");
            if (group == null || group.equals(item.optString("group", ""))) current.add(id);
        }
        if (!current.equals(original)) throw new JSONException("Catalog changed");
    }

    static boolean normal(CatalogReorder98 owner) {
        return !owner.editing && !owner.selecting && !owner.saving;
    }
}
