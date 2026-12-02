# v2.3.2-dev.3 — gated R8 Cast integration candidate

Reviewed base: v2.3.2-dev.2 / MPP SHA-256 fe0d984761342c5ef54b15daa2553f77b7eefaf0eb2dd94265db1092b71964cb. Device report: SC-52D Android 16, 18,631 final classes, 12,997,031-byte APK, 9.277 s total patch time, 440 MB peak heap. Exact installed MPP hash not independently read.

The dev.2 standalone R8 9.5.29 audit measured 7,740 → 3,209 classes and 8,969,756 → 2,419,608 raw DEX bytes. 59 resolved artifacts, no duplicate classfiles within donor; 172 relocated app counterparts are candidates, not proven equivalent. These figures are not whole-app savings.

## Integration
- Reconstruct and verify exact dev.2 MPP before using it as the base
- Generate extra R8 keep rules from external helper/native/entrypoint type references, exact reflection strings and existing merged resource class names; retain R classes and declared GMS/bridge ABI
- Rebuild D8 and R8 donors with same dependencies; check official six AAR hashes and resolved runtime identity
- Verify donor resource IDs against existing merged resources and protect R field constants / initializer code; preserve existing binary manifest, resource table and all resource files unchanged
- Relocate the R8 donor to existing private namespace, exclude only the previously shared ListenableFuture interface, preserve repaired app entrypoint DEX bytes
- Require old D8 inventory equivalence apart from the one already-pruned lambda; check protected class/member ABI, type closure and absence of new unresolved internal member sites
- Verify rebuilt MPP differs from dev.2 only in Cast SDK DEX and version strings; require actual DEX and MPP size reduction
- Deliver MPP, source diff, SHA256 and audit only after gates pass

The source is committed on dev, but the root Gradle version remains 2.3.2-dev.2 deliberately until the new SDK input is validated and can become a reproducible canonical input. The independent candidate builder stages 2.3.2-dev.3 only with explicit audited R8 payload and report; it cannot fall back to the old SDK under the new version. This avoids accidentally delivering a non-optimized dev.3 through the normal Gradle job. No formal release, no minSdk change, no modification of the ambient/comment improvements. Standalone comparison job is manual-only while the integrated CI repeats the comparison with stronger rules, saving duplicate builds.

Stock APK is not available in the current connector session. The boundary audit covers the exact existing MPP, not all stock app code or runtime reflection / Binder interactions; Morphe application, Android runtime and a real receiver still need testing. No speculative deduplication or version updates in this phase. A failed gate is a blocker, not permission to weaken ABI or resource checks. Keep dev.2 as the safe fallback.

## CI 46929932773
Exact dev.2 reconstruction, D8 and R8 donor build, six locked SDK AAR digests, 59 dependency coordinates, 2,050 resource IDs and CodeQL all passed. Additional 1,774 keep rules yielded 7,740 → 5,473 donor classes and 8,969,756 → 5,969,400 DEX bytes. The integration gate stopped at CoroutineDebuggingKt.<clinit>()V. Treat only non-R class VM initializers as implementation, not callable ABI, in the R8 comparison; the D8 reference and R/styleable initializers remain strict. Compare all protected classes and emit the complete ABI difference report before rejecting. No candidate has passed the full integration gate yet.

## Manual CI recovery
If a push has no associated check runs, use Actions → Private patch build → Run workflow → dev. Rerunning a failed historical run uses its original commit, not the current dev HEAD. The integration candidate remains gated and does not publish a release. Do not modify the workflow or bypass verification solely to retrigger CI.
