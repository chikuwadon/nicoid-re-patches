package e.e.a;

import android.app.Activity;
import android.content.DialogInterface;
import android.view.DragEvent;
import android.view.MenuItem;
import android.view.MotionEvent;
import android.view.View;
import android.widget.ListView;
import android.widget.PopupMenu;
import android.widget.TextView;

import java.util.ArrayList;
import java.util.HashMap;
import java.util.function.Function;
import java.util.function.ToIntFunction;
import java.util.function.ToLongFunction;

/**
 * Typed binding source for the existing ShortsBrowser synthetic callbacks.
 * Only the D8-produced SAM classes are eligible for ownership transfer;
 * the factory and its compile-time target aliases are never packaged.
 * Existing target bodies remain in the application's Smali owners.
 */
final class ShortsCallbackFactories {
    static View.OnClickListener attachButton(Activity activity, ModernShorts.Home home, ModernShorts.State state) {
        return view -> ShortsBrowser.lambda$attach$4(activity, home, state, view);
    }

    static PopupMenu.OnMenuItemClickListener attachMenu(ModernShorts.Home home, Activity activity, ModernShorts.State state) {
        return item -> ShortsBrowser.lambda$attach$3(home, activity, state, item);
    }

    static ToIntFunction<ModernShorts.Item> savedRank(HashMap<String, Integer> ranks) {
        return item -> ShortsBrowser.lambda$applyOrder$11(ranks, item);
    }

    static ToIntFunction<ModernShorts.Item> viewsSortKey() {
        return item -> ShortsBrowser.lambda$static$0(item);
    }

    static ToIntFunction<ModernShorts.Item> likesSortKey() {
        return item -> ShortsBrowser.lambda$static$1(item);
    }

    static Function<ModernShorts.Item, String> postedSortKey() {
        return item -> ShortsBrowser.lambda$static$2(item);
    }

    static ToLongFunction<ModernShorts.Item> randomSortKey(long seed) {
        return item -> ShortsBrowser.lambda$sort$10(seed, item);
    }

    static Function<ModernShorts.Home, Long> homeRank() {
        return home -> ShortsBrowser.lambda$render$5(home);
    }

    static View.OnDragListener reorderDrag(Activity activity, ListView list, ArrayList order, ShortsBrowser.OrderRows rows) {
        return (view, event) -> ShortsBrowser.lambda$showOrder$6(activity, list, order, rows, view, event);
    }

    static View.OnClickListener reorderOptions(Activity activity, TextView label, String[] names, ArrayList order,
                                               ModernShorts.State state, ShortsBrowser.OrderRows rows, ListView list) {
        return view -> ShortsBrowser.lambda$showOrder$8(activity, label, names, order, state, rows, list, view);
    }

    static DialogInterface.OnClickListener saveOrder(ArrayList order, Activity activity, ModernShorts.Home home, ModernShorts.State state) {
        return (dialog, which) -> ShortsBrowser.lambda$showOrder$9(order, activity, home, state, dialog, which);
    }

    static PopupMenu.OnMenuItemClickListener orderChoice(ArrayList order, ModernShorts.State state, Activity activity,
                                                         ShortsBrowser.OrderRows rows, ListView list, TextView label, String[] names) {
        return item -> ShortsBrowser.lambda$showOrder$7(order, state, activity, rows, list, label, names, item);
    }

    static View.OnClickListener clickCard(ShortsBrowser.Card card, Activity activity) {
        return view -> cardClickTarget(card, activity, view);
    }

    static View.OnLongClickListener longClickCard(ShortsBrowser.Card card, Activity activity) {
        return view -> cardLongClickTarget(card, activity, view);
    }

    static View.OnClickListener cardMenu(ShortsBrowser.Card card, Activity activity, ModernShorts.State state) {
        return view -> cardMenuTarget(card, activity, state, view);
    }

    static View.OnTouchListener touchOrderRow(ShortsBrowser.OrderRow row) {
        return (view, event) -> orderRowTouchTarget(row, view, event);
    }

    // These four D8-lowered receiver target names contain a hyphen and cannot
    // be expressed as Java method identifiers. The proof verifies the exact
    // receiver / parameters / return ABI, then binds the metafactory's method
    // handle directly to the corresponding live virtual method. Aliases cannot
    // execute: no factory or alias definition is output to the runtime DEX.
    private static void cardClickTarget(ShortsBrowser.Card card, Activity activity, View view) { throw new AssertionError(); }
    private static boolean cardLongClickTarget(ShortsBrowser.Card card, Activity activity, View view) { throw new AssertionError(); }
    private static void cardMenuTarget(ShortsBrowser.Card card, Activity activity, ModernShorts.State state, View view) { throw new AssertionError(); }
    private static boolean orderRowTouchTarget(ShortsBrowser.OrderRow row, View view, MotionEvent event) { throw new AssertionError(); }
}
