package e.e.a;
import android.widget.FrameLayout;
import android.widget.Button;
import android.widget.TextView;
import android.app.Activity;
import android.app.AlertDialog;
import android.content.DialogInterface;
import android.view.View;
import android.os.Bundle;
import android.content.Intent;
import android.os.SystemClock;
import java.util.UUID;
/** Current data fragment. All enclosing controller code remains separately owned. */
final class VideoTabInlineController248 {
    // Exact compile-only access declarations; never used as a donor.
    static SavedTabs227.Tab access$0(VideoTabInlineController248 c){throw new AssertionError();}
    static FrameLayout access$1(VideoTabInlineController248 c){throw new AssertionError();}
    static Object access$2(VideoTabInlineController248 c){throw new AssertionError();}
    static boolean access$3(VideoTabInlineController248 c){throw new AssertionError();}
    private static final class Parked {
        Object engine;
        VideoTabHistory248.Entry entry;
        final FrameLayout frame;
        Object page;
        final boolean signedIn;
        final SavedTabs227.Tab tab;
        Parked(VideoTabInlineController248 c) {
            tab=access$0(c);entry=tab.videoHistory248.current();frame=access$1(c);page=access$2(c);signedIn=access$3(c);
        }
    }
    private static final class Return248 implements Runnable {
        boolean accepted;
        final String anchor;
        final VideoTabInlineController248 controller;
        final SavedTabs227 data;
        final int generation;
        final PopupReturn244.Pending handoff;
        final String id,nonce;
        Object player;
        final Intent prepared;
        final long sent;
        final int task;
        Return248(VideoTabInlineController248 c, PopupReturn244.Pending h, Intent intent,String videoId) {
            controller=c;handoff=h;prepared=intent;id=videoId;
            generation=access$4(c).generation;task=access$5(c).getTaskId();
            anchor=access$4(c).currentId;data=MultiTabs227.data();
            sent=SystemClock.uptimeMillis();nonce=UUID.randomUUID().toString();
        }
        boolean valid() {
            VideoTabInlineController248 c=controller;
            return handoff==PopupReturn244.pending && !handoff.adopted && handoff.target==null &&
                handoff.owner==null && !handoff.finishing && access$6(c) && !access$7(c) &&
                access$8(c)==null && access$4(c).generation==generation && MultiTabs227.data()==data &&
                access$9(access$4(c).currentId,anchor) && access$5(c).getTaskId()==task &&
                !access$5(c).isChangingConfigurations() && !"legacy".equals(VideoTabLinkSettings248.read(access$5(c))) &&
                prepared.getLongExtra("nicoid_popup_return_244",-1L)==handoff.token;
        }
        @Override public void run() {
            if(access$10()!=this) return;
            access$11(null);
            if(handoff!=PopupReturn244.pending) return;
            try {
                if(valid() && !accepted){PlaybackNavigation114.launchNative248(handoff.service,prepared);return;}
            } catch(RuntimeException | LinkageError ex) {access$12(ex);}
            PopupReturn244.cancel(handoff);
        }
    }
    private static final class Request {
        final boolean create, full;
        final SavedTabs227 data;
        final int generation,page,start;
        final String id,title;
        String infoVideoId;
        final VideoTabMenu248 jump;
        Return248 returning248;
        boolean selectionOnly;
        final SavedTabs227.Tab tab;
        Parked warm;
        Request(SavedTabs227.Tab tab,String id,String title,int page,int start,VideoTabMenu248 jump,int generation,boolean full) {
            data=MultiTabs227.data();create=tab==null;
            this.tab=create?VideoTabPersistence248.create(id,title,page):tab;
            this.id=id;this.title=title;this.page=page;this.start=start;this.jump=jump;this.full=full&&page==0;this.generation=generation;
        }
    }

    // ABI-only enclosing controller and accessor projections. The nested bodies
    // below are genuine anonymous listeners; these outer shells are not owners.
    static MultiTabs227.Host access$4(VideoTabInlineController248 c){throw new AssertionError();}
    static Activity access$5(VideoTabInlineController248 c){throw new AssertionError();}
    static boolean access$6(VideoTabInlineController248 c){throw new AssertionError();}
    static boolean access$7(VideoTabInlineController248 c){throw new AssertionError();}
    static Request access$8(VideoTabInlineController248 c){throw new AssertionError();}
    static boolean access$9(String a,String b){throw new AssertionError();}
    static Return248 access$10(){throw new AssertionError();}
    static void access$11(Return248 r){throw new AssertionError();}
    static void access$12(Throwable t){throw new AssertionError();}
    static AlertDialog access$13(VideoTabInlineController248 c){throw new AssertionError();}
    static void access$14(VideoTabInlineController248 c,AlertDialog d){throw new AssertionError();}
    static Object access$15(VideoTabInlineController248 c){throw new AssertionError();}
    static boolean access$16(VideoTabInlineController248 c){throw new AssertionError();}
    static boolean access$17(VideoTabInlineController248 c,boolean replace,String id,String title,int page,int start,boolean full){throw new AssertionError();}
    static Runnable access$18(VideoTabInlineController248 c){throw new AssertionError();}
    static void access$19(VideoTabInlineController248 c,Runnable r){throw new AssertionError();}
    static boolean access$20(VideoTabInlineController248 c,Request p){throw new AssertionError();}
    static void access$21(VideoTabInlineController248 c,Request p){throw new AssertionError();}
    static Parked access$22(VideoTabInlineController248 c,Request p){throw new AssertionError();}
    static void access$23(VideoTabInlineController248 c,Request p){throw new AssertionError();}
    static void access$24(VideoTabInlineController248 c,Request p,Bundle b){throw new AssertionError();}
    static void access$25(VideoTabInlineController248 c,Request p,Throwable t){throw new AssertionError();}
    static Button access$28(VideoTabInlineController248 c){throw new AssertionError();}
    static boolean access$29(VideoTabInlineController248 c,SavedTabs227.Tab tab,String id,String title,int page,int pos,VideoTabMenu248 m){throw new AssertionError();}

