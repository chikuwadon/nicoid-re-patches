package e.e.a;
/** Typed binding proof for the two retained popup return continuation shapes. */
final class PopupReturnFactories {
    private PopupReturnFactories(){}
    static Runnable timeout(PopupReturn244.Pending p){return ()->PopupReturn244.lambda$0(p);}
    static Runnable complete(PopupReturn244.Pending p,Object owner){return ()->PopupReturn244.lambda$1(p,owner);}
}
