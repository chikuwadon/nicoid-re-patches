package android.view; import java.util.ArrayList;
public class ViewGroup extends View {public final ArrayList<View> children=new ArrayList<>();
public static class LayoutParams{} public int indexOfChild(View v){return children.indexOf(v);} public void add(View v){children.add(v);v.parent=this;}public int getChildCount(){return children.size();}public View getChildAt(int i){return children.get(i);}
public View findViewById(int n){if(id==n)return this;for(View c:children){View r=c.findViewById(n);if(r!=null)return r;}return null;}
public View findViewWithTag(Object n){if(n.equals(tag))return this;for(View c:children){View r=c.findViewWithTag(n);if(r!=null)return r;}return null;}}