package e.e.a.internal.survival;

import android.content.Context;
import android.content.SharedPreferences;
import java.util.HashSet;
import java.util.Map;
import java.util.Set;

/** This file is exclusively owned by survival v1; never open or migrate classic preferences. */
final class RecordBook {
    static final String FILE = "bike_survival_records_v1";
    private final SharedPreferences prefs;
    private final Set<String> discovered = new HashSet<>();
    private boolean writable,dirty;
    boolean reduced;
    int best,maxLevel,runs; long totalKills,totalBoss,totalMetres;
    String starter,bestEquipment,bestArea;
    RecordBook(Context c) {
        prefs=c.getSharedPreferences(FILE,Context.MODE_PRIVATE);
        Map<String,?> m=prefs.getAll();
        Object v=m.get("schema");
        // A newer schema is readable only by its owner; never downgrade it.
        writable=!(v instanceof Number) || ((Number)v).longValue()<=1;
        best=number(m,"best"); runs=number(m,"runs"); maxLevel=number(m,"level");
        totalKills=wide(m,"kills"); totalBoss=wide(m,"bosses"); totalMetres=wide(m,"metres");
        reduced=number(m,"reduced_fx")==1; starter=str(m,"starter"); bestEquipment=str(m,"best_equipment"); bestArea=str(m,"best_area");
        Object o=m.get("discovered");
        if(o instanceof Set)for(Object key:(Set<?>)o) if(key instanceof String&&((String)key).length()<=64) discovered.add((String)key);
    }
    private static String str(Map<String,?> m,String k){Object o=m.get(k);return o instanceof String&&((String)o).length()<=512?(String)o:"";}
    private static long wide(Map<String,?> m,String k){Object o=m.get(k);return o instanceof Integer||o instanceof Long?Math.max(0L,((Number)o).longValue()):0L;}
    private static int number(Map<String,?> m,String k){return (int)Math.min(Integer.MAX_VALUE,wide(m,k));}
    private static long add(long a,long b){return b<0||Long.MAX_VALUE-a<b?Long.MAX_VALUE:a+b;}
    int starterIndex(){for(int i=0;i<Progress.WEAPON_ID.length;i++)if(Progress.WEAPON_ID[i].equals(starter))return i;return 0;}
    void starter(int i){starter=Progress.WEAPON_ID[i];dirty=true; flush();}
    void reduced(boolean value){reduced=value;dirty=true;flush();}
    boolean seen(String id){return discovered.contains(id);}
    private void mark(String[] id,boolean[] seen,String prefix) {for(int i=0;i<seen.length;i++)if(seen[i])dirty|=discovered.add(prefix+id[i]);}
    static String enemy(int i){return "E"+(i<9?"0":"")+(i+1);}
    static String area(int i){return "A"+(i<9?"0":"")+(i+1);}
    // Explicit catalogue mapping; display names and translated labels are never persisted.
    static final String[] EIDS=ids("E01 E02 E03 E04 E05 E06 E07 E08 E09 E10 E11 E12 E13 E14 E15 E16 E17 E18 E19 E20 E21 E22 E23 E24 E25 E26 E27 E28 E29 E30 E31 E32 E33 E34 E35 E36 E37 E38 E39 E40 E41 E42 E43 E44 E45 E46 E47 E48 E49 E50 E51 E52 E53 E54 E55 E56 E57 E58 E59 E60");
    static final String[] AIDS=ids("A01 A02 A03 A04 A05 A06 A07 A08 A09 A10 A11 A12 A13 A14 A15 A16");
    static String[] ids(String s){return s.split(" ");}
    void collect(Run r){
        if(r==null)return;
        mark(Progress.WEAPON_ID,r.progress.seenWeapons,"w:"); mark(Progress.EVOLUTION_ID,r.progress.seenEvolutions,"v:");
        mark(Progress.ULTIMATE_ID,r.progress.seenUltimates,"u:"); mark(Progress.PASSIVE_ID,r.progress.seenPassives,"p:");
        mark(EIDS,r.seenEnemies,"");mark(AIDS,r.seenAreas,"");
    }
    static String stableBuild(Progress p){StringBuilder b=new StringBuilder();
        for(int i=0;i<p.weapons.length;i++)if(p.weapons[i]>0)b.append(p.weapons[i]==9?"v:":"w:").append(p.weapons[i]==9?Progress.EVOLUTION_ID[i]:Progress.WEAPON_ID[i]).append('=').append(p.weapons[i]).append(' ');
        for(int i=0;i<p.ultimates.length;i++)if(p.ultimates[i])b.append("u:").append(Progress.ULTIMATE_ID[i]).append("=1 ");
        for(int i=0;i<p.passives.length;i++)if(p.passives[i]>0)b.append("p:").append(Progress.PASSIVE_ID[i]).append('=').append(p.passives[i]).append(' ');
        return b.toString().trim();
    }
    void finish(Run r){
        collect(r); int m=Math.max(0,(int)r.distance);
        if(runs==0 || m>best){best=m;bestEquipment=stableBuild(r.progress);bestArea=AIDS[r.area];}
        runs=(int)Math.min(Integer.MAX_VALUE,(long)runs+1);maxLevel=Math.max(maxLevel,r.level);
        totalKills=add(totalKills,r.kills);totalBoss=add(totalBoss,r.bossKills);totalMetres=add(totalMetres,m);dirty=true;flush();
    }
    void flush(){if(!writable||!dirty)return;
        prefs.edit().putInt("reduced_fx",reduced?1:0).putInt("schema",1).putInt("best",best).putInt("runs",runs).putInt("level",maxLevel)
          .putLong("kills",totalKills).putLong("bosses",totalBoss).putLong("metres",totalMetres)
          .putString("starter",starter).putString("best_equipment",bestEquipment).putString("best_area",bestArea)
          .putStringSet("discovered",new HashSet<String>(discovered)).apply();
        dirty=false;
    }
}
