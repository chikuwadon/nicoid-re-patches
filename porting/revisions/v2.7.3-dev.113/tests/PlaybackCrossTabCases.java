package e.e.a;
import android.app.Service;

/** Host fixture for the actual projected bridge; service/fragment are fakes. */
public final class PlaybackCrossTabCases {
    public static final class FakeService extends Service {
        public String f="sm1";
        public Object e=new Object(), z=new Object();
        public static String q0="sm1";
        public int stops;
        @Override public void stopSelf() { stops++; }
    }
    public static final class Fragment {
        public String b0;
        public boolean E0=true,G0=false,x0=false;
        public Object x1;
        Fragment(String id){b0=id;}
    }
    static void require(boolean b,String m){if(!b)throw new AssertionError(m);}
    public static void main(String[] args){
        for(int mode=0;mode<3;mode++) {
            FakeService a=new FakeService(); PlaybackTabReturn.started(a);
            Fragment b=new Fragment("sm2"); VideoTabInlineController248.quiet=b;
            require(!PlaybackTabReturn.install(b),"independent metadata loader");
            require(!b.E0&&!b.G0,"no native service stop flags");
            require(!PlaybackTabReturn.isPassive(b),"no wrong-video card");
            require(PlaybackTabReturn.protectsOther(b),"service receiver owner");
            require(a.stops==0,"navigation must not stop service");
            PlaybackTabReturn.explicitOther(b);require(a.stops==1,"explicit play switches ownership");
            PlaybackTabReturn.explicitOther(b);require(a.stops==1,"idempotent explicit play");
            PlaybackTabReturn.destroyed(a);
        }
        FakeService a=new FakeService();PlaybackTabReturn.started(a);
        Fragment b=new Fragment("sm2");VideoTabInlineController248.quiet=null;
        require(!PlaybackTabReturn.install(b)&&b.E0,"nonquiet route unchanged");
        VideoTabInlineController248.quiet=b;PopupReturn244.pending=new PopupReturn244.Pending();
        require(!PlaybackTabReturn.install(b)&&b.E0,"pending handoff unchanged");
        PopupReturn244.pending=null;b.x0=true;
        require(!PlaybackTabReturn.install(b)&&b.E0,"Cast route unchanged");
        b.x0=false;require(!PlaybackTabReturn.install(b)&&!b.E0,"quiet route");
        FakeService replacement=new FakeService();PlaybackTabReturn.started(replacement);
        require(!PlaybackTabReturn.protectsOther(b),"old service epoch cannot retain receiver");
        PlaybackTabReturn.explicitOther(b);require(replacement.stops==0&&a.stops==0,"stale mount may not stop replacement");
        PlaybackTabReturn.destroyed(a);require(PlaybackTabReturn.activeService()==replacement,"stale destroy cannot clear replacement");
        PlaybackTabReturn.destroyed(replacement);require(PlaybackTabReturn.activeService()==null,"destroyed owner cleared");
        System.out.println("PASS actual projected bridge: quiet cross-tab flags, explicit switch, pending/Cast/stale epoch");
    }
}
