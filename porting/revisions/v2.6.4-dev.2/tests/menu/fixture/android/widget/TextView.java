package android.widget;

public class TextView extends android.view.View {public int ink,sp;public android.graphics.drawable.Drawable startIcon;public String value="";public void setCompoundDrawablesRelative(android.graphics.drawable.Drawable a,android.graphics.drawable.Drawable b,android.graphics.drawable.Drawable c,android.graphics.drawable.Drawable d){startIcon=a;} public void setCompoundDrawablePadding(int n){}public void setText(CharSequence v){value=v.toString();}public TextView(android.content.Context c){super(c);}public void setTextSize(float x){sp=(int)x;}
public void setTextColor(int x){ink=x;}
public void setLetterSpacing(float x){}
public void setTypeface(android.graphics.Typeface x){}
public void setGravity(int g){}
public void setSingleLine(boolean b){}
public void setMinWidth(int x){}
public void setMinHeight(int x){}
public void setBackgroundTintList(android.content.res.ColorStateList x){}}