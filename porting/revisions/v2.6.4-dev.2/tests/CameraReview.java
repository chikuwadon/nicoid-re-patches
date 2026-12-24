package e.e.a.internal.survival;
import android.graphics.Canvas;
import android.view.View;
import java.awt.image.BufferedImage;
import java.awt.Graphics2D;
import javax.imageio.ImageIO;
import java.io.File;
import java.util.Arrays;

/** Test-only Java2D raster adapter. Coordinate, label and occupancy assertions are not a phone
 * performance benchmark or Android screenshot. Both renderers consume the very same live-state object. */
public class CameraReview {
    static int count;
    static void ok(boolean p,String m){count++;if(!p)throw new AssertionError(m);}
    static long signature(Run r){
        long h=19;
        for(Run.Obj[] g:new Run.Obj[][]{r.shots,r.enemyShots,r.enemies,r.gems,r.fx,r.world.terrain})for(Run.Obj o:g){
            h=h*31+(o.live?1:0);h=h*31+o.age+o.serial+o.ttl;h=h*31+Float.floatToIntBits(o.x);
            h=h*31+Float.floatToIntBits(o.y);h=h*31+Float.floatToIntBits(o.hp)+Float.floatToIntBits(o.r);}
        return h*31+r.hp+r.ticks+r.level+r.xp+Float.floatToIntBits(r.distance);
    }
    static int[] extent(BufferedImage b,int color){
        int[] m={b.getWidth(),b.getHeight(),-1,-1};for(int y=0;y<b.getHeight();y++)for(int x=0;x<b.getWidth();x++)
            if(b.getRGB(x,y)==color){m[0]=Math.min(m[0],x);m[1]=Math.min(m[1],y);m[2]=Math.max(m[2],x);m[3]=Math.max(m[3],y);}return m;
    }
    static int rgb(Canvas c,int x,int y){return c.img.getRGB(x,y);}
    static boolean different(Canvas a,Canvas b){int w=a.img.getWidth(),h=a.img.getHeight();return !Arrays.equals(a.img.getRGB(0,0,w,h,null,0,w),b.img.getRGB(0,0,w,h,null,0,w));}
    public static void main(String[] args)throws Exception {
        Survival host=new Survival();InkTrack t=new InkTrack(new android.content.Context(),host);
        Run r=host.run=new Run(20261225L,0);
        Object before=args.length>0?Class.forName("e.e.a.internal.survival.InkTrackBefore").getDeclaredConstructor(android.content.Context.class,Survival.class).newInstance(new android.content.Context(),host):null;
        int[][] cases={{360,720},{1080,2110},{832,889},{320,640},{920,320},{720,400},{315,320},{180,430},{940,400}};
        for(int[] z:cases){int w=View.w=z[0],h=View.h=z[1];long sig=signature(r);
            Canvas c=new Canvas(w,h);t.onDraw(c);
            float lead=(t.right-r.rx)/250;ok(t.right>=480&&t.right<=720,"bounds");ok(t.left==0&&t.right-r.rx>=360,"fore/aft");
            ok(t.top<=r.ry-25&&t.bottom>=r.world.floor(r.rx)+10,"framing "+w+" "+h);
            ok(signature(r)==sig,"draw changed simulation");System.out.printf(java.util.Locale.ROOT,"viewport %dx%d width=%.1f scale=%.3f lead@250=%.3fs%n",w,h,t.right,t.scale,lead);
        }
        View.w=360;View.h=720;
        Canvas pulse=new Canvas(360,720);t.onDraw(pulse);
        // Route bracket also uses the accent: rider is the only exact accent above the physical ground.
        if(before!=null){
            Canvas a=new Canvas(360,720);before.getClass().getDeclaredMethod("onDraw",Canvas.class).invoke(before,a);
            int[] old=extent(a.img,host.accent);
            int lo=View.w,hi=-1;for(int y=0;y<(r.world.floor(r.rx)-t.top)*t.scale+4;y++)for(int x=0;x<View.w;x++)
                if(rgb(pulse,x,y)==host.accent){lo=Math.min(lo,x);hi=Math.max(hi,x);}
            float ratio=(hi-lo+1)/(float)(old[2]-old[0]+1);ok(ratio>=1.35f&&ratio<=1.8f,"rider ratio "+ratio);
            System.out.printf(java.util.Locale.ROOT,"isolated rider %d→%d px (%.2fx), exact accent pixels excluding route strip, 360x720 at rest%n",old[2]-old[0]+1,hi-lo+1,ratio);
            // A fixed-seed world after 195 running ticks; both frames from identical state, no edits.
            for(int i=0;i<195;i++)r.step();Canvas a2=new Canvas(360,720),b2=new Canvas(360,720);
            before.getClass().getDeclaredMethod("onDraw",Canvas.class).invoke(before,a2);t.onDraw(b2);
            BufferedImage both=new BufferedImage(720,720,BufferedImage.TYPE_INT_RGB);Graphics2D g=both.createGraphics();g.drawImage(a2.img,0,0,null);g.drawImage(b2.img,360,0,null);g.dispose();ImageIO.write(both,"png",new File(args[0]));
        }
        r=host.run=new Run(111,25);View.w=720;View.h=400;t.onDraw(new Canvas(720,400));
        for(int mode=1;mode<=13;mode++){
            Run.Obj o=new Run.Obj();o.reset(25,100,100,1);o.mode=mode;o.r=12;o.a=105;o.b=0;o.vx=4;o.ttl=30;
            Canvas a=new Canvas(225,180);a.drawColor(host.surface);t.weapon(a,o,false);
            Canvas clear=new Canvas(225,180);clear.drawColor(host.surface);ok(different(a,clear),"mode "+mode);
            if(mode==Combat.BEAM){ok(rgb(a,145,88)!=host.surface&&rgb(a,145,86)==host.surface,"exact cylinder upper bound");
                ok(rgb(a,145,111)!=host.surface&&rgb(a,145,113)==host.surface,"exact cylinder lower bound");
                ok(rgb(a,214,100)!=host.surface&&rgb(a,220,100)==host.surface,"beam cap");}
            if(mode==Combat.AREA||mode==Combat.BARRIER||mode==Combat.TRAIL||mode==Combat.SLASH||mode==Combat.VORTEX||mode==Combat.SPIKE){
                ok(rgb(a,100,88)!=host.surface&&rgb(a,100,85)==host.surface,"radius "+mode);}
        }
        for(int mode:new int[]{Combat.BULLET,Combat.ORBIT,Combat.RETURN}){
            Run.Obj o=new Run.Obj();o.reset(2,115,100,1);o.prevX=88;o.prevY=100;o.r=10;o.mode=mode;o.age=1;
            Canvas a=new Canvas(225,180);a.drawColor(host.surface);t.weapon(a,o,false);
            ok(rgb(a,98,91)!=host.surface&&rgb(a,98,88)==host.surface,"swept support "+mode);
        }
        long[] hashes=new long[7];for(int m=20;m<=26;m++){
            Run.Obj f=new Run.Obj();f.reset(0,150,185,m);f.power=19;f.age=4;f.mode=m;f.ttl=24;
            r.fx[0]=f;Canvas frame=new Canvas(720,400);t.onDraw(frame);int[] px=frame.img.getRGB(0,0,720,400,null,0,720);
            hashes[m-20]=Arrays.hashCode(px);for(int j=0;j<m-20;j++)ok(hashes[j]!=hashes[m-20],"indistinct signals "+m+"/"+(j+20));}
        // Fill all 120 cosmetic slots while an off-camera foe is targeting the rider. The danger
        // colour stays identical at both reticle and triangle for rich/reduced/system-reduced modes.
        r=host.run=new Run(200,10);View.w=360;View.h=720;
        Run.Obj e=r.world.spawnEnemy(23,643);e.mode=1;e.a=r.rx;e.b=r.ry;e.y=r.ry-28;
        for(int i=0;i<120;i++){Run.Obj f=r.fx[i];f.reset(0,r.rx+(i%11)*2,r.ry-i%7,i+1);f.mode=20+i%6;f.power=99;f.age=5;f.ttl=24;}
        Canvas a=new Canvas(360,720);t.onDraw(a);host.book.reduced=true;long sig=signature(r);Canvas b=new Canvas(360,720);t.onDraw(b);
        host.book.reduced=false;host.motionAllowed=false;Canvas z=new Canvas(360,720);t.onDraw(z);ok(!different(b,z),"OS and session reduction differ");
        int danger=0;for(int y=0;y<720;y++)for(int x=0;x<360;x++)if(rgb(a,x,y)==host.danger&&rgb(b,x,y)==host.danger)danger++;
        ok(danger>=12,"dropped mandatory warning");ok(different(a,b),"no visible effect of reducing FX");ok(signature(r)==sig,"reduced mode mutates state");
        // Separate renderer allocations from the deliberately allocating Java2D test adapter.
        Canvas sink=new Canvas(360,720);sink.noop=true;host.motionAllowed=true;
        for(int i=0;i<r.shots.length;i++){Run.Obj f=r.shots[i];f.reset(i%68,30+i%75*6,220+i%11*4,i+1);f.mode=i%13+1;f.r=8;f.a=95;f.b=12;}
        for(int i=0;i<60;i++)r.world.spawnEnemy(i,18+(i*11)%650);
        for(int i=0;i<10;i++)r.world.addTile(i,12+i*66);
        com.sun.management.ThreadMXBean bean=(com.sun.management.ThreadMXBean)java.lang.management.ManagementFactory.getThreadMXBean();
        if(bean.isThreadAllocatedMemorySupported()){bean.setThreadAllocatedMemoryEnabled(true);
            for(int i=0;i<1500;i++)t.onDraw(sink);
            long id=Thread.currentThread().getId(),first=bean.getThreadAllocatedBytes(id);
            for(int i=0;i<2048;i++)t.onDraw(sink);
            long delta=bean.getThreadAllocatedBytes(id)-first;ok(delta<=32,"per-frame renderer allocation "+delta);
            System.out.println("host warmed Java caller allocation, no-op graphics sink: "+delta+" bytes / 2048 draws, physical Skia/driver excluded");}
        System.out.println("PASS "+count+" renderer checks; saturation="+r.fx.length+", common danger pixels="+danger+"; headless SDK/UI/phone FPS unmeasured");
    }
}
