package e.e.a;

import java.util.ArrayList;
import java.util.HashMap;
import java.util.HashSet;
import java.util.List;
import java.util.Map;
import org.json.JSONArray;
import org.json.JSONException;
import org.json.JSONObject;

/** Existing catalog transactions and filtered index, preserving validation and mutation order. */
final class CatalogData281 {
    private CatalogData281() {}

    static void reorder(JSONArray catalog,List<String> before,List<String> after,String group) throws JSONException {
        if (before.equals(after)) return;
        if (before.size()!=after.size()
                || new HashSet<>(before).size()!=before.size()
                || !new HashSet<>(before).equals(new HashSet<>(after))) {
            throw new JSONException("Invalid reorder");
        }
        Map<String,Object> values=new HashMap<>();
        ArrayList<Integer> positions=new ArrayList<>();
        ArrayList<String> ids=new ArrayList<>();
        for (int i=0;i<catalog.length();i++) {
            JSONObject row=catalog.getJSONObject(i);
            if (group!=null && !group.equals(row.optString("group",""))) continue;
            String id=row.optString("id");
            if (values.put(id,row)!=null) throw new JSONException("Duplicate ID");
            ids.add(id);
            positions.add(i);
        }
        if (!ids.equals(before)) throw new JSONException("Catalog changed");
        for (int i=0;i<positions.size();i++) {
            catalog.put(positions.get(i).intValue(),values.get(after.get(i)));
        }
    }

    static void commitCatalog(JSONArray groups,JSONArray playlists,List<String> groupBefore,List<String> groupAfter,
                              List<String> listBefore,List<String> listAfter,String group,Map<String,String> moves) throws JSONException {
        ArrayList<String> target=new ArrayList<>(listAfter);
        target.addAll(moves.keySet());
        if (!moves.isEmpty()) {
            if (!groupBefore.isEmpty()) CatalogReorder98.validateOrder(groups,groupBefore,groupAfter,null);
            CatalogReorder98.validateOrder(playlists,listBefore,target,group);
            for (Map.Entry<String,String> move:moves.entrySet()) {
                if (!listBefore.contains(move.getKey()) || listAfter.contains(move.getKey())
                        || group.equals(move.getValue()) || !PlaylistTransfer100.dest(groups,move.getValue())) {
                    throw new JSONException("Invalid folder transfer");
                }
            }
        }
        CatalogReorder98.reorder(groups,groupBefore,groupAfter,null);
        CatalogReorder98.reorder(playlists,listBefore,target,group);
        for (int i=0;i<playlists.length();i++) {
            JSONObject row=playlists.getJSONObject(i);
            String dest=moves.get(row.optString("id"));
            if (dest!=null) row.put("group",dest);
        }
    }

    static HashMap<String,PlaylistCatalogD2.Entry> index(JSONArray rows,ContentFilter.Rules filters) {
        HashMap<String,PlaylistCatalogD2.Entry> result=new HashMap<>();
        for (int i=0;i<rows.length();i++) {
            JSONObject row=rows.optJSONObject(i);
            if (row==null) continue;
            String folder=row.optString("folder","");
            PlaylistCatalogD2.Entry entry=result.get(folder);
            if (entry==null) {
                entry=new PlaylistCatalogD2.Entry();
                result.put(folder,entry);
            }
            entry.count++;
            if (!entry.playable || entry.cover.isEmpty()) {
                if (filters!=null && filters.blocked(row.optString("title"),row.optString("owner"))) continue;
                Object url=row.opt("url");
                if (url instanceof String && !((String)url).trim().isEmpty()) entry.playable=true;
            }
            if (entry.cover.length()==0) {
                entry.cover=PlaylistCatalogD2.normalize(row.optString("thumbnail",""));
                if (entry.cover.length()==0) entry.cover=PlaylistCatalogD2.normalize(row.optString("thumbnailUrl",""));
                if (entry.cover.length()==0) entry.cover=PlaylistCatalogD2.normalize(row.optString("thumbnail_url",""));
            }
        }
        return result;
    }
}
