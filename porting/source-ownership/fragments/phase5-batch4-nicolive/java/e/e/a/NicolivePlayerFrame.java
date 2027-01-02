package e.e.a;

import android.content.Context;
import android.graphics.*;
import android.view.*;
import android.widget.*;

/** One surface; buttons receive taps, while the popup's picture receives drag/pinch. */
final class NicolivePlayerFrame extends FrameLayout {
 final TextureView video;
 final NicoliveCommentsView comments;
 final LinearLayout bottom,top;
 final ImageButton play;ImageButton cc,reconnect,popout;Boolean lastComments;
 final TextView live;
 final boolean popup;
 final ScaleGestureDetector scale;
 final int touchSlop;
 NicoliveService owner;
 float ratio=16f/9,downX,downY;
 int originX,originY;
 boolean pictureTouch,dragging,resizing,pinched,compact,cornerResize,cornerLeft,cornerTop;
 int cornerWidth,cornerX,cornerY;
 Runnable pendingTap;
 final PopupTouchPolicy125.State tapPolicy=new PopupTouchPolicy125.State();
 private Matrix resizeMatrix254;
 Boolean lastPlaying;
 final Runnable hideControls=new Runnable(){public void run(){if(owner!=null&&owner.playRequested()&&!dragging&&!resizing)((View)bottom).setVisibility(GONE);}};

 NicolivePlayerFrame(final Context c,boolean pop){
  super(c);popup=pop;touchSlop=ViewConfiguration.get(c).getScaledTouchSlop();setBackgroundColor(Color.BLACK);setClickable(true);
  video=new TextureView(c);addView(video,new FrameLayout.LayoutParams(-1,-1));
  comments=new NicoliveCommentsView(c);addView(comments,new FrameLayout.LayoutParams(-1,-1));
  top=NicoliveUi.row(c);bottom=NicoliveUi.row(c);bottom.setBackgroundColor(0xb0000000);
  addView(bottom,new FrameLayout.LayoutParams(-1,NicoliveUi.dp(c,36),Gravity.BOTTOM));
  play=NicoliveUi.icon(c,"pause","一時停止");play.setImageDrawable(new NicoliveUi.Glyph("pause",Color.WHITE));bottom.addView(play);
  play.setOnClickListener(v->{if(owner!=null){if(owner.playRequested())owner.pause();else owner.resume();revealControls();}});
  live=NicoliveUi.text(c,"LIVE",12);live.setGravity(Gravity.CENTER);live.setPadding(NicoliveUi.dp(c,4),0,NicoliveUi.dp(c,4),0);live.setContentDescription("最新の再生位置へ戻る");live.setTextColor(NicoliveUi.videoAccent(c));live.setTextSize(12);live.setSingleLine(true);live.setMinWidth(0);live.setMinimumWidth(0);
  bottom.addView(live,new LinearLayout.LayoutParams(0,-1,1));live.setOnClickListener(v->{if(owner!=null){owner.goLive();revealControls();}});
  if(!pop){
   cc=NicoliveUi.icon(c,"comments","コメント表示");cc.setImageDrawable(new NicoliveUi.Glyph("comments",Color.WHITE));bottom.addView(cc);
   cc.setOnClickListener(v->{if(owner!=null){owner.toggleComments();revealControls();}});
  }
  if(!pop){reconnect=NicoliveUi.icon(c,"refresh","再接続");reconnect.setImageDrawable(new NicoliveUi.Glyph("refresh",Color.WHITE));bottom.addView(reconnect);reconnect.setOnClickListener(v->{if(owner!=null)owner.reconnect();});popout=NicoliveUi.icon(c,"popup","ポップアップ");popout.setImageDrawable(new NicoliveUi.Glyph("popup",Color.WHITE));bottom.addView(popout);popout.setOnClickListener(v->{if(c instanceof NicoliveActivity)((NicoliveActivity)c).popup();});fullscreen(false);}
  ImageButton expand=NicoliveUi.icon(c,"expand",pop?"通常画面へ":"全画面");expand.setImageDrawable(new NicoliveUi.Glyph("expand",Color.WHITE));bottom.addView(expand);
  expand.setOnClickListener(v->{if(owner==null)return;if(popup)owner.returnToActivity();else if(c instanceof NicoliveActivity)((NicoliveActivity)c).toggleFullscreen();});
  ImageButton last=NicoliveUi.icon(c,pop?"close":"settings",pop?"再生を終了":"画質と表示設定");last.setImageDrawable(new NicoliveUi.Glyph(pop?"close":"settings",Color.WHITE));bottom.addView(last);
  last.setOnClickListener(v->{if(owner==null)return;if(popup)owner.stopPlayback();else if(c instanceof NicoliveActivity)((NicoliveActivity)c).playerSettings();});
  for(int i=0;i<bottom.getChildCount();i++){View child=bottom.getChildAt(i);if(child instanceof ImageButton){child.setLayoutParams(new LinearLayout.LayoutParams(NicoliveUi.dp(c,40),NicoliveUi.dp(c,36)));child.setPadding(NicoliveUi.dp(c,8),NicoliveUi.dp(c,6),NicoliveUi.dp(c,8),NicoliveUi.dp(c,6));}}
  if(pop){
   top.setGravity(Gravity.TOP|Gravity.CENTER_HORIZONTAL);top.setPadding(0,NicoliveUi.dp(c,5),0,0);
   View handle=new View(c);handle.setBackgroundColor(NicoliveUi.videoAccent(c));top.addView(handle,new LinearLayout.LayoutParams(NicoliveUi.dp(c,32),NicoliveUi.dp(c,2)));
   addView(top,new FrameLayout.LayoutParams(-1,NicoliveUi.dp(c,14),Gravity.TOP));
   setContentDescription("映像をドラッグして移動、ピンチでサイズ変更");
  }
  scale=new ScaleGestureDetector(c,new ScaleGestureDetector.SimpleOnScaleGestureListener(){
   public boolean onScaleBegin(ScaleGestureDetector d){resizing=true;pinched=true;return true;}
   public boolean onScale(ScaleGestureDetector d){if(owner!=null&&owner.popupParams!=null)owner.scalePopup(d.getScaleFactor(),d.getFocusX(),d.getFocusY());return true;}
  });
  scale.setQuickScaleEnabled(false);scale.setStylusScaleEnabled(false);
  video.addOnLayoutChangeListener((v,l,t,r,b,ol,ot,or,ob)->transform());
 }

