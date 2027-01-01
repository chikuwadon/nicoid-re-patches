# v2.7.3-dev.4 — Java/Kotlin migration Phase 4, batch 2

This is a source-ownership batch using the published v2.7.2 MPP, not a
behavior/UI rewrite. The approved v2.7.3-dev.3 is the comparison baseline.
The previous identity families and the five pure Java runtime leaves
are inherited under their exact pinned owners and existing ABI.

- BookmarkUi268/Bookmarks268/BookmarkMeta269: 53 final helper definitions.
  The existing row glyph/motion updates are incorporated into Java. Forty
  one-to-one D8 synthetic aliases are reviewed; 52 definitions match
  directly. The one Cell.bindRow region differs only in register
  allocation: exact hashes plus executable symbolic 8-path/live-in proof
  and scoped normalization are mandatory. Final inherited types are exact.
- CommentSearchUi268: five Java-generated definitions and two composite
  definitions (Glyph/State). The current commentRanges route is in Java;
  the previous exact Smali motion/lifecycle overlays remain explicitly
  owned, reproduced after pinned generation and canonicalized. They are
  not declared fully converted to Java. Actual supplemental CommentSearch
  and Fragment compiler ABI is isolated and cannot be delivered.
- ModernShorts.Item/Feed, CatalogReorder98.Item, PlaylistCatalogD2.Entry:
  genuine Java nested data fragments. The three enclosing shells are
  compile-only, all removed before D8. Exact generated/final pins require
  identical non-debug code and ABI; the existing Feed synthetic constructor
  flag is retained. The original accepted debug lines are retained.

Full definitions, references, JVM/Manager registries, user data/NG/series/
bookmark/shorts behavior and inherited regressions are maintained. The
canonical build always uses the published parent as its runtime input.
The optional local same-version identity-cache is only for exact verified
ZIP compression stream reuse from the already accepted MPP; it is not a
source or runtime input and is never required by hosted CI.

Whole ModernShorts/ShortsBrowser fetch/lifecycle and catalog selection/
reorder/Glass ownership remain separate higher-risk Smali migration work.
No release, main update, new runtime library or product feature is included.

Actual same-version identity result: 11,697,225 B, SHA-256
11071d850b78b0ea01545e0d3b9b47221b7f376a99dac9a6078fc62366cadb73,
byte-identical to approved dev.3 (raw SHA
44c9d1abb452910f29b79a9f7913b30802821be7de73f587e81105daba1a2e1a).
The dev.4 candidate built from the published parent with reference
compression is 11,697,225 B, SHA-256
79eb3d24b9cf9e67244b1463d9dc7bddf30b2a05421ab7efee6307c70097f2a6,
raw SHA 5a2191c030e5d4f6df5406e45acaf5ef53d009a0f047adad2a437b54eb8efa8d.
