package android.view;

public class Window {public int flags; public android.window.OnBackInvokedCallback back;
public android.window.OnBackInvokedDispatcher getOnBackInvokedDispatcher(){return new android.window.OnBackInvokedDispatcher(){public void registerOnBackInvokedCallback(int p,android.window.OnBackInvokedCallback c){back=c;}public void unregisterOnBackInvokedCallback(android.window.OnBackInvokedCallback c){if(back!=c)throw new AssertionError();back=null;}};}public void clearFlags(int f){flags&=~f;}public void addFlags(int f){flags|=f;}public void setLayout(int w,int h){}
public void setBackgroundDrawable(Object d){}}