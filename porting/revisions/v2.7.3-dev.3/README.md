# v2.7.3-dev.3 — Java/Kotlin migration phase 4, batch 1

The published v2.7.2 MPP remains the authenticated input; the comparison
baseline is the device-approved v2.7.3-dev.2. This is a bounded migration
batch, not a rewrite of all remaining Smali.

## Complete identity families

The latest effective NgWidgets269, SeriesProgress268 and SeriesProgressUi268
Java source files are now authoritative under `porting/source-ownership/java`.
The reviewed Smali updates for the connected action's EXPAND role, the
search-field tag and the Shorts series action are explicitly applied to the
historical Java source. The manifest requires exact source edits and exact
final generated/parent definitions (Ng 26, series 35). Only existing D8
synthetic names are normalized using reviewed one-to-one mappings. All 61
definitions and their existing registration are retained; no behavior,
appearance, persistence or layout is changed. The same-version identity
route is `reproduce.py <public parent> <cache> <output> --identity`.

## New source-owned runtime leaves

Five existing leaf operations are compiled from RuntimeLogic274.java:
deterministic Shorts rank and comment count precedence, catalog folder
middle/allowed operation and wrapping decision. The three existing caller
types preserve their declarations and all unrelated methods. The reviewed
bridges call one generated Java type; commentCount277 retains the existing
Item.comments field assignment. Both registries add only the new leaf type
in addition to the inherited Kotlin type. The same public parent is used,
without an intermediate private MPP.

Exact old/new method and full owner hashes, generated type SHA, duplicate
owner checks, unchanged UI definitions, both registries and independent
executed DEX/JVM parity are mandatory. The old Shorts fixtures are adapted
only in their verified temporary copies, after historical input and patch
SHA validation, with exact new bridge pins. Earlier CodeQL security audit
sources remain; current real Java callables and the existing Kotlin parser
and Java ABI bridge must be extracted and checked.

Further candidates, including BookmarkUi268/CommentSearchUi268, full
ModernShorts or ShortsBrowser (fetch/cancel), library presentation and
persistent selection/reorder, SelectionSurface glass lifecycle, need their
own method/definition and device validation. No unsupported source
replacement is silently performed. No new dependencies, runtime library,
UI features or publication operations are introduced.

Actual identity rebuild: 11,696,779 B, SHA-256
d809d36a034a719bdfe94b7564e5d73423f35d44d1f800111e56bfb2dd1ceb19,
byte-identical to approved dev.2. The dev.3 candidate is 11,697,225 B,
SHA-256 11071d850b78b0ea01545e0d3b9b47221b7f376a99dac9a6078fc62366cadb73.
