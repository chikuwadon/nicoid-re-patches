package e.e.a;
import java.io.IOException;
import java.util.*;
import org.json.JSONObject;

/** Actual DEX host regression: generic Preference rows do not persist a default. */
public final class BackupCrossDeviceCases {
    public static void main(String[] args) throws Exception {
        Map<String,Object> a = new LinkedHashMap<>();
        a.put("comment_fetch_limit",5000);
        a.put("gesture_sensitivity",20);
        a.put("nicoid_ambient_full_spread",true);
        a.put("nicoid_tab_bar_buttons",new HashSet<>(Arrays.asList("one","two")));
        for (String k:a.keySet()) SettingsBackupData.TYPES.put(k,"string");
        SettingsBackup.known(BackupBooleanCases.prefs(a));
        JSONObject exported=SettingsBackupData.encode(a);
        // Fresh process/other device: generic rows registered as string; no
        // saved value from which known() can infer a type.
        for (String k:a.keySet()) SettingsBackupData.TYPES.put(k,"string");
        SettingsBackup.known(BackupBooleanCases.prefs(Collections.emptyMap()));
        Map<?,?> restored=BackupBooleanCases.read(exported);
        a.put("tab_switch_keep_playing",true); // existing export default
        BackupBooleanCases.check(restored.equals(a),"portable typed settings on fresh destination: "+restored+" vs "+a+" exported "+exported);
        JSONObject bad=BackupBooleanCases.file("comment_fetch_limit","string","5000");
        try { BackupBooleanCases.read(bad);throw new AssertionError("wrong type accepted"); }
        catch(IOException expected) { }
        JSONObject guarded=BackupBooleanCases.file("comment_fetch_limit","int",5000);
        guarded.getJSONObject("settings").put("auth_token",new JSONObject().put("type","string").put("value","fixture"));
        guarded.getJSONObject("settings").put("arbitrary_unregistered_key",new JSONObject().put("type","int").put("value",1));
        Map<?,?> guardedValues=BackupBooleanCases.read(guarded);
        BackupBooleanCases.check(guardedValues.size()==1 && !guardedValues.containsKey("auth_token") && !guardedValues.containsKey("arbitrary_unregistered_key"),"allowlist retained");
        System.out.println("PASS cross-device settings generic rows, wrong type, excluded/unknown key");
    }
}
