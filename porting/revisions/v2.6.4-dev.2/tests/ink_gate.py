"""Off-screen vector regression, not Android instrumentation or a GPU benchmark.
Run: python ink_gate.py SRC_DIR JAVA_HOME [output.png]. SRC_DIR holds the eight game Java files.
The production InkTrack and model run unchanged; minimal Android drawing calls map to Java2D.
"""
from pathlib import Path
import tempfile,sys,subprocess
from textwrap import dedent
src,jhome=Path(sys.argv[1]),Path(sys.argv[2])
out=Path(sys.argv[3]).resolve() if len(sys.argv)>3 else None
root=tempfile.TemporaryDirectory();tmp=Path(root.name);files=[]
def java(path,body):
 p=tmp/(path+'.java');p.parent.mkdir(exist_ok=True,parents=True);p.write_text('package '+path.rsplit('/',1)[0].replace('/','.')+';\n'+dedent(body));files.append(p)
java('android/content/Context','public class Context {}')
java('android/graphics/Color','public final class Color {}')
java('android/os/Bundle','public class Bundle {}')
java('android/os/SystemClock','public final class SystemClock {public static long uptimeMillis(){return 0;}}')
java('android/view/accessibility/AccessibilityNodeInfo','public class AccessibilityNodeInfo {public static class AccessibilityAction {public AccessibilityAction(int i,String s){}} public void addAction(AccessibilityAction a){}}')
java('android/view/View','''public class View { public static int w=720,h=400; public View(android.content.Context c){} public void setFocusable(boolean b){}public void setClickable(boolean b){} public void setLongClickable(boolean b){}public void setContentDescription(String s){} public boolean performClick(){return true;} public boolean performLongClick(){return false;}
public void onInitializeAccessibilityNodeInfo(android.view.accessibility.AccessibilityNodeInfo i){} public boolean performAccessibilityAction(int i,android.os.Bundle b){return false;}
public boolean onTouchEvent(MotionEvent e){return false;} public boolean onKeyUp(int k,KeyEvent e){return false;} public boolean onKeyDown(int k,KeyEvent e){return false;}public int getWidth(){return w;}public int getHeight(){return h;}protected void onDraw(android.graphics.Canvas c){} }''')
java('android/view/KeyEvent','public class KeyEvent {public static int KEYCODE_DPAD_CENTER=23,KEYCODE_SPACE=62,KEYCODE_ENTER=66,KEYCODE_BUTTON_A=96,KEYCODE_W=51;public int getRepeatCount(){return 0;}public boolean isCanceled(){return false;}}')
java('android/view/MotionEvent','''public class MotionEvent {public static final int ACTION_DOWN=0,ACTION_UP=1,ACTION_CANCEL=3,ACTION_POINTER_UP=6;
public int getActionMasked(){return 0;}public int getPointerId(int i){return 0;}public int getActionIndex(){return 0;}public float getY(int i){return 0;}public long getEventTime(){return 0;}public long getDownTime(){return 0;}}''')
java('android/graphics/Paint','''public class Paint {public static final int ANTI_ALIAS_FLAG=1;public enum Style{STROKE,FILL}public enum Cap{ROUND}public enum Join{ROUND}public float textSize=12;public void setTextSize(float f){textSize=f;}public float width=1;public int co=0xff000000;public Style style=Style.FILL; public Paint(int i){} public void setStyle(Style s){style=s;} public void setColor(int c){co=c;}public void setAlpha(int a){co=(co&0xffffff)|(a<<24);}public void setStrokeWidth(float f){width=f;}public void setStrokeJoin(Join j){}public void setStrokeCap(Cap c){} }''')
java('android/graphics/Path','''public class Path {final java.awt.geom.Path2D.Float p=new java.awt.geom.Path2D.Float();public void rewind(){p.reset();}public void moveTo(float x,float y){p.moveTo(x,y);}public void lineTo(float x,float y){p.lineTo(x,y);} public void close(){p.closePath();}}''')
java('android/graphics/Canvas','''import java.awt.*;import java.awt.geom.*;import java.awt.image.*;
public class Canvas {public boolean noop;public final BufferedImage img; Graphics2D g;final java.util.ArrayDeque<Graphics2D> s=new java.util.ArrayDeque<>();public Canvas(int w,int h){img=new BufferedImage(w,h,BufferedImage.TYPE_INT_RGB);g=img.createGraphics();g.setRenderingHint(RenderingHints.KEY_ANTIALIASING,RenderingHints.VALUE_ANTIALIAS_ON);}public void save(){if(noop)return;s.push(g);g=(Graphics2D)g.create();}public void restore(){if(noop)return;g.dispose();g=s.pop();}public void clipRect(int l,int t,int r,int b){if(noop)return;g.clipRect(l,t,r-l,b-t);}public void translate(float x,float y){if(noop)return;g.translate(x,y);}public void scale(float x,float y){if(noop)return;g.scale(x,y);}public void rotate(float a){if(noop)return;g.rotate(Math.toRadians(a));}
public void drawColor(int c){if(noop)return;g.setColor(new java.awt.Color(c,true));g.fillRect(0,0,img.getWidth(),img.getHeight());}
public void drawText(String t,float x,float y,Paint p){if(noop)return;g.setColor(new java.awt.Color(p.co,true));g.setFont(new Font("Dialog",Font.PLAIN,Math.max(1,(int)p.textSize)));g.drawString(t,x,y);}
public void drawText(char[] b,int off,int len,float x,float y,Paint p){if(noop)return;drawText(new String(b,off,len),x,y,p);}
void draw(Shape z,Paint p){if(!Double.isFinite(z.getBounds2D().getMinX())||!Double.isFinite(z.getBounds2D().getMaxY()))throw new AssertionError("non-finite geometry");g.setColor(new java.awt.Color(p.co,true));g.setStroke(new BasicStroke(p.width,BasicStroke.CAP_ROUND,BasicStroke.JOIN_ROUND));if(p.style==Paint.Style.FILL)g.fill(z);else g.draw(z);}
public void drawLine(float a,float b,float c,float d,Paint p){if(noop)return;draw(new Line2D.Float(a,b,c,d),p);}public void drawPath(Path z,Paint p){if(noop)return;draw(z.p,p);}public void drawRect(float a,float b,float c,float d,Paint p){if(noop)return;draw(new Rectangle2D.Float(a,b,c-a,d-b),p);}public void drawOval(float a,float b,float c,float d,Paint p){if(noop)return;draw(new Ellipse2D.Float(a,b,c-a,d-b),p);}public void drawCircle(float x,float y,float r,Paint p){if(noop)return;drawOval(x-r,y-r,x+r,y+r,p);}public void drawArc(float a,float b,float c,float d,float e,float f,boolean use,Paint p){if(noop)return;draw(new Arc2D.Float(a,b,c-a,d-b,-e,-f,use?Arc2D.PIE:Arc2D.OPEN),p);}
}''')
java('e/e/a/internal/survival/Survival','''final class Survival {public static boolean dark(int c){return (c&255)<120;}
static class Book {boolean reduced;}Book book=new Book();long clickAfter;boolean motionAllowed=true;Run run;int ink=0xffeaf5ef,accent=0xff78ddb4,faint=0xff42564d,surface=0xff10221a,danger=0xffffaf52;boolean playable(){return true;}}''')
java('e/e/a/internal/survival/InkRenderGate','''import android.graphics.Canvas;import java.awt.image.BufferedImage;import javax.imageio.ImageIO;import java.io.File;
public class InkRenderGate {
 public static void main(String[]args)throws Exception {
  Survival s=new Survival();InkTrack t=new InkTrack(new android.content.Context(),s);
  BufferedImage contact=new BufferedImage(720,800,BufferedImage.TYPE_INT_RGB);java.awt.Graphics2D out=contact.createGraphics();int samples=0;
  for(int ar=0;ar<16;ar++)for(int shape=0;shape<3;shape++){int w=shape==0?720:shape==1?360:920,h=shape==0?400:shape==1?720:320;
   android.view.View.w=w;android.view.View.h=h;s.run=new Run(134+ar,ar%30);Run r=s.run;r.area=ar;r.world.night=ar%2==1;r.world.weather=ar%5;r.ticks=200;
   if(ar%2==1){s.ink=0xff1d2522;s.surface=0xfffafaf8;s.accent=0xff006947;s.danger=0xff854200;s.faint=0xffaab7b0;}
   else{s.ink=0xffedf2ee;s.surface=ar%4==0?0xff000000:0xff122219;s.accent=0xff78ddb4;s.danger=0xffffaf52;s.faint=0xff506258;}
   for(int i=0;i<7;i++){Run.Obj e=r.world.spawnEnemy((ar*4+i)%60,240+i*57);if(e!=null){e.x=240+i*57;e.y=ar%2==0?280-i*8:185+(i%3)*29;e.mode=i==2?1:e.mode;e.a=150;e.b=r.world.floor(150);}}
   for(int i=0;i<6;i++){Run.Obj a=r.world.addTile(i,90+i*113);if(a==null)throw new AssertionError();}
   for(int i=0;i<13;i++){Run.Obj a=r.spawn(r.shots,i,90+i*40,175+(i%3)*18);a.mode=i+1;a.a=27;a.b=13;a.vx=6;a.r=i==3?15:6;}
   for(int i=0;i<7;i++){Run.Obj a=r.spawn(r.enemyShots,i,300+i*48,125);a.r=6;}
   Canvas c=new Canvas(w,h);t.onDraw(c);int accent=0,ink=0,danger=0;for(int y=0;y<h;y++)for(int x=0;x<w;x++){
    int rgb=c.img.getRGB(x,y);if(rgb==s.ink)ink++;if(rgb==s.accent)accent++;if(rgb==s.danger)danger++;
   }if(accent<7||danger<10||ink<25)throw new AssertionError("empty layer "+ar+"/"+shape+" "+accent+" "+danger+" "+ink);
   if(shape==0)out.drawImage(c.img,(ar%2)*360,(ar/2)*100,360,100,null);samples++;
  }out.dispose();if(args.length>0)ImageIO.write(contact,"png",new File(args[0]));System.out.println("48 vector scenes PASS: 16 areas x 3 sizes, RGB ink/accent/caution nonempty, physical SDK/Skia/GPU unverified");
 }
}''')
files += [src/(n+'.java') for n in ('InkTrack','Run','Combat','World','WorldDefs','Progress','Course')]
files.append(Path(__file__).with_name('CameraReview.java'))
baseline=Path(sys.argv[4]) if len(sys.argv)>4 else None
if baseline:
 p=tmp/'InkTrackBefore.java';p.write_text((baseline/'InkTrack.java').read_text().replace('InkTrack','InkTrackBefore'));files.append(p)
classes=tmp/'classes';classes.mkdir()
subprocess.run([str(jhome/'bin/javac'),'-encoding','UTF-8','--release','8','-Xlint:-options','-d',str(classes),*map(str,files)],check=True)
subprocess.run([str(jhome/'bin/java'),'-Xmx180m','-Djava.awt.headless=true','-cp',str(classes),'e.e.a.internal.survival.InkRenderGate',*([str(out)] if out else [])],check=True)

subprocess.run([str(jhome/'bin/java'),'-Xmx200m','-Djava.awt.headless=true','-cp',str(classes),'e.e.a.internal.survival.CameraReview',*([str(out.with_name('same-state-portrait.png'))] if baseline else [])],check=True)
