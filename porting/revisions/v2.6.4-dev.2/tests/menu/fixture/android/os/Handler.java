package android.os;

public class Handler {public static final java.util.Set<Runnable> pending=new java.util.HashSet<>();public Handler(Looper l){}public boolean postDelayed(Runnable r,long t){pending.add(r);return true;}public void removeCallbacks(Runnable r){pending.remove(r);}}