 void fullscreen(boolean full){if(reconnect!=null)((View)reconnect).setVisibility(full?VISIBLE:GONE);if(popout!=null)((View)popout).setVisibility(full?VISIBLE:GONE);}
 void aspect(float value){ratio=value>0?value:16f/9;transform();}
 void transform(){int w=video.getWidth(),h=video.getHeight();if(w==0||h==0)return;float box=w/(float)h;Matrix m=resizeMatrix254;if(m==null){m=new Matrix();resizeMatrix254=m;}float r=ratio;if(box>r)m.setScale(r/box,1,w/2f,h/2f);else m.setScale(1,box/r,w/2f,h/2f);video.setTransform(m);}
 void compact(boolean value){compact=value;if(value){comments.setVisibility(VISIBLE);((View)bottom).setVisibility(GONE);((View)top).setVisibility(GONE);setClickable(false);video.setClickable(false);}}
 void revealControls(){((View)bottom).setVisibility(VISIBLE);removeCallbacks(hideControls);if(owner!=null&&owner.playRequested())postDelayed(hideControls,3000);updateControls();}
 void updateControls(){
  if(owner==null)return;if(compact){((View)bottom).setVisibility(GONE);return;}boolean playing=owner.playRequested();
  if(lastPlaying==null||lastPlaying!=playing){
   ((View)play).setContentDescription(playing?"一時停止":"再生");NicoliveUi.actionGlyph272(play,new NicoliveUi.Glyph(playing?"pause":"play",Color.WHITE));lastPlaying=playing;
   ((View)bottom).setVisibility(VISIBLE);removeCallbacks(hideControls);if(playing)postDelayed(hideControls,3000);
  }
  if(cc!=null&&(lastComments==null||lastComments!=owner.commentVisible)){lastComments=owner.commentVisible;((View)cc).setSelected(owner.commentVisible);((View)cc).setContentDescription(owner.commentVisible?"コメントを非表示":"コメントを表示");ImageButton button=cc;boolean visible;NicoliveUi.Glyph glyph=new NicoliveUi.Glyph(owner.commentVisible?"comments":"comments-off",(visible=owner.commentVisible)?NicoliveUi.videoAccent(getContext()):Color.WHITE);NicoliveUi.actionGlyph272(button,glyph);IconMotion265.state(button,IconMotion265.COMMENTS,visible?1:0);}
  if(((View)bottom).getVisibility()!=VISIBLE)return;
  String label=owner.terminal?"放送終了":playing?"• LIVE":"一時停止";
  if(playing&&owner.program!=null&&owner.program.begin>0&&(!popup||getWidth()>=NicoliveUi.dp(getContext(),260)))label+=" "+NicoliveUi.time(Math.max(0,System.currentTimeMillis()/1000-owner.program.begin));
  if(!label.contentEquals(live.getText()))live.setText(label);
 }

