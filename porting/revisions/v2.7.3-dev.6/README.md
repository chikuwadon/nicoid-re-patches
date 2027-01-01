# v2.7.3-dev.6 — Phase 4 batch 4

The device-approved dev.5 MPP is the comparison baseline; the public stable
v2.7.2 remains the sole source-build runtime input.

- Real Java fragments: PlaylistCatalogD2.Cover/Labels, ShortsBrowser.Cards/
  OrderRows/anonymous scroll listener. Cover is non-debug exact; four
  adapter definitions require the pinned scoped symbolic proof on all 15
  acyclic paths of fields/calls/cast/branch/return. The scroll listener's
  compiler-only capture flags and original constructor signature annotation
  are retained; Cards keeps its exact prior raw Collections.emptyList
  call despite D8's known EMPTY_LIST canonicalization. No arbitrary opcode
  or ABI normalization. Existing source shells are excluded.
- 32 D8-generated ModernShorts adapters: reproducible from the existing
  real Java lambda definitions plus compilation-only source. Every capture,
  field, method, target, instruction/register and accepted class is exact.
  Only D8 debugger metadata and a pinned synthetic name are projected.
  This does not migrate the obsolete enclosing source implementation.
  All eight enclosing types and the support class, and the debugger
  annotation, are never runtime donors. No duplicate CodeQL source compile.
- CatalogOrder276: order/ID validation and normal editing state guard.
  ShortsFlow276: existing feed filtering/cap/dedup, saved-order rank,
  preference lookup, short preview clamp and reset duration.
  Seven verified leaf bridges preserve the exact existing ABI/header
  and annotated methods. Previous 14 Java leaf methods remain unchanged.
- New helper types have restricted real compile-only parent ABI and
  exactly two new JVM/Manager registrations. The final candidate keeps
  all previously migrated owners/registrations, Android compatibility,
  no added library, permissions, network or new user-visible design.

The prior State composite, Selection state reflection and Mark drawing,
Shorts SearchGlyph and unproven callbacks/outer lifecycle and transport
remain unchanged. The 32 generated adapters are tracked separately from
five actual Java type ownership transfers; seven partial methods do not
count as complete enclosing classes.

Same-version dev.5 proof: 11,697,305 B / SHA-256
eb45129339b9415ae3bc75f149b01e056750645f4dae23b137fbb1d46a4efd37,
exact all-byte equality. The dev.6 candidate is pinned by candidate.json.
No publication, tag, main or feed changes; no private binary artifacts.
