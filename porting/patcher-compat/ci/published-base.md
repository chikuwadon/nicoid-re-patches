# Public parent contract for v2.6.6 development

The 11,512,798-byte public `patches-2.6.5.mpp` is an immutable **input**. Its release URL, byte count and SHA-256 (`bf34b496fe0f1ec6c98193ee6c1981686404df3b32a404c0b1c19502d7263233`) are pinned. Only this exact public file is reused. The tag recipe and full v2.6.5-dev.1–19 source history remain independently runnable, including the stable version-only promotion and byte/DEX/stock compatibility gates. Checking a download is not proving a rebuild.

For each new `v2.6.6-dev.N`, add the following to its revision directory:

- `candidate.json`: reviewed whole-output `mpp` digest; `public_parent` object with `version: "2.6.5"` and its `sha256`. A second `candidate.sha256`, if present, must agree.
- `reproduce.py --base PUBLIC --cache DIR --output TEMP`: apply the **entire cumulative source delta** from the public parent in one pass. Do not fetch private intermediate artifacts or quietly ignore a changed live source. Compare with the independent sequential reference at each new integration point, including the exact final digest and effective source ownership.
- `verify_aggregate.py --base PUBLIC --cache DIR --candidate TEMP` and `test_current.sh CACHE`: retain and extend affected regressions, DEX/member and effective-owner checks. A missing gate or differing bytes fail the job. Tests must not mutate their inputs.
- `trace_current.py WORK ANDROID PREVIOUS_INPUTS TOOL_CACHE JAVAC`: compile actual cumulative runtime and QA owners under the CodeQL tracer in addition to the inherited owners. A compiled artifact is not a replacement for a trace.
- Run the existing entry point `python3 -B .github/scripts/build-canonical-parallel.py VERSION` with JDK 21 in `JAVA_HOME_21_X64`, the normal Gradle JDK and `RUNNER_TEMP`. Only pure Gradle compilation overlaps packaging in the same workspace. Keep the full verified Patcher-host matrix on the new family until a separate app-only classification is proven. Keep stock-APK checks in their authorized environment.
- Local/public parent check: `python3 -B porting/patcher-compat/ci/published_base.py --cache TMPDIR --check-base`. A pre-existing file is rehashed; corruption causes failure rather than replacement. No private MPP/DEX is uploaded or cached. This command never creates a release or candidate.

Do not change the application version to benchmark CI. Compare real candidate runs only under like conditions; published parent acquisition time is not full end-to-end candidate time. Formal publication, immutable old releases and their gates are unaffected.
