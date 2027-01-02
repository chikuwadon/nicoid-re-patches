/** Prove the live callables, and distinguish retained older security-audit sources. */
import java

from Callable c, string p
where
  (
    p = c.getFile().getRelativePath() or
    // The historical Gradle compilation also declares ModernShorts. The
    // normalized database can choose that declaration's location for a shared
    // callable. Prove an executable statement from the current, pinned source
    // and its actual enclosing callable instead; do not accept old-source
    // locations or merely archived source text as a missing current method.
    (p = "porting/revisions/v2.7.3-dev.108/trace-java/e/e/a/ModernShorts.java" or p = "porting/revisions/v2.7.3-dev.109/trace-java/e/e/a/ModernShorts.java" or p = "extensions/extension/src/main/java/e/e/a/ModernShorts.java") and
    exists(Stmt bodyStatement |
      bodyStatement.getFile().getRelativePath() = p and
      bodyStatement.getEnclosingCallable() = c and
      not bodyStatement instanceof BlockStmt
    )
  ) and
  (
    c.getName() = "parse" and
    (p.matches("%/e/e/a/ShortsCard274.java") or p.matches("%/e/e/a/ShortsPostedTime272.kt")) or
    c.getName() = "commentRanges" and p.matches("%/e/e/a/CommentSearch268.java") or
    c.getName() = "searchIcon" and p.matches("%/e/e/a/AppBarMotion273.java") or
    c.getName() = "wrap" and p.matches("%/e/e/a/IconMotion265.java") or
    c.getName() = "bindImage" and p.matches("%/e/e/a/ControlChrome270.java") or
    c.getName() = "prepareQuery" and p.matches("%/e/e/a/ShortsChrome274.java") or
    c.getName() = "install" and p.matches("%/e/e/a/ShortsPlayer276.java") or
    c.getName() = "connectedAction" and p.matches("%/e/e/a/NgWidgets269.java") or
    c.getName() = "generation" and p.matches("%/e/e/a/SeriesProgress268.java") or
    c.getName() = "watch" and p.matches("%/e/e/a/SeriesProgressUi268.java") or
    c.getName() = "bindRow" and p.matches("%/e/e/a/BookmarkUi268.java") or
    c.getName() = "validateBackup" and p.matches("%/e/e/a/Bookmarks268.java") or
    c.getName() = "cached" and p.matches("%/e/e/a/BookmarkMeta269.java") or
    c.getName() = "highlight" and p.matches("%/e/e/a/CommentSearchUi268.java") or
    p.matches("%/e/e/a/RuntimeLogic274.java") and
      (c.getName() = "randomRank" or c.getName() = "commentCount" or
       c.getName() = "folderMiddle" or c.getName() = "canMoveInto" or c.getName() = "wraps") or
    p.matches("%/source-ownership/java/batch3/e/e/a/CommentSearchUi268.java") and
      c.getDeclaringType().getName() = "Glyph" and c.getName() = "draw" or
    p.matches("%/e/e/a/CatalogLogic275.java") and
      (c.getName() = "fold" or c.getName() = "match" or c.getName() = "normalize" or
       c.getName() = "outside" or c.getName() = "tailPadding" or c.getName() = "currentGroup" or c.getName() = "changed") or
    p.matches("%/e/e/a/ShortsLogic275.java") and
      (c.getName() = "thumbnail" or c.getName() = "nextAnchor") or
    p.matches("%/source-ownership/fragments/batch3/java/e/e/a/ModernShorts.java") and
      (c instanceof Constructor and
        (c.getDeclaringType().getName() = "Item" or c.getDeclaringType().getName() = "Feed" or
         c.getDeclaringType().getName() = "Home" or c.getDeclaringType().getName() = "State") or
        c.getDeclaringType().getName() = "Result" and c.getName() = "done") or
    p.matches("%/e/e/a/CatalogOrder276.java") and
      (c.getName() = "validateOrder" or c.getName() = "normal") or
    p.matches("%/e/e/a/ShortsFlow276.java") and
      (c.getName() = "append" or c.getName() = "savedRank" or c.getName() = "containsPreferenceKey" or
       c.getName() = "moveShortPreview" or c.getName() = "resetShortPreview") or
    c instanceof Constructor and
      (p.matches("%/source-ownership/fragments/batch4/java/e/e/a/PlaylistCatalogD2.java") and
       (c.getDeclaringType().getName() = "Entry" or c.getDeclaringType().getName() = "Cover" or c.getDeclaringType().getName() = "Labels") or
       p.matches("%/source-ownership/fragments/batch4/java/e/e/a/ShortsBrowser.java") and
       (c.getDeclaringType().getName() = "Cards" or c.getDeclaringType().getName() = "OrderRows")) or
    p.matches("%/source-ownership/fragments/batch4/java/e/e/a/ShortsBrowser.java") and
      (c.getName() = "onScroll" or c.getName() = "onScrollStateChanged") or
    p.matches("%/source-ownership/java/batch5/e/e/a/CommentSearchUi268.java") and
      (c.getDeclaringType().getName() = "Glyph" and c.getName() = "draw" or
       c.getDeclaringType().getName() = "State" and
         (c.getName() = "open" or c.getName() = "close" or c.getName() = "onViewDetachedFromWindow")) or
    p = "porting/source-ownership/java/batch10/e/e/a/SelectionSurface263.java" and
      c.getDeclaringType().getName() = "SelectionSurface263" and
      (c instanceof Constructor or
       c.getName() = "bind" or c.getName() = "change" or c.getName() = "clear" or c.getName() = "draw" or c.getName() = "list" or c.getName() = "margin" or c.getName() = "onGlobalLayout" or c.getName() = "onScrollChanged" or c.getName() = "onViewAttachedToWindow" or c.getName() = "onViewDetachedFromWindow" or c.getName() = "refresh" or c.getName() = "reserve" or c.getName() = "restore" or c.getName() = "selected" or c.getName() = "source" or c.getName() = "stop" or c.getName() = "stopSurface" or c.getName() = "swipe" or c.getName() = "track" or c.getName() = "wrap" or c.getName() = "wrapSource") or
    p = "porting/source-ownership/fragments/batch11-catalog/java/e/e/a/CatalogReorder98.java" and
      (c.getDeclaringType().getName() = "CatalogReorder98" and (c instanceof Constructor or c.getName() = "addSelectionButton" or c.getName() = "applySort" or c.getName() = "attach" or c.getName() = "back" or c.getName() = "canMoveInto" or c.getName() = "catalogMoveCallback" or c.getName() = "changed" or c.getName() = "clearHover" or c.getName() = "clearSelectionCallback" or c.getName() = "clickMode" or c.getName() = "commitCatalog" or c.getName() = "currentGroup" or c.getName() = "enter" or c.getName() = "enterDrag" or c.getName() = "enterDrop" or c.getName() = "exit" or c.getName() = "find" or c.getName() = "finish" or c.getName() = "folderMiddle" or c.getName() = "ids" or c.getName() = "installUnfiled" or c.getName() = "item" or c.getName() = "lambda$addSelectionButton$12" or c.getName() = "lambda$back$0" or c.getName() = "lambda$save$13" or c.getName() = "lambda$toggleSelection$7" or c.getName() = "layout" or c.getName() = "onRender" or c.getName() = "renderCallback" or c.getName() = "reorder" or c.getName() = "row" or c.getName() = "save" or c.getName() = "savedCallback" or c.getName() = "selectAll" or c.getName() = "selectAllCallback" or c.getName() = "selectChecked" or c.getName() = "selectionCount" or c.getName() = "sortCompare" or c.getName() = "stage" or c.getName() = "tag" or c.getName() = "toggleSelection" or c.getName() = "tr" or c.getName() = "unfiledDrop" or c.getName() = "updateCounts" or c.getName() = "validateOrder") or
       c instanceof Constructor and c.getDeclaringType().getName() = "Item" or c.getName() = "onItemSelected" or c.getName() = "onNothingSelected") or
    p = "porting/source-ownership/fragments/batch11-catalog/java/e/e/a/PlaylistCatalogD2.java" and
      (c.getDeclaringType().getName() = "PlaylistCatalogD2" and (c instanceof Constructor or c.getName() = "apply" or c.getName() = "breakdown" or c.getName() = "catalogSelection" or c.getName() = "detach" or c.getName() = "fold" or c.getName() = "hideIme" or c.getName() = "index" or c.getName() = "install" or c.getName() = "match" or c.getName() = "mode" or c.getName() = "normal" or c.getName() = "normalize" or c.getName() = "outside" or c.getName() = "place" or c.getName() = "remember" or c.getName() = "row" or c.getName() = "rules" or c.getName() = "saved" or c.getName() = "section" or c.getName() = "sections" or c.getName() = "startBar" or c.getName() = "tailPadding" or c.getName() = "tools" or c.getName() = "tr" or c.getName() = "updateSelection" or c.getName() = "wraps") or
       c instanceof Constructor and (c.getDeclaringType().getName() = "Entry" or c.getDeclaringType().getName() = "Cover" or c.getDeclaringType().getName() = "Labels" or c.getDeclaringType().getName() = "Tail" or c.getDeclaringType().getName() = "Tools") or c.getName() = "onClick" or c.getName() = "onTextChanged" or c.getName() = "onEditorAction" or c.getDeclaringType().getName() = "Tail" and (c.getName() = "update" or c.getName() = "onApplyWindowInsets") or c.getDeclaringType().getName() = "Tools" and (c.getName() = "onMeasure" or c.getName() = "onLayout")) or
    p = "porting/source-ownership/fragments/batch10-catalog/java/e/e/a/CatalogReorder98.java" and
      (c.getDeclaringType().getName() = "CatalogReorder98" and (c.getName() = "canMoveInto" or c.getName() = "catalogMoveCallback" or c.getName() = "changed" or c.getName() = "clearHover" or c.getName() = "clearSelectionCallback" or c.getName() = "clickMode" or c.getName() = "commitCatalog" or c.getName() = "currentGroup" or c.getName() = "exit" or c.getName() = "find" or c.getName() = "finish" or c.getName() = "folderMiddle" or c.getName() = "ids" or c.getName() = "item" or c.getName() = "lambda$addSelectionButton$12" or c.getName() = "lambda$back$0" or c.getName() = "lambda$save$13" or c.getName() = "lambda$toggleSelection$7" or c.getName() = "layout" or c.getName() = "onRender" or c.getName() = "renderCallback" or c.getName() = "reorder" or c.getName() = "row" or c.getName() = "savedCallback" or c.getName() = "selectAll" or c.getName() = "selectAllCallback" or c.getName() = "selectChecked" or c.getName() = "selectionCount" or c.getName() = "sortCompare" or c.getName() = "stage" or c.getName() = "tr" or c.getName() = "validateOrder") or
       c instanceof Constructor and c.getDeclaringType().getName() = "Item" or c.getName() = "onItemSelected" or c.getName() = "onNothingSelected") or
    p = "porting/source-ownership/fragments/batch10-catalog/java/e/e/a/PlaylistCatalogD2.java" and
      (c.getDeclaringType().getName() = "PlaylistCatalogD2" and (c.getName() = "apply" or c.getName() = "breakdown" or c.getName() = "catalogSelection" or c.getName() = "detach" or c.getName() = "fold" or c.getName() = "hideIme" or c.getName() = "index" or c.getName() = "install" or c.getName() = "match" or c.getName() = "mode" or c.getName() = "normal" or c.getName() = "normalize" or c.getName() = "outside" or c.getName() = "place" or c.getName() = "remember" or c.getName() = "rules" or c.getName() = "saved" or c.getName() = "section" or c.getName() = "sections" or c.getName() = "startBar" or c.getName() = "tailPadding" or c.getName() = "tools" or c.getName() = "tr" or c.getName() = "updateSelection" or c.getName() = "wraps") or
       c instanceof Constructor and (c.getDeclaringType().getName() = "Entry" or c.getDeclaringType().getName() = "Cover" or c.getDeclaringType().getName() = "Labels" or c.getDeclaringType().getName() = "Tail" or c.getDeclaringType().getName() = "Tools") or c.getName() = "onClick" or c.getName() = "onTextChanged" or c.getName() = "onEditorAction" or c.getDeclaringType().getName() = "Tail" and (c.getName() = "update" or c.getName() = "onApplyWindowInsets") or c.getDeclaringType().getName() = "Tools" and (c.getName() = "onMeasure" or c.getName() = "onLayout")) or
    p.matches("%/source-ownership/java/e/e/a/SelectionSurface263.java") and
      (c.getName() = "source" or c.getName() = "draw" or c.getName() = "wrap") or
    p.matches("%/e/e/a/ShortsViewLogic277.java") and
      (c.getName() = "active" or c.getName() = "cooldown" or c.getName() = "dp" or c.getName() = "color" or c.getName() = "tint") or
    c instanceof Constructor and
      (p.matches("%/source-ownership/fragments/batch5/java/e/e/a/CatalogReorder98.java") and c.getDeclaringType().getName() = "Item" or
       p.matches("%/source-ownership/fragments/batch5/java/e/e/a/PlaylistCatalogD2.java") and
         (c.getDeclaringType().getName() = "Entry" or c.getDeclaringType().getName() = "Cover" or c.getDeclaringType().getName() = "Labels") or
       p.matches("%/source-ownership/fragments/batch5/java/e/e/a/ShortsBrowser.java") and
         (c.getDeclaringType().getName() = "Cards" or c.getDeclaringType().getName() = "OrderRows" or c.getDeclaringType().getName() = "SearchGlyph")) or
    p.matches("%/source-ownership/fragments/batch5/java/e/e/a/CatalogReorder98.java") and
      (c.getName() = "onItemSelected" or c.getName() = "onNothingSelected") or
    p.matches("%/source-ownership/fragments/batch5/java/e/e/a/PlaylistCatalogD2.java") and
      (c.getName() = "onClick" or c.getName() = "onTextChanged" or c.getName() = "onEditorAction") or
    p.matches("%/source-ownership/fragments/batch5/java/e/e/a/ShortsBrowser.java") and
      (c.getName() = "onScroll" or c.getName() = "onScrollStateChanged" or c.getDeclaringType().getName() = "SearchGlyph" and c.getName() = "draw") or
    p.matches("%/e/e/a/ShortsList278.java") and
      (c.getName() = "appended" or c.getName() = "filters" or c.getName() = "storedOrder" or
       c.getName() = "sortNames" or c.getName() = "round" or c.getName() = "text" or
       c.getName() = "showCounts" or c.getName() = "bindThumbnail" or c.getName() = "bindOrderRow") or
    c instanceof Constructor and
      (p.matches("%/source-ownership/fragments/batch6/java/e/e/a/CatalogReorder98.java") and c.getDeclaringType().getName() = "Item" or
       p.matches("%/source-ownership/fragments/batch6/java/e/e/a/PlaylistCatalogD2.java") and
         (c.getDeclaringType().getName() = "Entry" or c.getDeclaringType().getName() = "Cover" or c.getDeclaringType().getName() = "Labels" or c.getDeclaringType().getName() = "Tail") or
       p.matches("%/source-ownership/fragments/batch6/java/e/e/a/SelectionD4.java") and c.getDeclaringType().getName() = "Mark") or
    p.matches("%/source-ownership/fragments/batch6/java/e/e/a/CatalogReorder98.java") and
      (c.getName() = "onItemSelected" or c.getName() = "onNothingSelected") or
    p.matches("%/source-ownership/fragments/batch6/java/e/e/a/PlaylistCatalogD2.java") and
      (c.getName() = "onClick" or c.getName() = "onTextChanged" or c.getName() = "onEditorAction" or
       c.getDeclaringType().getName() = "Tail" and (c.getName() = "update" or c.getName() = "onApplyWindowInsets")) or
    p.matches("%/source-ownership/fragments/batch6/java/e/e/a/SelectionD4.java") and
      c.getDeclaringType().getName() = "Mark" and c.getName() = "draw" or
    p = "porting/source-ownership/java/e/e/a/ListLayout279.java" and
      (c.getName() = "find" or c.getName() = "item" or c.getName() = "row" or c.getName() = "clearHover" or c.getName() = "ids" or
       c.getName() = "breakdown" or c.getName() = "detach" or c.getName() = "hideIme" or c.getName() = "place" or c.getName() = "section" or c.getName() = "cardHeightSpec") or
    p = "porting/source-ownership/java/e/e/a/ModernShortsLogic279.java" and
      (c.getName() = "find" or c.getName() = "prefs" or c.getName() = "hasTitle" or c.getName() = "removeMovedMenuRows" or
       c.getName() = "isRefreshing" or c.getName() = "setRefreshing" or c.getName() = "log") or
    p = "porting/source-ownership/fragments/batch7/java/e/e/a/ModernShorts.java" and
      (c.getName() = "draw" or c.getName() = "scratch" or c.getName() = "getIntrinsicHeight" or c.getName() = "getIntrinsicWidth" or
       c.getName() = "getOpacity" or c.getName() = "setAlpha" or c.getName() = "setColorFilter") or
    p = "porting/source-ownership/fragments/batch7/java/e/e/a/SelectionD4.java" and
      ((c instanceof Constructor and (c.getDeclaringType().getName() = "Mark" or c.getDeclaringType().getName() = "Anchor" or c.getDeclaringType().getName() = "State30")) or
       c.getDeclaringType().getName() = "Mark" and c.getName() = "draw" or
       c.getDeclaringType().getName() = "Anchor" and (c.getName() = "clear" or c.getName() = "position" or c.getName() = "onLayoutChange") or
       c.getDeclaringType().getName() = "State30" and (c.getName() = "get" or c.getName() = "set")) or
    p = "porting/source-ownership/fragments/batch8/java/e/e/a/PlaylistCatalogD2.java" and
      (c instanceof Constructor and
       (c.getDeclaringType().getName() = "Entry" or c.getDeclaringType().getName() = "Cover" or c.getDeclaringType().getName() = "Labels" or c.getDeclaringType().getName() = "Tail" or c.getDeclaringType().getName() = "Tools") or
       c.getName() = "onClick" or c.getName() = "onTextChanged" or c.getName() = "onEditorAction" or
       c.getDeclaringType().getName() = "Tail" and (c.getName() = "update" or c.getName() = "onApplyWindowInsets") or
       c.getDeclaringType().getName() = "Tools" and (c.getName() = "onMeasure" or c.getName() = "onLayout")) or
    (p = "porting/revisions/v2.7.3-dev.105/trace-java/e/e/a/ShortsBrowser.java" or p = "porting/revisions/v2.7.3-dev.106/trace-java/e/e/a/ShortsBrowser.java" or p = "porting/revisions/v2.7.3-dev.107/trace-java/e/e/a/ShortsBrowser.java") and
      (c.getDeclaringType().getName() = "ShortsBrowser" and
       (c.getName() = "date" or c.getName() = "firstIndex277" or c.getName() = "merge" or c.getName() = "prefs" or c.getName() = "label" or c.getName() = "applyOrder" or c.getName() = "sort" or
        p = "porting/revisions/v2.7.3-dev.107/trace-java/e/e/a/ShortsBrowser.java" and
          (c.getName() = "attach" or c.getName() = "render" or c.getName() = "showOrder" or c.getName() = "dp" or c.getName() = "sortNames" or c.getName() = "text" or c.getName() = "round" or c.getName() = "showCounts" or c.getName() = "bindThumbnail")) or
       (c.getDeclaringType().getName() = "Card" or c.getDeclaringType().getName() = "OrderRow") and
       (c instanceof Constructor or c.getName() = "bind" or c.getName() = "onMeasure") or
       c instanceof Constructor and
       (c.getDeclaringType().getName() = "Cards" or c.getDeclaringType().getName() = "OrderRows" or c.getDeclaringType().getName() = "SearchGlyph") or
       c.getName() = "onScroll" or c.getName() = "onScrollStateChanged" or
       c.getDeclaringType().getName() = "SearchGlyph" and c.getName() = "draw") or
    p = "porting/source-ownership/java/batch8/e/e/a/ModernShorts$2.java" and
      (c.getName() = "onActivityCreated" or c.getName() = "onActivityStarted" or c.getName() = "onActivityResumed" or
       c.getName() = "onActivityPaused" or c.getName() = "onActivityStopped" or c.getName() = "onActivitySaveInstanceState" or c.getName() = "onActivityDestroyed") or
    p = "porting/source-ownership/java/e/e/a/SelectionLogic280.java" and
      (c.getName() = "on" or c.getName() = "head" or c.getName() = "local" or c.getName() = "catalogChecked" or
       c.getName() = "nativeEnabled" or c.getName() = "unmark" or c.getName() = "replace" or c.getName() = "restore" or
       c.getName() = "update" or c.getName() = "catalogSelection" or c.getName() = "mode" or c.getName() = "updateSelection") or
    p = "porting/source-ownership/java/e/e/a/ModernShortsMenu280.java" and c.getName() = "addMenuRow" or
    p = "porting/source-ownership/fragments/batch9-header/java/e/e/a/SelectionD4.java" and
      (c.getDeclaringType().getName() = "SelectionD4" and
       (c instanceof Constructor or c.getName() = "a11y" or c.getName() = "action" or c.getName() = "added" or c.getName() = "catalogAll" or c.getName() = "catalogCheck" or c.getName() = "catalogChecked" or c.getName() = "catalogGeometry" or c.getName() = "catalogMount" or c.getName() = "catalogUpdate" or c.getName() = "detach" or c.getName() = "detailExit" or c.getName() = "detailMark" or c.getName() = "detailMount" or c.getName() = "detailUpdate" or c.getName() = "footerStyle" or c.getName() = "head" or c.getName() = "lambda$0" or c.getName() = "lambda$1" or c.getName() = "lambda$2" or c.getName() = "lambda$3" or c.getName() = "lambda$4" or c.getName() = "lambda$5" or c.getName() = "lambda$6" or c.getName() = "lambda$7" or c.getName() = "local" or c.getName() = "mark" or c.getName() = "menuStart" or c.getName() = "nativeEnabled" or c.getName() = "nativeFooter" or c.getName() = "nativeHeader" or c.getName() = "nativeUpdate" or c.getName() = "on" or c.getName() = "startIcon" or c.getName() = "tr" or c.getName() = "unmark") or
       c.getDeclaringType().getName() = "Header" and
       (c instanceof Constructor or c.getName() = "cmd" or c.getName() = "lambda$0" or c.getName() = "lambda$1" or c.getName() = "onDetachedFromWindow" or c.getName() = "onVisibilityChanged" or c.getName() = "replace" or c.getName() = "restore" or c.getName() = "update") or
       c instanceof Constructor and (c.getDeclaringType().getName() = "Mark" or c.getDeclaringType().getName() = "Anchor" or c.getDeclaringType().getName() = "State30") or
       c.getDeclaringType().getName() = "Mark" and c.getName() = "draw" or
       c.getDeclaringType().getName() = "Anchor" and (c.getName() = "clear" or c.getName() = "position" or c.getName() = "onLayoutChange") or
       c.getDeclaringType().getName() = "State30" and (c.getName() = "get" or c.getName() = "set")) or
    p = "porting/source-ownership/java/e/e/a/CatalogData281.java" and
      (c.getName() = "reorder" or c.getName() = "commitCatalog" or c.getName() = "index") or
    p = "porting/source-ownership/java/e/e/a/ShortsMetadata281.java" and
      (c.getName() = "date" or c.getName() = "response") or
    p = "porting/revisions/v2.7.3-dev.108/trace-java/e/e/a/ModernShorts.java" and
      c.getDeclaringType().getName() = "ModernShorts" and
      (c instanceof Constructor or c.getName() = "nicoidTraceCurrentAddMenu" or c.getName() = "button" or c.getName() = "cancelPrefetch277" or c.getName() = "cancelRequest" or c.getName() = "clearSearch" or c.getName() = "complete" or c.getName() = "nicoidTraceCurrentCookie" or c.getName() = "cooldown277" or c.getName() = "extend" or c.getName() = "fillInitialHome" or c.getName() = "finishMenu" or c.getName() = "icon" or c.getName() = "liftController" or c.getName() = "loadFeed" or c.getName() = "loadMoreHome" or c.getName() = "loadThumbnail" or c.getName() = "monitorRefresh" or c.getName() = "moveShortPreview" or c.getName() = "player" or c.getName() = "remember" or c.getName() = "renderHome" or c.getName() = "resetShortPreview" or c.getName() = "scopeHome277" or c.getName() = "search" or c.getName() = "slideShort" or c.getName() = "update" or c.getName() = "watchRefresh") or
    p = "porting/revisions/v2.7.3-dev.109/trace-java/e/e/a/ModernShorts.java" and c.getDeclaringType().getName() = "ModernShorts" and c.getName().matches("nicoidTraceComplete%") or
    p = "extensions/extension/src/main/java/e/e/a/ModernShorts.java" and c.getName() = "retryHome" or
    p = "porting/source-ownership/java/e/e/a/RelatedTabGlass280.java" and c.getName() = "visible" or
    (p = "porting/revisions/v2.7.3-dev.102/java/e/e/a/PlaybackTabReturn.java" or p = "porting/revisions/v2.7.3-dev.113/java/e/e/a/PlaybackTabReturn.java") and
      (c.getDeclaringType().getName() = "PlaybackTabReturn" and
        (c.getName() = "started" or c.getName() = "destroyed" or c.getName() = "matches" or c.getName() = "install" or c.getName() = "isPassive" or c.getName() = "protectsOther" or c.getName() = "explicitOther") or
       c.getDeclaringType().getName() = "Card" and
        (c.getName() = "run" or c.getName() = "onClick" or c.getName() = "refreshArtwork" or
         c.getName() = "displayedThumbnail" or c.getName() = "cachedThumbnail" or c.getName() = "blurredCrop" or c.getName() = "boxBlur")) or
    c instanceof Constructor and
      (p.matches("%/source-ownership/fragments/java/e/e/a/ModernShorts.java") and
        (c.getDeclaringType().getName() = "Item" or c.getDeclaringType().getName() = "Feed") or
       p.matches("%/source-ownership/fragments/java/e/e/a/CatalogReorder98.java") and c.getDeclaringType().getName() = "Item" or
       p.matches("%/source-ownership/fragments/java/e/e/a/PlaylistCatalogD2.java") and c.getDeclaringType().getName() = "Entry")
  )
select p, c.getName(), c.getDeclaringType().getName()
