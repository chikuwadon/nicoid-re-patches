package e.e.a;
/** Partial outer source projection: immutable/current data paths only, no runtime donor. */
final class ScrollingTimeline267 {
    static final class FrameBudget {
        static final int MAX_ITEMS=48;
        static final long MAX_NANOS=1500000L;
        private int consumed;
        private long deadline;
        private int remaining;
        FrameBudget(){reset();}
        int remaining(){return remaining>0&&(consumed==0||deadline-System.nanoTime()>0)?remaining:0;}
        void reset(){consumed=0;deadline=System.nanoTime()+MAX_NANOS;remaining=MAX_ITEMS;}
        boolean take(){if(remaining()==0)return false;remaining--;consumed++;return true;}
    }
    static final class Entry {
        final Object channel;
        final String[] lines;
        final int color;
        final float padding;
        float waitOrigin;
        float width,size,ascent,height,leftAtStart,start,speed,top,baseline;
        Entry(Object channel,String[] lines,int color,float x,float start,float speed,float width,float size,float top,float ascent,float height,float padding){
            this.channel=channel;this.lines=lines;this.color=color;this.width=width;this.size=size;this.ascent=ascent;this.height=height;
            this.padding=padding;this.waitOrigin=start;place(x,start,speed,top);
        }
        void place(float x,float time,float velocity,float lane){leftAtStart=x;start=time;speed=velocity;top=lane;baseline=lane-ascent;}
        float left(float time){return leftAtStart-(time-start)*speed;}
        float right(float time){return left(time)+width+padding;}
        void shiftClock(float offset){start-=offset;waitOrigin-=offset;}
    }
    static float start(float timestamp,float previousVideo,float video,float visual,float rate,float duration,boolean knownBeforeDue){
        if(knownBeforeDue||timestamp>=previousVideo)return visual;
        float age=(video-timestamp)/rate;
        return age<duration?visual-age:visual;
    }
    static float admissionStart(boolean strict,float timestamp,float previousVideo,float video,float batchVisual,float visual,float rate,float duration){
        if(strict){if(previousVideo==Float.POSITIVE_INFINITY){float delta=video-timestamp;if(!(delta<=0f))return batchVisual-delta/rate;}return visual;}
        if(visual!=batchVisual)return visual;
        return start(timestamp,previousVideo,video,visual,rate,duration,false);
    }
}
