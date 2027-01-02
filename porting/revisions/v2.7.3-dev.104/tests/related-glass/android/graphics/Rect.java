package android.graphics;
public class Rect {public int left,top,right,bottom;public Rect(){} public Rect(int l,int t,int r,int b){set(l,t,r,b);}
 public void set(int l,int t,int r,int b){left=l;top=t;right=r;bottom=b;}
 public void set(Rect x){set(x.left,x.top,x.right,x.bottom);}
 public int width(){return right-left;}public int height(){return bottom-top;}
 public boolean intersect(Rect x){int a=Math.max(left,x.left),b=Math.max(top,x.top),c=Math.min(right,x.right),d=Math.min(bottom,x.bottom);if(a>=c||b>=d)return false;set(a,b,c,d);return true;}
 public boolean equals(Object o){if(!(o instanceof Rect))return false;Rect x=(Rect)o;return x.left==left&&x.top==top&&x.right==right&&x.bottom==bottom;}}