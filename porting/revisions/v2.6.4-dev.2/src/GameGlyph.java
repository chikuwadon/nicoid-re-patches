package e.e.a.internal.survival;

import android.graphics.Canvas;
import android.graphics.ColorFilter;
import android.graphics.Paint;
import android.graphics.PixelFormat;
import android.graphics.drawable.Drawable;

/** Instrument symbols drawn by the field manual, loot cards and HUD, without bitmap assets.
 * The silhouettes are semantic; colour is never the only distinction. */
final class GameGlyph extends Drawable {
    static final int SHOT=0,REAR=1,FAN=2,PIERCE=3,TRACK=4,ORBIT=5,HAMMER=6,CHAIN=7,SAT=8,SAW=9,
      FLAME=10,MINE=11,SPIKE=12,POOL=13,TURRET=14,BOLT=15,FIREBALL=16,ICE=17,VORTEX=18,PLASMA=19,
      LAND=20,WHEEL=21,STOMP=22,JUMP=23,BOOST=24,BEAM=25,BOOMERANG=26,WELL=27,SHIELD=28,DRONE=29,
      GEAR=30,UP=31,PLUS=32,STAR=33,FLAG=34,ENEMY=35,BIKE=36,LOCK=37,CODEX=38,FUSION=39;
    final Paint paint=new Paint(Paint.ANTI_ALIAS_FLAG);
    final int icon;
    GameGlyph(int icon,int color,int px){this.icon=icon;paint.setColor(color);paint.setStrokeCap(Paint.Cap.ROUND);paint.setStrokeJoin(Paint.Join.ROUND);setBounds(0,0,px,px);}
    public void draw(Canvas c){android.graphics.Rect r=getBounds();draw(c,paint,icon,r.exactCenterX(),r.exactCenterY(),Math.min(r.width(),r.height())*.42f);}
    public void setAlpha(int a){paint.setAlpha(a);invalidateSelf();}
    public void setColorFilter(ColorFilter cf){paint.setColorFilter(cf);invalidateSelf();}
    public int getOpacity(){return PixelFormat.TRANSLUCENT;}
    static int weapon(int i){return i>=0&&i<30?i:STAR;}
    static int passive(int i){return i<8?GEAR:i<14?BIKE:i<20?SHIELD:i<26?PLUS:STAR;}
    static int group(int n){return n==0?SHOT:n==1?UP:n==2?FUSION:n==3?GEAR:n==4?ENEMY:FLAG;}
    static void seg(Canvas c,Paint p,float x,float y,float a,float b){c.drawLine(x,y,a,b,p);}
    static void arrow(Canvas c,Paint p,float x,float y,float u,float v){seg(c,p,x,y,u,v);seg(c,p,u,v,u-(u-x)*.36f+(v-y)*.35f,v-(v-y)*.36f-(u-x)*.35f);seg(c,p,u,v,u-(u-x)*.36f-(v-y)*.35f,v-(v-y)*.36f+(u-x)*.35f);}
    static void ring(Canvas c,Paint p,float x,float y,float r){c.drawCircle(x,y,r,p);}
    static void draw(Canvas c,Paint p,int k,float cx,float cy,float radius){
        if(radius<=0)return;
        c.save();c.translate(cx,cy);c.scale(radius/10,radius/10);p.setStyle(Paint.Style.STROKE);p.setStrokeWidth(1.65f);
        switch(k){
        case SHOT:case REAR:case PIERCE:case BEAM:if(k==REAR)c.scale(-1,1);arrow(c,p,-7,0,8,0);
            if(k==PIERCE)seg(c,p,1,-7,1,7);if(k==BEAM){seg(c,p,-8,-4,1,-4);seg(c,p,-8,4,1,4);}break;
        case FAN:arrow(c,p,-6,0,7,-6);arrow(c,p,-6,0,9,0);arrow(c,p,-6,0,7,6);break;
        case TRACK:ring(c,p,2,-2,5);seg(c,p,-7,7,2,-2);seg(c,p,2,-9,2,-6);seg(c,p,6,-2,9,-2);break;
        case ORBIT:case SAT:case WELL:case PLASMA:ring(c,p,0,0,k==WELL?7:4);
            c.rotate(-32);c.drawOval(-9,-4,9,4,p);if(k==SAT)ring(c,p,7,-2,2);if(k==WELL)ring(c,p,0,0,2);if(k==PLASMA)seg(c,p,-9,0,-4,0);break;
        case HAMMER:c.rotate(35);c.drawRect(-6,-7,6,-2,p);seg(c,p,0,-2,0,9);break;
        case CHAIN:c.rotate(-38);c.drawOval(-8,-3,1,3,p);c.drawOval(-1,-3,8,3,p);break;
        case SAW:case GEAR:ring(c,p,0,0,5.6f);ring(c,p,0,0,2);for(int i=0;i<6;i++){seg(c,p,0,-5,k==SAW?2:0,-8);c.rotate(60);}break;
        case FLAME:case FIREBALL:seg(c,p,-6,4,-2,-4);seg(c,p,-2,-4,0,0);seg(c,p,0,0,4,-8);seg(c,p,4,-8,6,3);c.drawArc(-6,-2,6,9,0,180,false,p);if(k==FIREBALL)seg(c,p,-9,6,-5,2);break;
        case MINE:ring(c,p,0,1,5);seg(c,p,-7,7,7,7);seg(c,p,0,-4,3,-7);seg(c,p,5,-7,7,-8);break;
        case SPIKE:case STOMP:for(int i=-1;i<=1;i++){seg(c,p,i*5-2,6,i*5,-1);seg(c,p,i*5,-1,i*5+2,6);}if(k==STOMP)arrow(c,p,0,-9,0,-2);break;
        case POOL:case VORTEX:c.drawOval(-8,1,8,6,p);c.drawArc(-5,-4,6,4,190,220,false,p);if(k==VORTEX)c.drawArc(-6,-7,8,1,180,160,false,p);break;
        case TURRET:c.drawRect(-5,-3,4,3,p);seg(c,p,4,-2,9,-6);seg(c,p,-4,3,-7,8);seg(c,p,2,3,4,8);break;
        case BOLT:seg(c,p,2,-8,-4,1);seg(c,p,-4,1,3,0);seg(c,p,3,0,-2,8);break;
        case ICE:for(int i=0;i<3;i++){seg(c,p,0,-8,0,8);seg(c,p,0,-3,3,-6);seg(c,p,0,3,-3,6);c.rotate(60);}break;
        case LAND:case WHEEL:case BOOST:if(k!=LAND)c.rotate(-75);for(int i=0;i<3;i++){int a=3+i*3;c.drawArc(-a,-a,a,a,38,104,false,p);}break;
        case JUMP:case UP:arrow(c,p,0,7,0,-7);if(k==JUMP)c.drawArc(-8,-1,8,7,35,110,false,p);break;
        case BOOMERANG:seg(c,p,-8,1,0,-6);seg(c,p,0,-6,8,1);seg(c,p,8,1,1,-2);seg(c,p,1,-2,-8,1);break;
        case SHIELD:seg(c,p,-6,-6,0,-8);seg(c,p,0,-8,6,-6);seg(c,p,-6,-6,-5,3);seg(c,p,6,-6,5,3);seg(c,p,-5,3,0,8);seg(c,p,0,8,5,3);break;
        case DRONE:c.drawRect(-4,-2,4,3,p);seg(c,p,-9,-4,-2,-4);seg(c,p,2,-4,9,-4);seg(c,p,-6,-4,-4,0);seg(c,p,6,-4,4,0);break;
        case PLUS:seg(c,p,-6,0,6,0);seg(c,p,0,-6,0,6);break;
        case FLAG:seg(c,p,-5,8,-5,-8);seg(c,p,-5,-7,7,-7);seg(c,p,7,-7,3,-3);seg(c,p,3,-3,7,0);seg(c,p,7,0,-5,0);break;
        case ENEMY:c.drawArc(-7,-6,7,8,180,180,false,p);seg(c,p,-7,1,-7,6);seg(c,p,7,1,7,6);seg(c,p,-7,6,7,6);ring(c,p,-2,-1,.7f);ring(c,p,3,-1,.7f);break;
        case BIKE:ring(c,p,-5,4,3.7f);ring(c,p,6,4,3.7f);seg(c,p,-5,4,-1,-3);seg(c,p,-1,-3,3,4);seg(c,p,3,4,-5,4);seg(c,p,6,4,3,-6);seg(c,p,3,-6,6,-6);seg(c,p,-3,-4,0,-4);break;
        case LOCK:c.drawRect(-5,-1,5,6,p);c.drawArc(-3,-7,3,0,180,180,false,p);seg(c,p,-3,-4,-3,-1);seg(c,p,3,-4,3,-1);break;
        case CODEX:c.drawRect(-7,-6,7,7,p);seg(c,p,-3,-6,-3,7);seg(c,p,0,-2,4,-2);break;
        case FUSION:ring(c,p,-3,-2,4.5f);ring(c,p,3,-2,4.5f);seg(c,p,-3,4,0,8);seg(c,p,0,8,3,4);break;
        default:for(int i=0;i<4;i++){seg(c,p,0,-8,2,-2);seg(c,p,2,-2,8,0);c.rotate(90);}
        } c.restore();
    }
}
