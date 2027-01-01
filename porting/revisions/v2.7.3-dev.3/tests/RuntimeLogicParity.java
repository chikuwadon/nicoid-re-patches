import java.io.File;
import java.lang.reflect.Constructor;
import java.lang.reflect.Field;
import java.lang.reflect.InvocationTargetException;
import java.lang.reflect.Method;
import java.lang.reflect.Modifier;
import java.net.URL;
import java.net.URLClassLoader;
import java.util.ArrayList;
import java.util.Arrays;
import java.util.List;
import java.util.Map;
import java.util.Objects;
import java.util.Random;
import java.util.TreeMap;
import org.json.JSONObject;

/** Independent deterministic host parity, on projected actual MPP DEX definitions. */
public final class RuntimeLogicParity {
    private static final String PREFIX = "e.e.a.";
    private static final Random rng = new Random(0x2740101L);
    private static long bridgeChecks, helperChecks, exceptionCases;
    private static final Map<String, Long> byMethod = new TreeMap<>();

    private static final class Side implements AutoCloseable {
        final URLClassLoader loader;
        final Method rank, middle, into, wraps, comment;
        final Method helperRank, helperMiddle, helperInto, helperWraps, helperComment;
        final Constructor<?> item;
        final Class<?> itemClass;
        final Field count;
        Side(String jar, boolean helper) throws Exception {
            loader = new URLClassLoader(new URL[]{new File(jar).toURI().toURL()}, RuntimeLogicParity.class.getClassLoader());
            rank = method("ShortsBrowser", "randomRank", String.class, long.class);
            middle = method("CatalogReorder98", "folderMiddle", float.class, int.class);
            into = method("CatalogReorder98", "canMoveInto", int.class, int.class);
            wraps = method("PlaylistCatalogD2", "wraps", int.class, int.class, int.class, int.class);
            itemClass = cls("ModernShorts$Item");
            item = itemClass.getDeclaredConstructor(String.class, String.class);
            item.setAccessible(true);
            count = itemClass.getDeclaredField("comments"); count.setAccessible(true);
            comment = method("ShortsBrowser", "commentCount277", itemClass, JSONObject.class, JSONObject.class);
            helperRank = helper ? method("RuntimeLogic274", "randomRank", String.class, long.class) : null;
            helperMiddle = helper ? method("RuntimeLogic274", "folderMiddle", float.class, int.class) : null;
            helperInto = helper ? method("RuntimeLogic274", "canMoveInto", int.class, int.class) : null;
            helperWraps = helper ? method("RuntimeLogic274", "wraps", int.class, int.class, int.class, int.class) : null;
            helperComment = helper ? method("RuntimeLogic274", "commentCount", JSONObject.class, JSONObject.class) : null;
        }
        private Class<?> cls(String name) throws Exception {
            Class<?> c = Class.forName(PREFIX + name, false, loader);
            // Prevent host test classes from accidentally shadowing product definitions.
            if (c.getClassLoader() != loader) throw new AssertionError("unexpected class owner " + name);
            return c;
        }
        private Method method(String owner, String n, Class<?>... args) throws Exception {
            Method m = cls(owner).getDeclaredMethod(n, args); m.setAccessible(true);
            if (!Modifier.isStatic(m.getModifiers())) throw new AssertionError("lost static ABI " + m);
            return m;
        }
        private Map<String, Object> fields(Object obj) throws Exception {
            Map<String, Object> result = new TreeMap<>();
            for (Field f : itemClass.getDeclaredFields()) {
                if (f.getName().equals("comments") || Modifier.isStatic(f.getModifiers())) continue;
                f.setAccessible(true); result.put(f.getName(), f.get(obj));
            }
            return result;
        }
        Object comment(JSONObject root, JSONObject video, int initial) throws Exception {
            Object obj = item.newInstance("sm3425", "タイトル");
            count.setInt(obj, initial);
            Map<String, Object> before = fields(obj);
            comment.invoke(null, obj, root, video);
            if (!before.equals(fields(obj))) throw new AssertionError("non-comment Item field mutated");
            return count.getInt(obj);
        }
        public void close() throws Exception { loader.close(); }
    }

