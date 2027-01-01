package e.e.a;

import android.app.Activity;
import android.content.DialogInterface;
import android.view.DragEvent;
import android.view.MotionEvent;
import android.view.View;
import android.widget.CheckBox;
import android.widget.CompoundButton;
import android.widget.ImageButton;
import android.widget.LinearLayout;

import java.text.Collator;
import java.util.ArrayList;
import java.util.Comparator;
import java.util.LinkedHashMap;
import java.util.function.Consumer;

/**
 * Typed binding source for the existing catalog and selection SAM adapters.
 * Only compiler-generated D8 adapter definitions are eligible for transfer.
 * No factory, target alias, or existing target body is packaged from this file.
 */
final class ListCallbackFactories {
    static View.OnClickListener selectionButton(Runnable action) {
        return view -> CatalogReorder98.lambda$addSelectionButton$12(action, view);
    }

    static Consumer<Boolean> saveResult(CatalogReorder98 controller) {
        return success -> saveResultTarget(controller, success);
    }

    static Comparator<View> sortViews(CatalogReorder98 controller, Collator collator) {
        return (first, second) -> sortViewsTarget(controller, collator, first, second);
    }

    static DialogInterface.OnClickListener confirmExit(CatalogReorder98 controller) {
        return (dialog, which) -> CatalogReorder98.lambda$back$0(controller, dialog, which);
    }

    static View.OnTouchListener startDrag(CatalogReorder98 controller, CatalogReorder98.Item item, View row, ImageButton handle) {
        return (view, event) -> startDragTarget(controller, item, row, handle, view, event);
    }

    static View.OnDragListener dragToRow(CatalogReorder98 controller, CatalogReorder98.Item item, View row) {
        return (view, event) -> dragToRowTarget(controller, item, row, view, event);
    }

    static View.OnDragListener dragToUnfiled(CatalogReorder98 controller) {
        return (view, event) -> dragToUnfiledTarget(controller, view, event);
    }

    static CompoundButton.OnCheckedChangeListener selectionChanged(CatalogReorder98 controller, CatalogReorder98.Item item) {
        return (button, checked) -> selectionChangedTarget(controller, item, button, checked);
    }

    static View.OnClickListener toggleCheckbox(CheckBox checkbox) {
        return view -> CatalogReorder98.lambda$toggleSelection$7(checkbox, view);
    }

    static Runnable selectAll(CatalogReorder98 controller) {
        return () -> selectAllTarget(controller);
    }

    static Runnable clearSelection(CatalogReorder98 controller) {
        return () -> clearSelectionTarget(controller);
    }

    static Runnable moveSelection(CatalogReorder98 controller) {
        return () -> moveSelectionTarget(controller);
    }

    static Runnable finishSelection(CatalogReorder98 controller) {
        return () -> finishSelectionTarget(controller);
    }

    static View.OnClickListener editOrSave(CatalogReorder98 controller) {
        return view -> editOrSaveTarget(controller, view);
    }

    static LocalPlaylists.Edit commitCatalog(ArrayList first, ArrayList second, ArrayList third, ArrayList fourth,
                                             String group, LinkedHashMap ordering) {
        return data -> CatalogReorder98.lambda$save$13(first, second, third, fourth, group, ordering, data);
    }

    static View.OnClickListener chooseBulkAction(Activity activity, Object selection) {
        return view -> SelectionD4.lambda$1(activity, selection, view);
    }

    static Runnable pageSelectionFirst(LocalPlaylists.Page page) {
        return () -> SelectionD4.lambda$2(page);
    }

    static Runnable pageSelectionSecond(LocalPlaylists.Page page) {
        return () -> SelectionD4.lambda$3(page);
    }

    static Runnable pageSelectionAction(LocalPlaylists.Page page, LinearLayout panel) {
        return () -> SelectionD4.lambda$4(page, panel);
    }

    static Runnable finishBulkSelection(Object selection) {
        return () -> SelectionD4.lambda$0(selection);
    }

    static Runnable firstViewAction(View action) {
        return () -> SelectionD4.lambda$5(action);
    }

    static Runnable secondViewAction(View action) {
        return () -> SelectionD4.lambda$6(action);
    }

    static Runnable thirdViewAction(View action) {
        return () -> SelectionD4.lambda$7(action);
    }

    static View.OnClickListener headerFirst(Runnable action) {
        return view -> SelectionD4.Header.lambda$1(action, view);
    }

    static View.OnClickListener headerSecond(Runnable action) {
        return view -> SelectionD4.Header.lambda$0(action, view);
    }

    // Hyphen-containing D8 receiver target names are invalid Java identifiers.
    // The proof validates each direct forwarding body and binds the factory's
    // bootstrap to the existing virtual method with exact receiver/argument ABI.
    private static void saveResultTarget(CatalogReorder98 controller, Boolean success) { throw new AssertionError(); }
    private static int sortViewsTarget(CatalogReorder98 controller, Collator collator, View first, View second) { throw new AssertionError(); }
    private static boolean startDragTarget(CatalogReorder98 controller, CatalogReorder98.Item item, View row, ImageButton handle, View view, MotionEvent event) { throw new AssertionError(); }
    private static boolean dragToRowTarget(CatalogReorder98 controller, CatalogReorder98.Item item, View row, View view, DragEvent event) { throw new AssertionError(); }
    private static boolean dragToUnfiledTarget(CatalogReorder98 controller, View view, DragEvent event) { throw new AssertionError(); }
    private static void selectionChangedTarget(CatalogReorder98 controller, CatalogReorder98.Item item, CompoundButton button, boolean checked) { throw new AssertionError(); }
    private static void selectAllTarget(CatalogReorder98 controller) { throw new AssertionError(); }
    private static void clearSelectionTarget(CatalogReorder98 controller) { throw new AssertionError(); }
    private static void moveSelectionTarget(CatalogReorder98 controller) { throw new AssertionError(); }
    private static void finishSelectionTarget(CatalogReorder98 controller) { throw new AssertionError(); }
    private static void editOrSaveTarget(CatalogReorder98 controller, View view) { throw new AssertionError(); }
}
