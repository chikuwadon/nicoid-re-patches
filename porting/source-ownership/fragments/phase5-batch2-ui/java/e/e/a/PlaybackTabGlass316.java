package e.e.a;

import android.graphics.Rect;
import android.view.View;
import android.view.ViewGroup;
import android.view.ViewParent;
import android.widget.ListView;
import android.widget.ScrollView;

/** Select the visible scrolling content of the existing player pager. */
public final class PlaybackTabGlass316 {
    static final int PLAYER_PAGER=0x7f080155;
    private PlaybackTabGlass316() {}
    static boolean scrollable(View view) { return view instanceof ScrollView || view instanceof ListView; }
    public static boolean isPlaybackScroll(View view) {
        if(!scrollable(view)) return false;
        ViewParent parent=view.getParent();
        for(int depth=0;depth<24 && parent instanceof View;depth++) {
            View v=(View)parent;
            if(v.getId()==PLAYER_PAGER)return true;
            parent=v.getParent();
        }
        return false;
    }
    public static ViewGroup visible(View decor) {
        if(decor==null)return null;
        View pager=decor.findViewById(PLAYER_PAGER);
        if(!(pager instanceof ViewGroup)||!pager.isAttachedToWindow()||!pager.isShown())return null;
        Rect frame=new Rect();
        if(!pager.getGlobalVisibleRect(frame)||frame.width()<=0||frame.height()<=0)return null;
        Search search=new Search(frame);
        search.visit(pager,0);
        return search.best;
    }
    static final class Search {
        final Rect frame;
        final Rect rect=new Rect();
        int remaining=256;
        long bestArea;
        ViewGroup best;
        Search(Rect frame){this.frame=frame;}
        void visit(View v,int depth){
            if(remaining--<=0||depth>16||!v.isShown())return;
            if(scrollable(v)){
                if(!v.isAttachedToWindow()||!v.getGlobalVisibleRect(rect)||!rect.intersect(frame))return;
                if((long)rect.width()*4<(long)frame.width()*3)return;
                long area=(long)rect.width()*rect.height();
                if(area>bestArea){bestArea=area;best=(ViewGroup)v;if(rect.equals(frame))remaining=0;}
                return;
            }
            if(!(v instanceof ViewGroup))return;
            ViewGroup group=(ViewGroup)v;
            for(int i=0;i<group.getChildCount()&&remaining>0;i++)visit(group.getChildAt(i),depth+1);
        }
    }
}
