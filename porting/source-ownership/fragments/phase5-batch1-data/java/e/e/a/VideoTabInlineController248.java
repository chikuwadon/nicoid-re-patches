package e.e.a;
import android.widget.FrameLayout;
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
    // Referenced type only, existing live return state remains separately owned.
    private static final class Return248 {}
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
}
