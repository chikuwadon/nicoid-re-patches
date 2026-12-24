package android.view;

public class View {public static final int VISIBLE=0,GONE=8,INVISIBLE=4,IMPORTANT_FOR_ACCESSIBILITY_NO=2,IMPORTANT_FOR_ACCESSIBILITY_AUTO=0,IMPORTANT_FOR_ACCESSIBILITY_NO_HIDE_DESCENDANTS=4;final android.content.Context c;public int visible;public boolean focused=true;public View(android.content.Context c){this.c=c;}public interface Click{void call(View v);}public interface Touch{boolean call(View v,MotionEvent e);}Click click; public boolean performClick(){if(click!=null)click.call(this);return true;}public void setOnClickListener(Click l){click=l;}public void setOnTouchListener(Touch t){}public void setVisibility(int n){visible=n;}public boolean isShown(){return visible==0;}public boolean hasWindowFocus(){return focused;}public void onWindowFocusChanged(boolean b){focused=b;}protected void onConfigurationChanged(android.content.res.Configuration c){}public android.content.Context getContext(){return c;}public android.content.res.Resources getResources(){return c.getResources();}public static int width=720,height=400;public int getWidth(){return width;}public int getHeight(){return height;}public boolean onKeyDown(int n,KeyEvent e){return false;}public boolean onKeyUp(int n,KeyEvent e){return false;}public boolean onTouchEvent(MotionEvent e){return false;}protected void onDraw(android.graphics.Canvas c){}public void sendAccessibilityEvent(int x){}public int[] padding; public void setPadding(int a,int b,int c,int d){padding=new int[]{a,b,c,d};}
public int measured,measuredH;public Object bg,tag;public int a11y,minH;public CharSequence desc;public void setTag(Object o){tag=o;}public Object getTag(){return tag;}public int getPaddingTop(){return padding==null?0:padding[1];}public int getPaddingBottom(){return padding==null?0:padding[3];}public int getPaddingLeft(){return padding==null?0:padding[0];}public int getPaddingRight(){return padding==null?0:padding[2];}protected void onMeasure(int w,int h){measured=MeasureSpec.getSize(w);measuredH=MeasureSpec.getSize(h);}public static class MeasureSpec{public static final int AT_MOST=2<<30,EXACTLY=1<<30;public static int getSize(int x){return x&0x3fffffff;}public static int makeMeasureSpec(int s,int m){return s|m;}}
public ViewGroup.LayoutParams lp;public ViewGroup.LayoutParams getLayoutParams(){return lp;} public void setLayoutParams(ViewGroup.LayoutParams v){lp=v;}
public interface Layout {void call(View v,int l,int t,int r,int b,int ol,int ot,int orr,int ob);}public Layout changed;public void addOnLayoutChangeListener(Layout l){changed=l;}
public void setLongClickable(boolean b){}public boolean performLongClick(){return false;}public void onInitializeAccessibilityNodeInfo(android.view.accessibility.AccessibilityNodeInfo a){} public boolean performAccessibilityAction(int a,android.os.Bundle b){return false;}public WindowInsets onApplyWindowInsets(WindowInsets w){return w;}
public void setAlpha(float a){}public ViewPropertyAnimator animate(){return new ViewPropertyAnimator();}
public void setFocusable(boolean b){}
public void setClickable(boolean b){}
public void setBackgroundColor(int x){}
public void setBackground(Object x){bg=x;}
public void setContentDescription(CharSequence c){desc=c;}
public void setImportantForAccessibility(int i){a11y=i;}
public void setFitsSystemWindows(boolean b){}
public void requestFocus(){}
public void invalidate(){}
public void setStateListAnimator(Object a){}
public void setElevation(float a){}
public void setMinimumHeight(int a){minH=a;}
public void setMinimumWidth(int a){}}