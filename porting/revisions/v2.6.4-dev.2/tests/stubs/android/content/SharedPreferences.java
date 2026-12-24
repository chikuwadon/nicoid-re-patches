package android.content;
import java.util.*;
public interface SharedPreferences {Map<String,?> getAll();Editor edit();
interface Editor {Editor putInt(String s,int v);Editor putLong(String s,long v);Editor putString(String s,String v);Editor putStringSet(String s,Set<String> v); void apply();}}
