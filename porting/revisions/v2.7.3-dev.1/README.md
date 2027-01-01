# v2.7.3-dev.1 — Java/Kotlin mixed owner (phase 2)

The canonical input is the public v2.7.2 MPP (12,014,018 bytes,
SHA-256 b617940948c72e23ea14cc536ff1400ea914a8967e928397958d550eac236c90).
The reviewed application delta is the unchanged Java static parse ABI
delegating to one Kotlin time-parser type and the corresponding two
mandatory-class registry insertions; only the version owner is additionally
changed. No UI, parser semantics, account settings import, other helper,
runtime dependency, or SDK changes.

`ownership.json` declares the original and generated Smali hashes for the
five source-compiled types. Only the Java parse body is replaced; the three
nested types and all other Java methods must remain canonical-identical.
Kotlin compiler 2.4.21 and its host-only closure are pinned in
`porting/source-ownership/kotlin-tool-lock.json`. The compiler/stdlib/stub
JARs are never included in runtime DEX. The projected ABI restores only the
verified actual public-parent `IconMotion265.OVERFLOW:I = 0x23` compile-time
constant so Java code generation stays identical to the existing UI owner.
The historical ABI emitter's default output is unchanged.

The authoritative trace compiles the actual Kotlin and Java sources once.
Older ShortsCard274 snapshots remain available for historical reproduction
but no longer compete with the current trace owner. The finalized CodeQL
database must contain both authoritative parse callables and no historical
ShortsCard274 parse owner. Existing cumulative regression, settings import,
source ownership and old Patcher host validations remain required.

The new locked candidate is 11,696,775 bytes,
SHA-256 e44284a18aac08369f2c3fbf3a0a4bfc65553552428a8e725fb2ad934fa3cfba.
The size reduction versus v2.7.2 is principally compression; this is not a
claim of runtime performance or device validation. This developer candidate
is not authorized for publication.
