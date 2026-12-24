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
    boolean keyDown;
    float pointerY;
    long keyAt;
    private static final int A11Y_WHEELIE=0x04020001;
    private static final int SWIPE_PX=86; // Deliberately matches the effective v1.5.2 (raw physical pixels).
    private static final long LONG_JUMP_MS=180;
    InkTrack(Context c,Survival owner){super(c);this.owner=owner;setFocusable(true);setClickable(true);setLongClickable(true);
        setContentDescription("走行画面。タップでジャンプ、もう一度タップで2段ジャンプ。長押しを離すと高くジャンプ。接地中に上下へスワイプするとウィリーを切り替えます。");
        ink.setStrokeJoin(Paint.Join.ROUND);ink.setStrokeCap(Paint.Cap.ROUND);
    }
    void clearInput(){pointer=-1;keyDown=false;if(owner.run!=null)owner.run.hold(false);}
    private boolean ready(){return owner.playable();}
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
    @Override protected void onDraw(Canvas c){
        super.onDraw(c);c.drawColor(owner.surface);Run r=owner.run;if(r==null)return;
        float s=Math.min(getWidth()/720f,getHeight()/400f);if(s<=0)return;
        c.save();c.translate((getWidth()-720*s)*.5f,(getHeight()-400*s)*.5f);c.scale(s,s);c.clipRect(0,0,720,400);
        backdrop(c,r);ground(c,r);
        for(Run.Obj o:r.gems)if(o.live){pen(owner.accent,2.3f);diamond(c,o.x,o.y,Math.max(4,o.r*.72f));}
        for(Run.Obj o:r.shots)if(o.live)weapon(c,o,false);
        for(Run.Obj o:r.enemies)if(o.live)foe(c,r,o);
        for(Run.Obj o:r.enemyShots)if(o.live)hostile(c,r,o);
        rider(c,r);for(Run.Obj o:r.fx)if(o.live)weapon(c,o,true);
        c.restore();
    }
    void backdrop(Canvas c,Run r){
        pen(owner.faint,1.5f);if(r.world.night){circ(c,616,53,13);l(c,588,55,583,60);}else{circ(c,616,53,11);l(c,616,36,616,32);l(c,631,53,635,53);}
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
        int w=r.world.weather;if(w!=0){float f=(r.ticks%120)/120f;for(int i=0;i<10;i++){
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
        for(Run.Obj o:r.world.terrain)if(o.live){float x=o.x-o.r,y=o.y,w=2*o.r;
            pen(o.kind>=4?owner.danger:owner.ink,2.5f);
            switch(o.kind){
            case 0: l(c,x,y,x+w,y);l(c,x+4,y+5,x+w-4,y+5);break;
            case 1:tri(c,x,r.world.floor(x),x+w,r.world.floor(x+w)-14,x+w,r.world.floor(x+w));break;
            case 2:l(c,x,y,x+w,y);l(c,o.x-3,y,o.x+1,y+4);l(c,o.x+1,y+4,o.x-2,y+8);break;
            case 3:box(c,x,y,w,4);l(c,o.x-5,y+10,o.x+5,y+10);break;
            case 4:box(c,x,y,w,17);tri(c,x+3,y+14,o.x,y+3,x+w-3,y+14);break;
            default:circ(c,o.x,y,o.r);l(c,o.x-o.r*.45f,y-o.r*.3f,o.x+o.r*.28f,y+o.r*.4f);break;
            }
        }
    }
    void rider(Canvas c,Run r){
        c.save();c.translate(r.rx,r.ry);float angle=r.grounded&&r.world.wheelieActive()?-19:0;c.rotate(angle);
        int color=r.invuln>0&&(r.ticks/7&1)!=0?owner.ink:owner.accent;
        pen(color,2.5f);circ(c,-12,5,7.5f);circ(c,11,5,7.5f);
        tri(c,-12,5,-5,-7,0,5);tri(c,0,5,-5,-7,8,-6);l(c,8,-6,11,5);l(c,8,-6,6,-12);l(c,6,-12,12,-12);
        circ(c,-1,-21,4);l(c,-3,-17,-7,-9);l(c,-7,-9,0,-4);l(c,0,-4,-2,3);l(c,-3,-17,7,-12);
        if(r.invuln>0){pen(color,1);c.drawArc(-24,-30,23,20,190,145,false,ink);}c.restore();
    }
    void foe(Canvas c,Run r,Run.Obj o){
        float x=o.x,y=o.y,q=Math.max(4,o.r);
        int id=o.kind;if(id<0||id>=60)return;boolean warn=r.world.warning(o);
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
        if(warn){pen(owner.danger,2.5f);tri(c,x,y-q-18,x-7,y-q-6,x+7,y-q-6);l(c,x,y-q-14,x,y-q-11);
            float tx=r.world.targetX(o),ty=r.world.targetY(o);
            if(tx>=0&&tx<=720&&ty>=0&&ty<=400){pen(owner.danger,1.6f);circ(c,tx,ty,8);l(c,tx-11,ty,tx-4,ty);l(c,tx+4,ty,tx+11,ty);}
        }
    }
    void hostile(Canvas c,Run r,Run.Obj o){
        pen(owner.danger,2.4f);float x=o.x,y=o.y,q=Math.max(3,o.r);
        if(o.kind==2){l(c,0,y-q,x,y-q);l(c,0,y+q,x,y+q);}
        else if(o.kind==5){float fy=r.world.floor(x);l(c,x-11,0,x+5,fy*.55f);l(c,x+5,fy*.55f,x-4,fy*.55f);l(c,x-4,fy*.55f,x,fy);circ(c,x,fy,q);}
        else if(o.kind==3||o.kind==4)diamond(c,x,y,q);else{circ(c,x,y,q);l(c,x-q*.45f,y,x+q*.45f,y);}
    }
    void weapon(Canvas c,Run.Obj o,boolean fx){
        float x=o.x,y=o.y,q=Math.max(2,o.r);pen(owner.accent,fx?1.6f:2.2f);if(fx)ink.setAlpha(155);
        switch(o.mode){
        case 2:diamond(c,x,y,q);l(c,x-q*.5f,y,x+q*.5f,y);break;
        case 3:l(c,x,y,x+o.a,y+o.b);if(o.kind>=30){l(c,x,y+3,x+o.a,y+o.b+3);}break;
        case 4:case 8:circ(c,x,y,q);break;
        case 5:l(c,x-q,y,x+q,y);l(c,x-q*.5f,y-3,x+q*.5f,y-3);break;
        case 6:box(c,x-q,y-q*.5f,2*q,q);l(c,x,y,x+q*1.25f,y-q*.6f);break;
        case 7:c.drawArc(x-q,y-q,x+q,y+q,195,150,false,ink);break;
        case 9:l(c,x,y,x+o.a*.48f-4,y+o.b*.5f);l(c,x+o.a*.48f-4,y+o.b*.5f,x+o.a*.5f+4,y+o.b*.48f);l(c,x+o.a*.5f+4,y+o.b*.48f,x+o.a,y+o.b);break;
        case 10:circ(c,x,y,q);l(c,x,y-q,x+3,y-q-3);break;
        case 11:c.drawOval(x-q,y-q,x+q,y-q*.4f,ink);l(c,x-q,y-q*.7f,x,y+q);l(c,x+q,y-q*.7f,x,y+q);break;
        case 12:l(c,x-q,y-q*.6f,x+q,y);l(c,x+q,y,x-q,y+q*.6f);break;
        case 13:tri(c,x-q,y+3,x,y-q,x+q,y+3);break;
        default:if(Math.abs(o.vx)>5){float k=o.vx<0?-1:1;l(c,x-q*k,y,x+q*k,y);}else circ(c,x,y,q);break;
        }
    }
}
