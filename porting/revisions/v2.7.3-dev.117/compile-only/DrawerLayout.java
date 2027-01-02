package androidx.drawerlayout.widget;
public class DrawerLayout extends android.view.ViewGroup {
    public DrawerLayout(android.content.Context c){super(c);}
    public interface d {
        void a(int state); void a(android.view.View drawer); void a(android.view.View drawer,float slide); void b(android.view.View drawer);
    }
    public void a(d listener){throw new AssertionError();}
    public boolean e(int gravity){throw new AssertionError();}
    public void onLayout(boolean changed,int l,int t,int r,int b){throw new AssertionError();}
    public static class LayoutParams extends android.view.ViewGroup.MarginLayoutParams {
        public int a;
        public LayoutParams(int width,int height){super(width,height);}
    }
}
