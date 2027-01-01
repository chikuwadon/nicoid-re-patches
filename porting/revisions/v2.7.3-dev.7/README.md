# v2.7.3-dev.7 — Phase 4 batch 5

The approved dev.6 is the comparison baseline, not a build input. The only
runtime input is official v2.7.2.

- Current Java represents six more actual nested classes: CatalogReorder98's
  ordering listener, the four PlaylistCatalogD2 listeners and the Shorts
  search drawable. The old definitions, including exact registration and
  binary metadata, remain unchanged. Prove the 13 catalog control paths
  and seven drawable method effects, with only final-field reads and exact
  finite-float expressions normalized. The enclosing projection shells are
  compiler-only and excluded.
- CommentSearchUi268.State now has Java source for all current behavior.
  Three narrowly proven register allocation differences (constructor local
  zero, attach dead arguments, open dead locals) are normalized to the
  accepted raw definition. No historical behavior patch remains on this
  type; the other six family definitions are exact.
- SelectionSurface263 is explicitly composite: its genuine Java source is
  compiled with original line tables, then the existing integrated history
  splice, same-root guard and wrapSource overlay are replayed in sequence
  with exact inputs and outputs. No duplicate consolidated overlay is used.
  The final runtime definition is byte-identical; this is not complete
  standalone Java migration of the glass lifecycle.
- The remaining sixteen ShortsBrowser generated adapters are reproducible
  from typed Java callback factories. Strict ECJ lambda capture/bootstrap
  binding compares the static/virtual MethodHandle target and existing
  runtime-defined method, and D8 emits the real invocation. The 16 generated
  adapter bodies and metadata are exact after only the pinned compiler
  number and verified debugger annotation projection. Neither the factory
  class nor placeholder aliases are packaged. Enclosing business logic has
  not moved. Both callback groups have explicit actual CodeQL extraction.
- Five additional ModernShorts leaves (active, prefetch cooldown, dp,
  color and tint) have a Java source owner with precise original ABI
  bridges. Their result, exceptions, state and Android boundary call
  ordering are checked on projected real DEX, not only source. All earlier
  21 migrated methods and registry entries are preserved.

No user-visible feature/design change, new dependency, permission or
network behavior. Current known migration remainder: 40 original actual
types still entirely or partially Smali, one explicit SelectionSurface
historical composite, zero unproven generated adapters in the reviewed
scope. Full high-risk lifecycle/transport, selection/drag, drawing and
storage flows remain on their verified Smali definitions until separate
equivalence and device checks. Official and dev publication require
separate approval.
