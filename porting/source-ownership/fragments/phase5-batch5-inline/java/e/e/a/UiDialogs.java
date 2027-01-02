package e.e.a;

import android.view.View;
import android.widget.AbsListView;

public final class UiDialogs {
    // Enclosing body is not owned; the anonymous listener only is selected.
    private static void inputs(View v,int accent,boolean dark) {
        AbsListView.OnScrollListener listener=new AbsListView.OnScrollListener(){public void onScrollStateChanged(AbsListView view,int state){}public void onScroll(AbsListView view,int first,int count,int total){for(int n=0;n<view.getChildCount();n++)inputs(view.getChildAt(n),accent,dark);}};
        throw new AssertionError();
    }
}
