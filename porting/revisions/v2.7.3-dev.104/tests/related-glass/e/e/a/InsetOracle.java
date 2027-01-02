package e.e.a;
import android.app.*;import android.view.*;import android.widget.*;
import com.sauzask.nicoid.*;import java.security.*;
public final class InsetOracle {
 static final int LIST=0x7f0800e5,PAGER=0x7f080155,INFO=0x7f0800d3,H=48,KEY=0x7e024854;
 static int checks,relatedChecks,stableChecks;static boolean newer;static MessageDigest digest;
 static <T extends View> T node(T v,String name,int id,Object tag,int w,int h){v.name=name;v.id=id;v.tag=tag;v.rect.set(0,0,w,h);return v;}
 static class Env {
  final FrameLayout decor=node(new FrameLayout(),"decor",0,null,1080,1640);
  final LinearLayout host=node(new LinearLayout(),"hostRoot",0,null,1080,1600);
  final View tab=node(new View(),"tab",0,"nicoid-video-tabs",1080,H);
  final FrameLayout slot=node(new FrameLayout(),"inline",0,"nicoid-inline-video-content",1080,1500);
  final Activity a;
  Env(boolean bottom,int theme,int type){decor.add(host);if(!bottom)host.add(tab);host.add(slot);if(bottom)host.add(tab);
   switch(type){case 1:a=new NicoidVideoActivity(decor);break;case 2:a=new NicoidUserVideoListActivity(decor);break;case 3:a=new NicoidNicorepoActivity(decor);break;case 4:a=new OtherActivity(decor);break;default:a=new NicoidVideoListActivity(decor);}
   a.theme=theme;
  }
  ListView list(ViewGroup p,String n){ListView a=node(new ListView(),n,LIST,null,1080,1400);p.add(a);return a;}
  ScrollView scroll(ViewGroup p,String n,int id){ScrollView a=node(new ScrollView(),n,id,null,1080,1200);p.add(a);return a;}
  FrameLayout pager(ViewGroup p){FrameLayout g=node(new FrameLayout(),"player",PAGER,null,1080,1200);p.add(g);return g;}
  void ordinary(){a.inlineActive=false;a.fragment=null;}
  void related(ListView v){a.inlineActive=true;a.fragment=new NicoidVideoListFragment(v);}
  int apply(int mode,int height){return UiDialogs.glassTabInset33(a,host,mode,height);}
 }
 static boolean bot(int mode){return mode==2||mode==4||mode==5;}
 static void yes(boolean b,String m){checks++;if(!b)throw new AssertionError(m);}
 static void eq(int a,int b,String m){yes(a==b,m+" expected "+b+" got "+a);}
 static void state(ViewGroup v,int t,int b,boolean clip,String m){eq(v.padT,t,m+" top");eq(v.padB,b,m+" bottom");eq(v.padL,5,m+" left");eq(v.padR,9,m+" right");yes(v.clip==clip,m+" clip");}
 static void none(ViewGroup v,String m){state(v,13,17,true,m);}
 static void hash(String tag,Object... values)throws Exception{StringBuilder b=new StringBuilder(tag);for(Object v:values)b.append('|').append(v);b.append('\n');digest.update(b.toString().getBytes("UTF-8"));stableChecks++;}
 static void record(String tag,Env e,int got,ViewGroup v,ViewGroup unused)throws Exception{hash(tag,got,v.padT,v.padB,v.clip,v.padL,v.padR,v.padWrites,v.clipWrites,unused==null?"-":unused.padT,unused==null?"-":unused.padB,unused==null?"-":unused.clip,e.decor.getTag(KEY)!=null);}
 static void relatedCase(int mode,int theme,boolean relative)throws Exception{
  Env e=new Env(bot(mode),theme,0);ListView v=e.list(e.slot,"related");
  v.relative=relative;e.related(v);
  int n=e.apply(mode,H);
  eq(n,newer?0:H,"related overlap mode "+mode+" theme "+theme);
  state(v,13+(newer&&!bot(mode)?H:0),17+(newer&&bot(mode)?H:0),!newer,"related");
  int writes=v.padWrites,clips=v.clipWrites;
  eq(e.apply(mode,H),newer?0:H,"idempotent related");
  eq(v.padWrites,writes,"no repeated padding");eq(v.clipWrites,clips,"no repeated clip");
  yes(v.relative==relative,"preserved absolute/relative padding");
  if(newer)yes(e.decor.getTag(KEY)!=null,"related owner weakref");else yes(e.decor.getTag(KEY)==null,"old no owner");
  e.a.glass=false;eq(e.apply(mode,H),H,"glass OFF returns full spacer");none(v,"glass OFF restores");yes(e.decor.getTag(KEY)==null,"glass OFF clears tag");
  e.a.glass=true;eq(e.apply(mode,H),newer?0:H,"glass reenabled");
  // Detach the actively bound list. A cached playback pane MUST NOT be used.
  v.attached=false;FrameLayout pg=e.pager(e.slot);ListView stale=e.list(pg,"stale");
  // top layout already doesn't select player; bottom old branches historically may.
  eq(e.apply(mode,H),newer?H:(bot(mode)?0:H),"invalid related with stale player");
  none(v,"old related list restored");
  if(newer||!bot(mode))none(stale,"stale player not selected");else state(stale,13,17+H,false,"old stale player baseline");
  e.a.glass=false;e.apply(mode,H);none(stale,"stale cleanup");
  relatedChecks++;
 }
 static void invalidCases()throws Exception{
  for(int mode=0;mode<6;mode++)for(int c=0;c<14;c++){
   Env e=new Env(bot(mode),0,0);ListView v=e.list(e.slot,"invalid");
   switch(c){
    case 0:v.id=123;break;
    case 1:v.shown=false;break;
    case 2:v.attached=false;break;
    case 3:v.alpha=0;break;
    case 4:v.rect.set(0,0,0,1400);break;
    case 5:e.slot.tag=null;break;
    case 6:FrameLayout foreign=node(new FrameLayout(),"foreign",0,"nicoid-inline-video-content",1080,1500);e.decor.add(foreign);e.slot.children.remove(v);foreign.add(v);break;
    case 7:FrameLayout different=node(new FrameLayout(),"otherRoot",0,"nicoid-inline-video-content",1080,1500);e.slot.children.remove(v);different.add(v);break;
    case 8:e.slot.children.remove(v);FrameLayout pg=e.pager(e.slot);pg.add(v);break;
    case 9:v.rect.set(0,0,1080,40);break;
    case 10:e.slot.alpha=0;break;
    case 11:e.slot.attached=false;break;
    case 12:e.slot.children.remove(v);ViewGroup chain=e.slot;for(int k=0;k<25;k++){FrameLayout x=node(new FrameLayout(),"deep",0,null,1080,1400);chain.add(x);chain=x;}chain.add(v);break;
    case 13:v.id=123;break;
   }
   e.related(c==13?null:v);
   int got=e.apply(mode,H);
   if(c==8&&!newer&&bot(mode)){eq(got,0,"old player fallback");state(v,13,17+H,false,"legacy player pane");}
   else {eq(got,H,"invalid related "+c+" "+mode);none(v,"invalid related unchanged");}
   relatedChecks++;
  }
 }
 static void stableCases()throws Exception{
  for(int theme=0;theme<3;theme++)for(int mode=0;mode<6;mode++){
   boolean bottom=bot(mode);Env g=new Env(bottom,theme,0);g.slot.tag=null;ListView v=g.list(g.slot,"ordinary");
   v.relative=theme==2;g.ordinary();int ret=g.apply(mode,H);eq(ret,0,"ordinary overlap");state(v,13+(bottom?0:H),17+(bottom?H:0),false,"ordinary");record("ordinary-"+mode+"-"+theme,g,ret,v,null);
   int w=v.padWrites;g.apply(mode,H);eq(v.padWrites,w,"ordinary idempotent");
   g.a.glass=false;eq(g.apply(mode,H),H,"ordinary off");none(v,"ordinary off restores");record("ordinary-off-"+mode+"-"+theme,g,H,v,null);
   Env p=new Env(bottom,theme,0);p.a.inlineActive=true;FrameLayout pg=p.pager(p.slot);ListView c=p.list(pg,"playerComments");
   ret=p.apply(mode,H);eq(ret,bottom?0:H,"player unchanged old bottom-only");state(c,13,17+(bottom?H:0),!bottom,"player");record("player-"+mode+"-"+theme,p,ret,c,null);
   Env info=new Env(bottom,theme,0);info.a.inlineActive=true;Button button=node(new Button(),"infoButton",0,null,1080,60);info.slot.add(button);ScrollView sc=info.scroll(info.slot,"infoScroll",INFO);info.a.info=button;
   ret=info.apply(mode,H);record("info-"+mode+"-"+theme,info,ret,sc,null);
   info.a.glass=false;ret=info.apply(mode,H);none(sc,"info off restore");record("info-off-"+mode+"-"+theme,info,ret,sc,null);
   Env pl=new Env(bottom,theme,0);pl.slot.tag=null;ListView pv=pl.list(pl.slot,"playlist");pl.a.playlistSource=pv;pl.decor.setTag(0x7e0262d4,pv);
   ret=pl.apply(mode,H);record("playlist-"+mode+"-"+theme,pl,ret,pv,null);
  }
  for(int type=1;type<=4;type++){
   Env e=new Env(true,0,type);e.slot.tag=null;ListView v=e.list(e.slot,"ordinary-other");int ret=e.apply(2,H);record("host-"+type,e,ret,v,null);
  }
 }
 static void selectionReserve(){
  for(int mode=0;mode<6;mode++){
   Env e=new Env(bot(mode),0,0);ListView v=e.list(e.slot,"related");e.related(v);
   View header=node(new View(),"glass-selection-header",0,"selection-header",1080,64);
   FrameLayout footParent=node(new FrameLayout(),"glass-selection-footer-parent",0,null,1080,72);
   View footer=node(new View(),"glass-selection-footer",0,null,1080,72);
   e.slot.add(header);e.slot.add(footParent);footParent.add(footer);
   header.background=new SelectionSurface263();footer.background=new SelectionSurface263();
   v.setTag(0x7e026341,header);v.setTag(0x7e026342,footer);
   int ret=e.apply(mode,H);eq(ret,H,"selection reserve uses ordinary tab spacer");
   state(v,13+(newer?64:0),17+(newer?72:0),!newer,"selection overlay reserves");
   eq(((LinearLayout.LayoutParams)header.lp).bottomMargin,newer?-64:0,"selection header margin");
   eq(((LinearLayout.LayoutParams)footParent.lp).topMargin,newer?-72:0,"selection footer margin");
   int w=v.padWrites;e.apply(mode,H);eq(v.padWrites,w,"reserve idempotent");
   e.a.glass=false;e.apply(mode,H);none(v,"selection glass off restores");
   eq(((LinearLayout.LayoutParams)header.lp).bottomMargin,0,"selection header restored");
   eq(((LinearLayout.LayoutParams)footParent.lp).topMargin,0,"selection footer restored");
   yes(header.transZ==0&&footParent.transZ==0,"selection z restored");
   relatedChecks++;
  }
 }
 static void selectionAndModeRestore(){
  for(int mode=0;mode<6;mode++){
   Env e=new Env(bot(mode),0,0);ListView v=e.list(e.slot,"related");
   e.related(v);e.apply(mode,H);
   View header=node(new View(),"selection",0,"selection-header",1080,64);e.slot.add(header);
   eq(e.apply(mode,H),H,"selected layout uses original spacer");none(v,"selection transition restores old padding");
   header.shown=false;e.apply(mode,H);state(v,13+(newer&&!bot(mode)?H:0),17+(newer&&bot(mode)?H:0),!newer,"selection exit resumes");
   // Switch to other list. Remove the inline slot from active geometry by hiding it.
   e.slot.shown=false;e.ordinary();
   FrameLayout listHost=node(new FrameLayout(),"ordinaryHost",0,null,1080,1500);
   e.host.add(listHost);ListView other=e.list(listHost,"generalList");
   eq(e.apply(mode,H),0,"switch ordinary source");none(v,"previous related restored");
   state(other,13+(bot(mode)?0:H),17+(bot(mode)?H:0),false,"new source");
   e.a.glass=false;e.apply(mode,H);none(other,"general disabled restore");relatedChecks++;
  }
 }
 public static void main(String[] args)throws Exception{
  newer=args[0].equals("new");digest=MessageDigest.getInstance("SHA-256");
  for(int m=0;m<6;m++)for(int theme=0;theme<3;theme++)for(int p=0;p<2;p++)relatedCase(m,theme,p==1);
  invalidCases();stableCases();selectionAndModeRestore();selectionReserve();
  StringBuilder h=new StringBuilder();for(byte b:digest.digest())h.append(String.format("%02x",b&255));
  System.out.println("PASS actual "+args[0]+" glassTabInset33 checks="+checks+" related_scenarios="+relatedChecks+" stable_rows="+stableChecks+" stable_sha256="+h);
 }
}