    private static Object result(Method m, Object... args) throws Exception {
        try { return m.invoke(null, args); }
        catch (InvocationTargetException ex) {
            Throwable cause = ex.getTargetException();
            if (!(cause instanceof NullPointerException)) throw new AssertionError("unexpected runtime exception in " + m, cause);
            return cause.getClass();
        }
    }
    private static void check(String name, Object expected, Object actual, Object[] args, boolean direct) {
        if (!Objects.equals(expected, actual)) {
            throw new AssertionError(name + " " + (direct ? "helper" : "bridge")
                + " expected=" + expected + " got=" + actual + " arguments=" + Arrays.toString(args));
        }
        if (direct) helperChecks++; else {
            bridgeChecks++;
            byMethod.put(name, byMethod.getOrDefault(name, 0L) + 1);
            if (expected instanceof Class) exceptionCases++;
        }
    }
    private static void compare(String name, Method old, Method newer, Method helper, Object... args) throws Exception {
        Object expected = result(old, args);
        check(name, expected, result(newer, args), args, false);
        if (helper != null) check(name, expected, result(helper, args), args, true);
    }
    private static void rank(Side old, Side n) throws Exception {
        long[] seeds = {0, 1, -1, Long.MIN_VALUE, Long.MAX_VALUE, 0x9e3779b97f4a7c15L};
        String[] fixed = {null, "", "sm1", "nm1234", "so2147483648", "∞", "ニコニコ",
            "A\u0000B", " \u200d", "あいうえお\ud83d\ude00", "\ud800", "\udfff"};
        for (String s : fixed) for (long seed : seeds)
            compare("randomRank", old.rank, n.rank, n.helperRank, s, seed);
        for (int c = 0; c < 65536; c++) {
            String s = String.valueOf((char)c);
            for (long seed : seeds) compare("randomRank", old.rank, n.rank, n.helperRank, s, seed);
        }
        for (int k=0;k<10000;k++) {
            char[] s=new char[rng.nextInt(129)];
            for (int i=0;i<s.length;i++) s[i]=(char)rng.nextInt(65536);
            compare("randomRank", old.rank, n.rank, n.helperRank, new String(s), rng.nextLong());
        }
        char[] longText=new char[4097];
        for (int i=0;i<longText.length;i++) longText[i]=(char)rng.nextInt(65536);
        for(long seed:seeds)compare("randomRank",old.rank,n.rank,n.helperRank,new String(longText),seed);
    }
    private static void middle(Side old, Side n) throws Exception {
        int[] heights = {Integer.MIN_VALUE,-1000,-1,0,1,2,3,4,17,100,1024,
            16777215,16777216,16777217,Integer.MAX_VALUE};
        for (int h:heights) {
            float a=.25f*h, b=.75f*h;
            float[] ys={Float.NEGATIVE_INFINITY,-Float.MAX_VALUE,-1,-0.0f,0.0f,
                Float.MIN_VALUE,Float.MAX_VALUE,Float.POSITIVE_INFINITY,Float.NaN,
                Float.intBitsToFloat(0x7fc00123),Float.intBitsToFloat(0xff800001),
                Math.nextDown(a),a,Math.nextUp(a),Math.nextDown(b),b,Math.nextUp(b),h};
            for (float y:ys) compare("folderMiddle",old.middle,n.middle,n.helperMiddle,y,h);
        }
        for(int i=0;i<50000;i++) compare("folderMiddle",old.middle,n.middle,n.helperMiddle,Float.intBitsToFloat(rng.nextInt()),rng.nextInt());
    }
    private static void intRules(Side old, Side n) throws Exception {
        int[] xs={Integer.MIN_VALUE,Integer.MIN_VALUE+1,-100,-2,-1,0,1,2,3,100,Integer.MAX_VALUE-1,Integer.MAX_VALUE};
        for(int a:xs) for(int b:xs) compare("canMoveInto",old.into,n.into,n.helperInto,a,b);
        for(int a:xs) for(int b:xs) for(int c:xs) for(int d:xs)
            compare("wraps",old.wraps,n.wraps,n.helperWraps,a,b,c,d);
        for(int i=0;i<50000;i++){
            compare("canMoveInto",old.into,n.into,n.helperInto,rng.nextInt(),rng.nextInt());
            compare("wraps",old.wraps,n.wraps,n.helperWraps,rng.nextInt(),rng.nextInt(),rng.nextInt(),rng.nextInt());
        }
    }
    private static JSONObject j(String s) throws Exception { return s==null?null:new JSONObject(s); }
    private static void count(Side old, Side n) throws Exception {
        List<JSONObject> roots=new ArrayList<>();
        roots.add(null);roots.add(j("{}"));roots.add(j("{\"count\":null,\"commentCount\":0}"));
        String[] vals={"null","true","false","-2147483649","-1","-0.9","0","0.5","1","2147483647",
            "2147483648","4294967295","9223372036854775807","1e100","-1e100","1e-4",
            "\"0\"","\"-1\"","\"5.7\"","\" +12 \"","\"NaN\"","\"Infinity\"","\"-Infinity\"",
            "\"1e5\"","\"x\"","\"０\"","[]","{}"};
        for(String v:vals){
            roots.add(j("{\"count\":{\"comment\":"+v+"},\"commentCount\":19}"));
            roots.add(j("{\"commentCount\":"+v+",\"count\":false}"));
        }
        roots.add(j("{\"count\":{\"comment\":0},\"commentCount\":91}"));
        roots.add(j("{\"count\":{},\"commentCount\":7}"));
        roots.add(j("{\"count\":[{\"comment\":5}]}"));
        roots.add(j("{\"count\":{\"other\":5}}"));
        int[] initials={-1,0,7,Integer.MAX_VALUE};
        for(JSONObject r:roots) for(JSONObject v:roots) for(int i:initials){
            Object expected=old.comment(r,v,i);
            Object[] args={r,v,i};
            check("commentCount277",expected,n.comment(r,v,i),args,false);
            if(n.helperComment!=null)check("commentCount277",expected,result(n.helperComment,r,v),args,true);
        }
    }
    public static void main(String[] args) throws Exception {
        if(args.length!=3)throw new IllegalArgumentException("old projected jar new projected jar helper-present true/false");
        try(Side old=new Side(args[0],false);Side n=new Side(args[1],Boolean.parseBoolean(args[2]))){
            rank(old,n);middle(old,n);intRules(old,n);count(old,n);
        }
        System.out.println("PASS actual DEX runtime logic parity: bridge="+bridgeChecks+" helper="+helperChecks+
            " expected null exception cases="+exceptionCases+" methods="+byMethod);
    }
}
