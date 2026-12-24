package e.e.a.internal.survival;

import android.content.Context;
import android.os.Bundle;
import android.os.SystemClock;
import android.view.accessibility.AccessibilityNodeInfo;
import android.graphics.Canvas;
import android.graphics.Color;
import android.graphics.Paint;
import android.graphics.Path;
import android.view.KeyEvent;
import android.view.MotionEvent;
import android.view.View;

/** No bitmap, audio, shader, per-frame allocation, timer or network resource. */
final class InkTrack extends View {
    final Survival owner;
    final Paint ink=new Paint(Paint.ANTI_ALIAS_FLAG);
    final Path path=new Path();
    int pointer=-1;
    // View-local scratch only: the simulator and its RNG are never changed by a camera/FX setting.
    float left,right,top,bottom,scale;
    private final float[] labelX=new float[7],labelY=new float[7];
    private final char[] digits=new char[12];
    private int labels;
    private boolean rich;
    final int ember,frost,volt;
    boolean keyDown;
    float pointerY;
    long keyAt;
    private static final int A11Y_WHEELIE=0x04020001;
    private static final int SWIPE_PX=86; // Deliberately matches the effective v1.5.2 (raw physical pixels).
    private static final long LONG_JUMP_MS=180;
    InkTrack(Context c,Survival owner){super(c);this.owner=owner;setFocusable(true);setClickable(true);setLongClickable(true);
        setContentDescription("走行画面。タップでジャンプ、もう一度タップで2段ジャンプ。長押しを離すと高くジャンプ。接地中に上下へスワイプするとウィリーを切り替えます。");
        boolean night=Survival.dark(owner.surface);
        ember=night?0xffffa05b:0xff9c3700;frost=night?0xff8bdcfc:0xff006283;volt=night?0xffffdc71:0xff806100;
        ink.setStrokeJoin(Paint.Join.ROUND);ink.setStrokeCap(Paint.Cap.ROUND);
    }
    void clearInput(){pointer=-1;keyDown=false;if(owner.run!=null)owner.run.hold(false);}
    private boolean ready(){return owner.playable()&&SystemClock.uptimeMillis()>=owner.clickAfter;}
    @Override public boolean performClick(){super.performClick();if(ready())owner.run.world.releaseJump(false);return true;}
    @Override public boolean performLongClick(){if(!ready())return false;owner.run.world.releaseJump(true);return true;}
    @Override public void onInitializeAccessibilityNodeInfo(AccessibilityNodeInfo info){
        super.onInitializeAccessibilityNodeInfo(info);
        info.addAction(new AccessibilityNodeInfo.AccessibilityAction(A11Y_WHEELIE,"ウィリーを切り替え"));
    }
    @Override public boolean performAccessibilityAction(int action,Bundle args){
        if(action==A11Y_WHEELIE){if(!ready()||!owner.run.grounded)return false;owner.run.world.toggleWheelie();return true;}
        return super.performAccessibilityAction(action,args);
    }
    @Override public boolean onTouchEvent(MotionEvent e){
        switch(e.getActionMasked()){
        case MotionEvent.ACTION_DOWN: if(!ready())return false;pointer=e.getPointerId(0);pointerY=e.getY(0);return true;
        case MotionEvent.ACTION_UP:
            if(pointer==e.getPointerId(0)&&ready()){
                float dy=Math.abs(e.getY(0)-pointerY);
                if(dy>=SWIPE_PX)owner.run.world.toggleWheelie();
                else if(e.getEventTime()-e.getDownTime()>=LONG_JUMP_MS)performLongClick();
                else performClick();
            }
            clearInput();return true;
        case MotionEvent.ACTION_CANCEL:clearInput();return true;
        case MotionEvent.ACTION_POINTER_UP:if(pointer==e.getPointerId(e.getActionIndex())) clearInput();return true;
        default:return pointer!=-1;
        }
    }
    private boolean jumpKey(int k){return k==KeyEvent.KEYCODE_DPAD_CENTER||k==KeyEvent.KEYCODE_SPACE||k==KeyEvent.KEYCODE_ENTER||k==KeyEvent.KEYCODE_BUTTON_A;}
    @Override public boolean onKeyDown(int k,KeyEvent e){if(ready()&&k==KeyEvent.KEYCODE_W){if(e.getRepeatCount()==0)owner.run.world.toggleWheelie();return true;}if(ready()&&jumpKey(k)){if(!keyDown&&e.getRepeatCount()==0){keyDown=true;keyAt=SystemClock.uptimeMillis();}return true;}return super.onKeyDown(k,e);}
    @Override public boolean onKeyUp(int k,KeyEvent e){if(jumpKey(k)&&keyDown){if(!e.isCanceled()&&ready()){if(SystemClock.uptimeMillis()-keyAt>=LONG_JUMP_MS)performLongClick();else performClick();}clearInput();return true;}return super.onKeyUp(k,e);}
    void pen(int color,float width){ink.setStyle(Paint.Style.STROKE);ink.setColor(color);ink.setStrokeWidth(width);}
    void fill(int color){ink.setStyle(Paint.Style.FILL);ink.setColor(color);}
    void l(Canvas c,float x,float y,float a,float b){c.drawLine(x,y,a,b,ink);}
    void circ(Canvas c,float x,float y,float r){if(r>0)c.drawCircle(x,y,r,ink);}
    void box(Canvas c,float x,float y,float w,float h){c.drawRect(x,y,x+w,y+h,ink);}
    void tri(Canvas c,float x,float y,float a,float b,float d,float f){path.rewind();path.moveTo(x,y);path.lineTo(a,b);path.lineTo(d,f);path.close();c.drawPath(path,ink);}
    void diamond(Canvas c,float x,float y,float r){path.rewind();path.moveTo(x,y-r);path.lineTo(x+r*.72f,y);path.lineTo(x,y+r);path.lineTo(x-r*.72f,y);path.close();c.drawPath(path,ink);}
    static float lens(int w,int h,float speed){
        // Common portrait/square lens preserves the rider's rear (x=0) and at least 360 units ahead.
        // At high speed widen, never zoom in. Landscape gets up to the full simulation width.
        float a=w/(float)Math.max(1,h),v=Math.max(0,Math.min(56,(speed-155)*.48f));
        return Math.min(720,480+v+Math.max(0,a-.8f)*220);
    }
    private static float bound(float v,float a,float b){return Math.max(a,Math.min(b,v));}
    @Override protected void onDraw(Canvas c){
        super.onDraw(c);c.drawColor(owner.surface);Run r=owner.run;if(r==null)return;
        int w=getWidth(),h=getHeight();if(w<=0||h<=0)return;
        float span=lens(w,h,r.speed),s=Math.min(w/span,h/315f);
        left=0;right=span;scale=s;
        boolean portrait=h>w*1.12f;
        // Make the HUD and course one composition. Use excess tall space for a genuinely useful
        // full-range course preview and a safe thumb area, not bigger badges or enlarged text.
        float ideal=portrait?Math.min(h*.61f,392*s):h*.78f;
        float center=r.world.floor(r.rx);
        float floorPx=Math.min(h-18*s,Math.max(0,ideal));
        if(!portrait)floorPx-=Math.max(0,center-r.ry-120)*s*.38f;
        float dy=bound(floorPx-center*s,32*s-r.ry*s,h-(center+17)*s);
        float ox=(w-span*s)*.5f;
        top=-dy/s;bottom=(h-dy)/s;
        rich=!owner.book.reduced&&owner.motionAllowed;
        labels=0;
        c.save();c.translate(ox,dy);c.scale(s,s);
        c.clipRect(0,(int)Math.floor(top),(int)Math.ceil(span),(int)Math.ceil(bottom));
        backdrop(c,r);ground(c,r);
        for(Run.Obj o:r.gems)if(o.live&&o.x+o.r>=left&&o.x-o.r<=right){
            if(rich&&o.mode==1){float dx=o.x-r.rx,dy0=o.y-r.ry;float k=10f/Math.max(1,(float)Math.sqrt(dx*dx+dy0*dy0));pen(owner.accent,1);l(c,o.x,o.y,o.x+dx*k,o.y+dy0*k);}
            pen(owner.accent,1.9f);diamond(c,o.x,o.y,Math.max(4,o.r*.83f));}
        for(Run.Obj o:r.shots)if(o.live&&(o.mode==Combat.BEAM||o.mode==Combat.BOLT||o.x+o.r>=left&&o.x-o.r<=right))weapon(c,o,false);
        for(Run.Obj o:r.fx)if(o.live&&o.x>=left-12&&o.x<=right+12&&o.mode<20)weapon(c,o,true);
        for(Run.Obj o:r.enemies)if(o.live&&o.x+o.r*1.6f>=left&&o.x-o.r*1.6f<=right)foe(c,r,o);
        rider(c,r);
        for(Run.Obj o:r.fx)if(o.live&&o.mode>=20&&o.x>=left-12&&o.x<=right+12)feedback(c,r,o);
        // Threats and their advance markers are not charged to the optional FX/label budget.
        terrain(c,r,true);
        for(Run.Obj o:r.enemies)if(o.live&&(r.world.warning(o)||o.rear>0&&o.age<=48))warning(c,r,o);
        for(Run.Obj o:r.enemyShots)if(o.live)hostile(c,r,o);
        if(portrait&&bottom>477){
            float survey=Math.min(bottom-44,Math.max(r.world.floor(r.rx)+112,bottom*.64f));
            route(c,r,span,survey);
            if(bottom-survey>137)controls(c,r,span,Math.min(bottom-21,survey+(bottom-survey)*.67f));
        }
        c.restore();
    }
    // Full-width compressed road survey in tall layouts. The bracket is the live camera, the triangle
    // is the rider, caps/diamonds mark actual terrain and enemies ahead, including beyond the zoom.
    void route(Canvas c,Run r,float span,float cy){
        float pad=18,k=(span-2*pad)/720f;
        float mapTop=cy-46,base=cy+29;
        fill(owner.ink);ink.setTextSize(15);c.drawText("走路予報",pad,mapTop-9,ink);
        pen(owner.faint,1.25f);l(c,pad,mapTop,span-pad,mapTop);
        path.rewind();for(int x=0;x<=720;x+=15){float xx=pad+x*k,yy=base+(r.world.floor(x)-300)*.33f;
            if(x==0)path.moveTo(xx,yy);else path.lineTo(xx,yy);}c.drawPath(path,ink);
        for(Run.Obj o:r.world.terrain)if(o.live&&o.x>=0&&o.x<=720){float xx=pad+o.x*k,yy=base+(o.y-300)*.33f;
            boolean threat=o.kind==4||o.kind==5||o.kind>=8;
            pen(threat?owner.danger:owner.ink,2);l(c,xx-o.r*k,yy,xx+o.r*k,yy);
            if(threat)tri(c,xx,yy-6,xx-3.4f,yy-1,xx+3.4f,yy-1);}
        // Place previews by real x/height. Horizontal aim markers are never drawn on the road.
        for(Run.Obj o:r.enemies)if(o.live&&o.x>=0&&o.x<=720){
            float xx=pad+o.x*k,yy=bound(base+(o.y-300)*.33f-3,mapTop+3,base+8);
            if(o.x<=right){pen(owner.faint,1.3f);circ(c,xx,yy,2.0f);}
            else{pen(owner.ink,1.8f);diamond(c,xx,yy,o.kind>=44?5:3.4f);}}
        fill(owner.accent);float xx=pad+r.rx*k,py=bound(base+(r.ry-300)*.33f-4,mapTop+3,base+6);
        tri(c,xx,py,xx-4,py-7,xx+4,py-7);
        float line=base+15;pen(owner.accent,1.6f);l(c,pad,line,pad+right*k,line);l(c,pad,line,pad,line-5);l(c,pad+right*k,line,pad+right*k,line-5);
    }
    void controls(Canvas c,Run r,float span,float y){
        // The whole canvas stays the gesture target. A thumb can rest here without covering the road.
        // These are an input legend and live state, not three additional buttons.
        float pad=18;pen(owner.faint,1.2f);l(c,pad,y-27,span-pad,y-27);
        fill(owner.ink);ink.setTextSize(14);c.drawText("タップ  ジャンプ",pad,y-4,ink);
        c.drawText("長押し  高く跳ぶ",span*.52f,y-4,ink);
        fill(owner.accent);c.drawText(r.world.wheelieActive()?"上下スワイプ  ウィリー解除":"上下スワイプ  ウィリー",pad,y+19,ink);
    }
    void backdrop(Canvas c,Run r){
        pen(owner.faint,1.5f);float sunX=right*.83f,sunY=top+Math.min(64,(300-top)*.22f);
        if(r.world.night){circ(c,sunX,sunY,13);l(c,sunX-28,sunY+2,sunX-33,sunY+7);}else{circ(c,sunX,sunY,11);l(c,sunX,sunY-17,sunX,sunY-21);l(c,sunX+15,sunY,sunX+20,sunY);}
        float offset=(r.distance*.65f)%150;int a=r.area;
        for(int i=-1;i<=5;i++){float x=i*150-offset,y=235+(i&1)*14;
            switch(a){
            case 0:case 4:case 6:case 8:case 14:
                l(c,x,y,x+61,y-54);l(c,x+61,y-54,x+150,y);if(a==6||a==4){l(c,x+48,y-43,x+65,y-39);l(c,x+65,y-39,x+70,y-45);}
                if(a==8){l(c,x+61,y-67,x+70,y-80);l(c,x+70,y-80,x+64,y-94);}if(a==14)circ(c,x+92,y-86,4+i+2);break;
            case 1:case 10:
                l(c,x+55,y,x+55,y-63);if(a==1){tri(c,x+55,y-100,x+24,y-50,x+83,y-50);}else{circ(c,x+55,y-66,23);l(c,x+89,y,x+99,y-27);}break;
            case 2:case 3:case 11:case 12:
                box(c,x+11,y-55,40,55);box(c,x+54,y-84,32,84);
                if(a==3||a==12){l(c,x+14,y-55,x+35,y-68);l(c,x+35,y-68,x+35,y-55);}
                if(a==11){l(c,x+23,y-55,x+36,y-37);l(c,x+36,y-37,x+28,y-24);}
                break;
            case 5:c.drawArc(x,y-38,x+155,y+42,190,150,false,ink);break;
            case 7:tri(c,x+23,0,x+54,58+(i&1)*21,x+84,0);break;
            case 9:case 13:c.drawArc(x,y-28,x+76,y+9,180,180,false,ink);c.drawArc(x+76,y-28,x+150,y+9,180,180,false,ink);if(a==13)tri(c,x+56,y+1,x+85,y+26,x+101,y+1);break;
            default:diamond(c,x+64,y-33,32);circ(c,x+118,y-54,13);
            }
        }
        int w=r.world.weather;if(w!=0&&rich){float f=(r.ticks%120)/120f;for(int i=0;i<10;i++){
            float x=(i*83+37+f*(w==1?29:65))%720,y=(i*37+f*(w==1?102:44))%245;
            if(w==2)circ(c,x,y,2);else if(w==1)l(c,x,y,x-4,y+12);else l(c,x,y,x+9+(i%3)*4,y-2);
        }}
    }
    void ground(Canvas c,Run r){
        pen(owner.ink,2.7f);path.rewind();
        for(int x=0;x<=720;x+=6){float y=r.world.floor(x);if(x==0)path.moveTo(x,y);else path.lineTo(x,y);}
        c.drawPath(path,ink);
        pen(owner.faint,1.3f);float shift=(r.distance*4)%35;
        for(float x=-shift;x<720;x+=35){float y=r.world.floor(x);l(c,x,y+5,x-9,y+14);}
        terrain(c,r,false);
    }
    void terrain(Canvas c,Run r,boolean urgent){
        for(Run.Obj o:r.world.terrain)if(o.live&&o.x+o.r>=left&&o.x-o.r<=right){
            boolean danger=o.kind==4||o.kind==5||o.kind>=8;if(urgent!=danger)continue;
            float x=o.x-o.r,y=o.y,w=2*o.r;
            pen(danger?owner.danger:owner.ink,2.5f);
            switch(o.kind){
            case 0: l(c,x,y,x+w,y);l(c,x+4,y+5,x+w-4,y+5);break;
            case 1:tri(c,x,r.world.floor(x),x+w,r.world.floor(x+w)-14,x+w,r.world.floor(x+w));break;
            case 2:l(c,x,y,x+w,y);l(c,o.x-3,y,o.x+1,y+4);l(c,o.x+1,y+4,o.x-2,y+8);break;
            case 3:box(c,x,y,w,4);l(c,o.x-5,y+10,o.x+5,y+10);break;
            case 4:box(c,x,y,w,17);tri(c,x+3,y+14,o.x,y+3,x+w-3,y+14);break;
            case 6:{int area=o.ttl-1;pen(owner.ink,1.6f);float yy=r.world.floor(o.x);
                l(c,x,yy-1,x+w,yy-1);
                for(float u=x+6;u<x+w-3;u+=13){if(area==3){l(c,u-3,yy+3,u+2,yy+6);l(c,u+2,yy+6,u-3,yy+9);}
                else if(area==5||area==10)c.drawArc(u-4,yy+3,u+5,yy+7,5,160,false,ink);else l(c,u-4,yy+8,u+2,yy+3);}break;}
            case 7:box(c,x,y-6,w,6);for(float u=x+4;u<x+w-6;u+=15)l(c,u,y-7,u+6,y-12);break;
            case 8:case 9:{boolean active=r.world.activeTile(o);
                if(!active){pen(owner.danger,1.5f);for(float u=x;u<x+w;u+=12)l(c,u,y,Math.min(u+6,x+w),y);}
                else if(o.kind==9){pen(owner.danger,7);l(c,x,y,x+w,y);pen(owner.surface,1.5f);l(c,x,y,x+w,y);}
                else{pen(owner.danger,2.2f);for(float u=x;u<x+w;u+=10){float e=Math.min(x+w,u+10);l(c,u,y+2,(u+e)*.5f,y);l(c,(u+e)*.5f,y,e,y+2);}
                    l(c,x,y,x,r.world.floor(x));l(c,x+w,y,x+w,r.world.floor(x+w));}
                break;}
            default:circ(c,o.x,y,o.r);l(c,o.x-o.r*.45f,y-o.r*.3f,o.x+o.r*.28f,y+o.r*.4f);break;
            }
        }
    }
    void rider(Canvas c,Run r){
        c.save();c.translate(r.rx,r.ry);float angle=r.grounded&&r.world.wheelieActive()?-19:0;c.rotate(angle);
        int color=r.invuln>0?owner.ink:owner.accent;
        fill(owner.surface);circ(c,-12,5,7.5f);circ(c,11,5,7.5f);
        pen(color,2.5f);circ(c,-12,5,7.5f);circ(c,11,5,7.5f);
        tri(c,-12,5,-5,-7,0,5);tri(c,0,5,-5,-7,8,-6);l(c,8,-6,11,5);l(c,8,-6,6,-12);l(c,6,-12,12,-12);
        circ(c,-1,-21,4);l(c,-3,-17,-7,-9);l(c,-7,-9,0,-4);l(c,0,-4,-2,3);l(c,-3,-17,7,-12);
        if(r.invuln>0){pen(color,1);c.drawArc(-24,-30,23,20,190,145,false,ink);}c.restore();
    }
    void foe(Canvas c,Run r,Run.Obj o){
        float x=o.x,y=o.y,q=Math.max(4,o.r);
        int id=o.kind;if(id<0||id>=60)return;
        pen(!r.world.canHit(o)?owner.faint:owner.ink,id>=50?3.4f:2.4f);
        if(id<12){if(id==3||id==7)circ(c,x,y,q);else if(id==6||id==8)c.drawOval(x-q,y-q*.5f,x+q,y+q*.5f,ink);else c.drawArc(x-q,y-q,x+q,y+q,174,200,false,ink);
            l(c,x-q,y+q*.2f,x+q,y+q*.2f);l(c,x-q*.6f,y+q*.2f,x-q*.88f,y+q*.55f);l(c,x+q*.45f,y+q*.2f,x+q*.7f,y+q*.55f);}
        else if(id<22||id==33||id==46||id==58){diamond(c,x,y,q*.7f);tri(c,x,y,x-q*1.5f,y-q*.73f,x-q,y+q*.23f);tri(c,x,y,x+q*1.5f,y-q*.73f,x+q,y+q*.23f);}
        else if(id<30||id==47){box(c,x-q*.7f,y-q*.65f,q*1.5f,q*1.3f);l(c,x-q*.5f,y,x-q*1.33f,y-q*.2f);circ(c,x+q*.3f,y,q*.2f);}
        else if(id<36){tri(c,x-q,y-q*.8f,x+q,y-q*.8f,x,y+q);l(c,x-q*.67f,y-q*.45f,x+q*.67f,y-q*.45f);}
        else if(id<44){diamond(c,x,y,q);circ(c,x,y,q*.3f);}
        else if(id<50){box(c,x-q,y-q*.65f,q*2,q*1.3f);tri(c,x-q*.5f,y-q*.7f,x,y-q*1.32f,x+q*.5f,y-q*.7f);}
        else {int n=(id-50)%3;if(n==0)diamond(c,x,y,q);else if(n==1)circ(c,x,y,q);else box(c,x-q,y-q*.7f,2*q,1.4f*q);
            tri(c,x-q,y-q*.25f,x-q*1.28f,y-q*1.13f,x-q*.4f,y-q*.6f);tri(c,x+q,y-q*.25f,x+q*1.28f,y-q*1.13f,x+q*.4f,y-q*.6f);}
        pen(owner.ink,1.5f);for(int j=0;j<1+id%3;j++){float u=x-q*.44f+j*q*.27f;l(c,u,y-q*.3f,u+1,y-q*.12f);}
        if(o.kind>=44&&o.power>0){float y0=y-q-5,w=Math.min(56,2*q);
            pen(owner.faint,2.7f);l(c,x-w/2,y0,x+w/2,y0);pen(owner.ink,2.7f);l(c,x-w/2,y0,x-w/2+w*bound(o.hp/o.power,0,1),y0);}
        if(o.opening>0){ // Broken shield: a real counterattack window, not a stun or outgoing warning.
            pen(owner.accent,2);float u=y-q-14;
            l(c,x-8,u-3,x-8,u+2);l(c,x-8,u+2,x-4,u+5);
            l(c,x+8,u-3,x+8,u+2);l(c,x+8,u+2,x+4,u+5);}
        if(o.slow>0){pen(frost,1.6f);l(c,x-q*.32f,y,x+q*.32f,y);l(c,x,y-q*.32f,x,y+q*.32f);}
        if(o.dot>0){pen(ember,1.6f);l(c,x+q*.44f,y+1,x+q*.44f-2,y-4);l(c,x+q*.44f-2,y-4,x+q*.44f+1,y-8);}
    }
    void warning(Canvas c,Run r,Run.Obj o){
        float x=o.x,y=o.y,q=Math.max(4,o.r);
        if(o.rear>0&&o.age<=48){pen(owner.danger,2.5f);l(c,3,y-7,10,y);l(c,10,y,3,y+7);}
        if(r.world.warning(o)){x=bound(x,left+9,right-9);pen(owner.danger,2.5f);tri(c,x,y-q-18,x-7,y-q-6,x+7,y-q-6);l(c,x,y-q-14,x,y-q-11);
            float tx=r.world.targetX(o),ty=r.world.targetY(o);
            if(tx>=left&&tx<=right&&ty>=top&&ty<=bottom){pen(owner.danger,1.6f);circ(c,tx,ty,8);l(c,tx-11,ty,tx-4,ty);l(c,tx+4,ty,tx+11,ty);}
        }
    }
    void hostile(Canvas c,Run r,Run.Obj o){
        pen(owner.danger,2.4f);float x=o.x,y=o.y,q=Math.max(3,o.r);
        if(o.kind==2){l(c,0,y-q,x,y-q);l(c,0,y+q,x,y+q);}
        else if(o.kind==5){float fy=r.world.floor(x);circ(c,x,fy,q);if(rich){pen(owner.danger,1);l(c,x-5,fy-32,x+1,fy-22);l(c,x+1,fy-22,x-3,fy-22);l(c,x-3,fy-22,x,fy-14);}}
        else if(o.kind==3||o.kind==4)diamond(c,x,y,q);else{circ(c,x,y,q);l(c,x-q*.45f,y,x+q*.45f,y);}
    }
    void weapon(Canvas c,Run.Obj o,boolean fx){
        float x=o.x,y=o.y,q=Math.max(1,o.r);
        int base=o.kind>=60?-1:o.kind%30;
        int color=(base==10||base==16||o.kind==63)?ember:(base==17||o.kind==62&&o.mode!=9)?frost:(base==15||o.mode==9)?volt:owner.accent;
        pen(color,fx?1.5f:2);if(fx)ink.setAlpha(146);
        if(!fx&&o.age>0&&(o.mode==Combat.BULLET||o.mode==Combat.ORBIT||o.mode==Combat.RETURN)){
            // Exactly the endpoints and contact radius consumed by the swept collision this tick.
            pen(color,2*q);ink.setAlpha(rich?74:49);l(c,o.prevX,o.prevY,x,y);pen(color,2);
        }
        // The outer line is the active support (radius, or segment + radius for beams).
        switch(o.mode){
        case Combat.BEAM:
            pen(color,q*2);ink.setAlpha(rich?125:170);l(c,x,y,x+o.a,y+o.b);
            pen(color,Math.max(1.7f,q*.76f));l(c,x,y,x+o.a,y+o.b);
            if(rich){pen(owner.surface,Math.max(.7f,q*.24f));l(c,x,y,x+o.a,y+o.b);}
            break;
        case Combat.ORBIT:{
            if(rich&&o.age>0){pen(color,1.5f);ink.setAlpha(100);circ(c,o.prevX,o.prevY,q*.76f);}
            pen(color,2);circ(c,x,y,q);diamond(c,x,y,q*.73f);break;}
        case Combat.BOLT:{
            float ex=x+o.a,ey=y+o.b,mx=x+o.a*.53f,my=y+o.b*.53f;
            float d=Math.max(1,(float)Math.sqrt(o.a*o.a+o.b*o.b)),px=-o.b/d,py=o.a/d;
            pen(color,2.5f);l(c,x,y,mx+4*px,my+4*py);l(c,mx+4*px,my+4*py,mx-3*px,my-3*py);l(c,mx-3*px,my-3*py,ex,ey);
            if(rich){pen(color,1.4f);l(c,mx,my,mx+9*px+.10f*o.a,my+9*py+.10f*o.b);}
            circ(c,ex,ey,Math.max(2,q*.69f));break;}
        case Combat.AREA:case Combat.SLASH:case Combat.BARRIER:case Combat.VORTEX:{
            pen(color,o.mode==Combat.BARRIER?2.2f:1.5f);ink.setAlpha(175);circ(c,x,y,q);
            if(o.mode==Combat.BARRIER){if(o.last<=0){pen(color,2.5f);c.drawArc(x-q,y-q,x+q,y+q,208,66,false,ink);}break;}
            if(o.mode==Combat.AREA&&rich){float k=q*(.2f+.78f*(o.age%20)/20f);c.drawArc(x-k,y-k,x+k,y+k,195,154,false,ink);}
            else if(o.mode==Combat.VORTEX||o.mode==Combat.SLASH){float k=.69f*q;
                c.drawArc(x-k,y-k,x+k,y+k,o.mode==Combat.SLASH?225:(rich?o.age*6:35),o.mode==Combat.SLASH?124:256,false,ink);}
            break;}
        case Combat.TRAIL:case Combat.SPIKE:{
            pen(color,1.3f);ink.setAlpha(142);circ(c,x,y,q);pen(color,2);
            if(o.mode==Combat.SPIKE)tri(c,x-q*.7f,y+q*.45f,x,y-q,x+q*.7f,y+q*.45f);
            else{float sway=rich?((o.age%14)-7)*.26f:0;
                l(c,x-q*.71f,y+q*.26f,x-q*.34f+sway,y-q*.66f);l(c,x-q*.34f+sway,y-q*.66f,x,y+q*.15f);
                l(c,x,y+q*.15f,x+q*.25f+sway,y-q*.47f);if(rich)circ(c,x+q*.61f,y-q*.39f,1.5f);}
            break;}
        case Combat.SUMMON:box(c,x-q*.76f,y-q*.54f,q*1.52f,q*1.08f);l(c,x,y,x+q*.92f,y-q*.25f);break;
        case Combat.MINE:circ(c,x,y,q);l(c,x-2,y-q*.55f,x+2,y-q*.55f);break;
        case Combat.RETURN:c.drawArc(x-q,y-q,x+q,y+q,o.vx<0?95:-85,175,false,ink);l(c,x,y-q*.64f,x,y+q*.64f);break;
        default:if(base==17){diamond(c,x,y,q);l(c,x,y-q*.65f,x,y+q*.65f);}
            else if(base==16){circ(c,x,y,q);if(rich)l(c,x-q*.2f,y-q*.15f,x-q*.74f,y+q*.36f);}
            else{float dx=o.vx,dy=o.vy,d=Math.max(1,(float)Math.sqrt(dx*dx+dy*dy));
                if(rich&&o.age>0){pen(color,1.4f);ink.setAlpha(125);l(c,o.prevX,o.prevY,x,y);}
                pen(color,2);circ(c,x,y,q);l(c,x-.68f*q*dx/d,y-.68f*q*dy/d,x+.68f*q*dx/d,y+.68f*q*dy/d);}break;
        }
    }
    private void feedback(Canvas c,Run r,Run.Obj f){
        float x=f.x,y=f.y,k=f.age/(float)Math.max(1,f.ttl);
        int color=f.mode==24?owner.danger:f.mode==21?volt:f.mode==22?frost:owner.accent;
        if(f.mode==23){pen(owner.ink,2);float n=rich?4+7*k:5;
            for(int i=-1;i<=1;i+=2){l(c,x+i*n,y-n,x+i*(n+3),y-n-3);l(c,x+i*n,y+n,x+i*(n+3),y+n+2);}return;}
        if(f.mode==25){pen(owner.accent,1.8f);diamond(c,x,y-6-(rich?k*8:0),3.7f);return;}
        if(f.mode==24){pen(color,2.5f);c.drawArc(r.rx-23,r.ry-28,r.rx+23,r.ry+18,183,94,false,ink);}
        else if(f.age<9){pen(color,2);if(f.mode==21)diamond(c,x,y,8);else if(f.mode==22)l(c,x-4,y+3,x+4,y-3);else{l(c,x-5,y-3,x-1,y);l(c,x+1,y,x+5,y-3);}}
        // Labels are bounded/separated and never cover the hazard pass. No formatted strings per frame.
        if(labels>=(rich?6:2))return;
        y-=17+(rich?k*9:0);x=bound(x,left+4,right-28);
        for(int i=0;i<labels;i++)if(Math.abs(labelX[i]-x)<28&&Math.abs(labelY[i]-y)<11)return;
        labelX[labels]=x;labelY[labels++]=y;int n=Math.max(1,Math.round(f.power)),i=digits.length;
        do{digits[--i]=(char)('0'+n%10);n/=10;}while(n>0&&i>1);
        if(f.mode==26)digits[--i]='+';else if(f.mode==21)digits[--i]='!';else if(f.mode==24)digits[--i]='−';
        ink.setTextSize(f.mode==21?13:11);pen(owner.surface,2.5f);c.drawText(digits,i,digits.length-i,x,y,ink);
        fill(color);c.drawText(digits,i,digits.length-i,x,y,ink);
    }
}
