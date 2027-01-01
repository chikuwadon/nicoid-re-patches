# v2.7.3-dev.2 — Java UI ownership (phase 3)

The public v2.7.2 parent and user-tested v2.7.3-dev.1 runtime are unchanged
except for the development version label in this candidate. No behavior,
layout, animation, runtime library, registry, resource or SDK changes.

The authoritative current Java paths under `porting/source-ownership/java`
cover AppBarMotion273, IconMotion265, ControlChrome270, ShortsChrome274 and
ShortsPlayer276: 5 source files, 14 ECJ classes, 16 D8 definitions including
2 existing normalized synthetics. The separate javac target-8 extraction path
produces one additional 163-byte synthetic private-constructor marker
(`ControlChrome270$1.class`, no fields or methods). Its exact trace-only
class inventory and hash are independently checked; it is never a program
input to D8. The production ECJ inventory stays exactly 14 classes. The manifest pins both the previous
effective source and its new identical source; the parent and generated
full-definition SHA/bytes must match. Program-class inventory, registry
continuity, competing donors and final DEX definitions are checked. Identical
parent definitions are carried through without rewriting them. Subsequent
behavioral changes need an explicit replacement contract.

The current trace compiles these sources, the accepted mixed parser/bridge
and CommentSearch268 once, with the current parent ABI. It rejects changes
to the superseded v2.7.1-dev.1..7 Java batch inventory before replacing those
duplicate compilations. Earlier historical security-audit source sets remain
covered. The finalized CodeQL database must contain all eight current
authoritative source paths, with only the manifest-listed genuinely
historical audit paths separately allowed.

Run the same-version identity proof with
`python3 -B reproduce.py PUBLIC_PARENT CACHE OUTPUT.mpp --identity`.
Its raw and compressed candidate locks are the same as the accepted
v2.7.3-dev.1 recipe. Normal canonical build reconstructs dev.2 independently
from the same published parent, verifies all previous regressions and the
additional current-owner tests. No private intermediate MPP is needed by CI.

Same-version identity regenerated the accepted dev.1 file with exactly
11,696,775 bytes and SHA-256 e44284a18aac08369f2c3fbf3a0a4bfc65553552428a8e725fb2ad934fa3cfba.
The dev.2 candidate is 11,696,779 bytes, SHA-256
d809d36a034a719bdfe94b7564e5d73423f35d44d1f800111e56bfb2dd1ceb19.
Only the version owner and manifest change relative to dev.1.

This developer candidate is not authorized for publication.
Physical device rendering/performance of this candidate remains separate
from the byte-identical UI definition checks.
