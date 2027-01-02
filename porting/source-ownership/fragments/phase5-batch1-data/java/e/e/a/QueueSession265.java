package e.e.a;
import java.util.ArrayList;
import java.lang.ref.WeakReference;
/** Current playback-state fragments; outer is compile-only. */
final class QueueSession265 {
    static final class State {
        final SessionOrder265 order=new SessionOrder265();
        WeakReference<Object> owner=new WeakReference<Object>(null);
        WeakReference<Object> engine=new WeakReference<Object>(null);
        boolean popup,wrap,playing,enabled;
        long ownerEpoch,selected,deadline;
        ArrayList projection; long projectionVersion=-1,d5Version=-1;WeakReference<Object> d5Projection=new WeakReference<Object>(null);
        ArrayList<String> sourceIds;
        WeakReference<ArrayList> source=new WeakReference<ArrayList>(null);
        WeakReference<Object> page=new WeakReference<Object>(null);
        State() {}
    }
    static final class Trip {
        final State s;final SessionOrder265.Item item;final long epoch;
        Trip(State state,SessionOrder265.Item i){this(state,i,state.order.playEpoch());}Trip(State state,SessionOrder265.Item i,long ep){s=state;item=i;epoch=ep;}
    }
    private static final class Flight{
        final WeakReference<State> state;final WeakReference<SessionOrder265.Item> claim;final boolean claimed;final long epoch,occ;
        Flight(Trip t){state=new WeakReference<State>(t.s);claim=new WeakReference<SessionOrder265.Item>(t.item);claimed=t.item!=null;epoch=t.epoch;occ=t.item==null?0:t.item.occurrence;}
        Trip resolve(){State s=state.get();if(s==null)return null;SessionOrder265.Item i=claim.get();if(claimed&&i==null){if(s.order.current()!=occ||s.order.playEpoch()!=epoch+1)return null;return new Trip(s,null);}return new Trip(s,i,epoch);}
    }
}
