# v2.7.3-dev.104 — related-list tab glass continuity

The current canonical recipe replays the exact dev.103 raw checkpoint
on the published v2.7.2 parent. The previous integrated playback and
source-ownership checkpoints remain mandatory; only the final MPP is
compressed.

An active related-video list is a native list fragment under the inline
video-content slot. Previous inset selection took the player-page branch
with no information button, so it required a player pager even for this
list. The ordinary-list branch intentionally excluded inline children.
Use the active existing native list only, validate its visible, attached,
positive-area same-root tagged slot and exclude player pager ancestry.
If that list is stale or unavailable, restore original padding rather
than select another pager. For actual player/information/ordinary-list
routes use the previous exact code. Shared Glass appearance, preference,
top/bottom placement, selection, padding/clip restoration, security and
sampling rules remain authoritative.

The manifest pins the original and final UiDialogs owner, the single
modified method and the Java selector, including actual D8/registry pins.
The final candidate must prove the reversible insertion: all previous
instructions and control flow of this method (including all playback
calls), the other 412 incoming hooks, all 103 playback definitions, 1,527
resolved targets, 835 reference keys, and original 20 dual registrations
remain exact. Both new runtime registration entries (one type) are
verified. No playback state, feature, theme values or dependencies change.
The existing 53 migrated leaves and 73 callback proofs remain mandatory.
The related-list regression uses actual DEX bodies with Android host
boundary doubles; physical rendering is not established by the host.

This corrective candidate does not advance the selected Phase4 migration
scope (11 remaining). No release, tags or feed changes are authorized.