 @Override public boolean dispatchTouchEvent(MotionEvent event){
  if(!popup)return super.dispatchTouchEvent(event);
  FloatingInertia.observe(this,event);
  int action=event.getActionMasked();
  if(action==0){
   if(pendingTap!=null){removeCallbacks(pendingTap);pendingTap=null;}
   dragging=resizing=pinched=cornerResize=false;
   downX=event.getRawX();downY=event.getRawY();
   if(owner!=null&&owner.popupParams!=null){originX=owner.popupParams.x;originY=owner.popupParams.y;}
   pictureTouch=((View)bottom).getVisibility()!=VISIBLE||event.getY()<bottom.getTop();
   if(owner!=null&&owner.popupParams!=null&&NicolivePopupCorner202.hit(event.getX(),event.getY(),getWidth(),getHeight(),getResources().getDisplayMetrics().density)){
    cornerResize=true;cornerLeft=event.getX()<getWidth()/2f;cornerTop=event.getY()<getHeight()/2f;
    cornerWidth=owner.popupParams.width;cornerX=owner.popupParams.x;cornerY=owner.popupParams.y;tapPolicy.cancel();return true;
   }
   if(!pictureTouch){tapPolicy.cancel();return super.dispatchTouchEvent(event);}
   tapPolicy.begin(event.getEventTime(),downX,downY,((View)bottom).getVisibility()==VISIBLE,false,ViewConfiguration.get(getContext()).getScaledDoubleTapSlop(),(long)ViewConfiguration.getDoubleTapTimeout());
   scale.onTouchEvent(event);return true;
  }
  if(cornerResize){
   if(action==5){cornerResize=false;resizing=true;pinched=true;tapPolicy.cancel();return true;}
   if(action==2&&owner!=null&&owner.popupParams!=null){float dx=event.getRawX()-downX,dy=event.getRawY()-downY;if(Math.hypot(dx,dy)>touchSlop){dragging=true;owner.cornerResizePopup(cornerWidth,cornerX,cornerY,dx,dy,cornerLeft,cornerTop);}}
   if(action==1||action==3){cornerResize=dragging=resizing=false;}return true;
  }
  if(!pictureTouch)return super.dispatchTouchEvent(event);
  if(action==5){tapPolicy.cancel();resizing=true;pinched=true;scale.onTouchEvent(event);return true;}
  if(action==6){scale.onTouchEvent(event);tapPolicy.cancel();pinched=true;return true;}
  if(action==2){scale.onTouchEvent(event);if(!pinched){tapPolicy.move(event.getRawX(),event.getRawY(),touchSlop);if(Math.hypot(event.getRawX()-downX,event.getRawY()-downY)>touchSlop)dragging=true;if(dragging&&owner!=null&&owner.popupParams!=null)owner.movePopup(originX+Math.round(event.getRawX()-downX),originY+Math.round(event.getRawY()-downY));}return true;}
  if(action==1){
   FloatingInertia.livePopup(this,event);scale.onTouchEvent(event);tapPolicy.move(event.getRawX(),event.getRawY(),touchSlop);int result;
   if(!dragging&&!pinched)result=tapPolicy.end(event.getEventTime(),(long)ViewConfiguration.getLongPressTimeout());else {tapPolicy.cancel();result=0;}
   if(result==2){if(owner!=null)owner.stopPlayback();}
   else if(result==1){final NicoliveService session=owner;Runnable task=new Runnable(){public void run(){if(pendingTap==this){pendingTap=null;if(isAttachedToWindow()&&owner==session&&session!=null)performClick();}}};pendingTap=task;postDelayed(task,(long)ViewConfiguration.getDoubleTapTimeout()+1);}
   dragging=resizing=pinched=false;return true;
  }
  if(action==3){tapPolicy.cancel();dragging=resizing=pinched=false;}return true;
 }
 @Override public boolean onTouchEvent(MotionEvent e){return popup||super.onTouchEvent(e);}

 @Override public boolean performClick(){super.performClick();if(((View)bottom).getVisibility()==VISIBLE&&owner!=null&&owner.playRequested())((View)bottom).setVisibility(GONE);else revealControls();return true;}
 @Override protected void onDetachedFromWindow(){removeCallbacks(hideControls);if(pendingTap!=null){removeCallbacks(pendingTap);pendingTap=null;}tapPolicy.reset();comments.clear();super.onDetachedFromWindow();}
}
