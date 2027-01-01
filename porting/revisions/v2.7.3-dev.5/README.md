# v2.7.3-dev.5 — Phase 4, batch 3

Current explicit owners build from the published v2.7.2 MPP. Compare with
dev.4 (which differs from actual-device-approved dev.3 only by the version).

- ModernShorts.Home/State/Result join the existing nested Java owners. The
  actual enclosing runtime class remains Smali. Compile-only shells are
  removed; exact generated pins, final non-debug code, ABI, annotations and
  narrowly scoped existing synthetic constructor flags are checked. Retain
  the accepted raw final definitions, including line tables.
- CommentSearchUi268.Glyph now has a Java-only exact definition. The new
  canonical Java source generates all six other-than-State types exactly;
  the State-only historical patch remains pinned with the existing
  supplemental compilation-only ABI. All seven final definitions are exact.
  State's Java-only probe has additional field reads and register changes,
  so that composite owner is intentionally retained.
- CatalogLogic275: fold/match/normalize/outside/tailPadding/currentGroup/
  changed. ShortsLogic275: nextAnchor/thumbnail and private thumbnail
  selection helper. Existing ABI, method headers, other methods and
  current call routes are retained. RuntimeLeafSequence composes the
  existing five RuntimeLogic274 leaves with the new nine methods only if
  whole-class before/after pins match and every bridge signature is
  disjoint. The real final definitions and registrations are mandatory.
- Thumbnail selection eliminates the old two array construction sites
  (one to three arrays per call) while keeping the exact HTTPS/key/object
  precedence and behavior. The actual DEX oracle compares catalog and
  Shorts branches, malformed/Unicode/overflow/exception cases and mutable
  anchor state. No new runtime library, permission, network request, UI
  feature or dependency update. Actual device timing remains unmeasured.
- Source tracing selects each current owner exactly once. Previous
  genuinely historical security-audit paths and the entire earlier
  regression suite remain covered. Historical test files are strictly
  adapted only after their existing pins and real new bridges are verified.

The prospective Java-only CommentSearch State, Selection State30 and
Playlist Labels, plus Shorts Browser Cards/OrderRows/SearchGlyph probes
do not match the complete current non-debug instructions; they remain
unchanged. Network, playback, selection persistence, glass lifecycle and
unproven UI migrations are separate review boundaries.

Same-version identity before new leaf execution: 11,697,225 B,
SHA-256 79eb3d24b9cf9e67244b1463d9dc7bddf30b2a05421ab7efee6307c70097f2a6.
Glyph-only final all-seven-definition identity was separately verified.
New dev.5 candidate: 11,697,305 B, SHA-256 eb45129339b9415ae3bc75f149b01e056750645f4dae23b137fbb1d46a4efd37,
raw SHA-256 7c2bdeb403d80a3a270884e70754a628a51c1204d42e33c95be0476b9309c2c2. The exact final current owner recipe is
then rebuilt against this fixed lock with all tests.

No main, tag, release or feed changes. No private MPP on GitHub artifacts.
