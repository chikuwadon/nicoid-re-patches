package e.e.a;
import android.app.Activity;
import android.app.Service;
import android.view.View;
import android.view.ViewGroup;
/** Current pending state/initialization; enclosing return lifecycle excluded. */
final class PopupReturn244 {
    static final class Pending {
        Service service;
        View video,empty;
        Object model,owner,loader,loaderListener;
        Activity target;
        ViewGroup normalParent;
        ViewGroup.LayoutParams normalParams;
        int normalIndex;
        float speed;
        long token;
        boolean playing,adopted,finishing,metadataDelivered,nativeSurface,cancelled252;
        Runnable timeout;
        MiniSession225.SurfaceKeeper keeper;
        DirectBackground235.State background252;
        Media3VideoPlayer standIn252,transferred252;
        Pending(Service s)throws Exception {
            service=s;video=(View)Playback214.get(s,"e");
            model=s.getClass().getField("k0").get(null);
            playing=Boolean.TRUE.equals(MiniSession225.call(video,"isPlaying",new Class<?>[0]));
            speed=1f;
            try{speed=((Number)MiniSession225.call(video,"getPlaybackSpeed",new Class<?>[0])).floatValue();}catch(Exception ignored){}
            if(Float.isNaN(speed)||Float.isInfinite(speed)||speed<=0)speed=1f;
        }
    }
}
