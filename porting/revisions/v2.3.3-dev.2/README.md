# v2.3.3-dev.2 — cumulative UI motion, phase 2

Device-approved dev.1, CI 47028886174, CodeQL 47028886186, artifact 15682157444; MPP SHA-256 d28123674b55125bd8f6a0467d5bc02db5376d00f6d0fa224862001794dc1742. User requests a larger development increment. Reconstruct dev.1 from public v2.3.2 and require exact digest; then add the following in one candidate:

- AlertDialog content entrance: 180 ms, alpha 0.88 to 1, scale 0.98 to 1, decelerating; one shot per content view, skip existing motion, hidden/unattached content, and media hierarchies. Honor animator scale including disabled. Window close behavior unchanged.
- Popup menu feedback: clickable plain text rows get bounded native ripple. Focusable/touchable playlist creation menu gets native fade enter (140 ms) and exit (100 ms) if no existing transition. Held long-press menus retain immediate routing/dismissal.
- Common secondary and generated button feedback: contrast-based native RippleDrawable color for existing ripples only. Exclude CompoundButton and keep dev.1 action button styling.
- Existing Ui110 custom tab transitions: decelerating interpolation; preserve current duration, selection order, swipe routing and lifecycle. Main tab-strip indicator remains a separate task.

Compile typed Java against pinned Android SDK and D8. Transplant nine methods into existing FlatUi191, avoid new class count; wrap three existing methods and instrument two popup show sites and existing animator calls. Strictly verify each transformed method and all unrelated classes, 85 unchanged MPP members, no stock APK distribution. No change to checkboxes, preferences, SDK, resources, playback or comment renderers. Two artifacts max. Dev.1 reconstruction and new candidate generation still require CI; device visual/performance verification required. No release. Next: tab-strip indicator, thumbnails/list refresh, seek/control UI, broader transitions and final QA.