    boolean route(final String id, final String title, final int page, final int start, final boolean full) {
        final SavedTabs227 source = MultiTabs227.data();
        final Object token = access$15(this);
        final int generation = access$4(this).generation;
        final String sourceTab = access$4(this).currentId;
        DialogInterface.OnClickListener click = new DialogInterface.OnClickListener() {
            @Override public void onClick(DialogInterface dialog, int which) {
                if (dialog != access$13(VideoTabInlineController248.this) || (which != 0 && which != 1)) return;
                access$14(VideoTabInlineController248.this,null);
                if (!access$6(VideoTabInlineController248.this) || access$7(VideoTabInlineController248.this) ||
                    source != MultiTabs227.data() || token != access$15(VideoTabInlineController248.this) ||
                    generation != access$4(VideoTabInlineController248.this).generation ||
                    !access$9(sourceTab,access$4(VideoTabInlineController248.this).currentId) ||
                    !access$16(VideoTabInlineController248.this) ||
                    !"ask".equals(VideoTabLinkSettings248.read(access$5(VideoTabInlineController248.this)))) return;
                access$17(VideoTabInlineController248.this,which==1,id,title,page,start,full);
            }
        };
        DialogInterface.OnDismissListener dismiss = new DialogInterface.OnDismissListener() {
            @Override public void onDismiss(DialogInterface dialog) {
                if (access$13(VideoTabInlineController248.this)==dialog) access$14(VideoTabInlineController248.this,null);
            }
        };
        throw new AssertionError();
    }
    boolean queueRequest248(SavedTabs227.Tab tab,String id,String title,int page,int start,VideoTabMenu248 jump,boolean selectionOnly,boolean full) {
        final Request p=access$8(this);
        Runnable task=new Runnable() {
            @Override public void run() {
                if(access$18(VideoTabInlineController248.this)==this) access$19(VideoTabInlineController248.this,null);
                if(!access$20(VideoTabInlineController248.this,p)){
                    access$21(VideoTabInlineController248.this,p); return;
                }
                try {
                    p.warm=access$22(VideoTabInlineController248.this,p);
                    if (p.warm==null && p.page==1) access$23(VideoTabInlineController248.this,p);
                    else access$24(VideoTabInlineController248.this,p,null);
                } catch(RuntimeException | LinkageError ex) {access$25(VideoTabInlineController248.this,p,ex);}
            }
        };
        throw new AssertionError();
    }
    void ensureArea() {
        View.OnClickListener listener=new View.OnClickListener() {
            @Override public void onClick(View view) {
                if(view!=access$28(VideoTabInlineController248.this) || access$0(VideoTabInlineController248.this)==null ||
                   access$8(VideoTabInlineController248.this)!=null || access$7(VideoTabInlineController248.this) ||
                   !access$6(VideoTabInlineController248.this)) return;
                if(!access$0(VideoTabInlineController248.this).id.equals(access$4(VideoTabInlineController248.this).currentId) ||
                   MultiTabs227.data().find(access$0(VideoTabInlineController248.this).id)!=access$0(VideoTabInlineController248.this) ||
                   !VideoTabPersistence248.valid(access$0(VideoTabInlineController248.this))) return;
                VideoTabHistory248.Entry entry=access$0(VideoTabInlineController248.this).videoHistory248.current();
                if(entry.page!=1) return;
                access$29(VideoTabInlineController248.this, access$0(VideoTabInlineController248.this),entry.videoId,entry.title,0,Math.max(0,access$0(VideoTabInlineController248.this).position),null);
            }
        };
        throw new AssertionError();
    }
    static void bindDescription(Activity activity,final TextView view) {
        Runnable task=new Runnable(){@Override public void run(){VideoDescriptionLinks248.activate(view);}};
        throw new AssertionError();
    }
}
