# Patcher compatibility canary

These are executable test inputs, **not** Patcher versions permitted by the MPP.
Input hashes check bytes before running official binaries; no engine/compiler class is hash-gated in the application. The manifest's `Patcher-Version: 2.5.0` is a behavior target; it is not by itself evidence every old or future runtime works.

| Invocation | What it verifies |
|---|---|
| Private candidate, new app-only revision | Build once from the pinned published parent, check output digest, current official stable + preceding published stable + current official preview (if available), real MPP load and generated-APK fixture |
| Compatibility/recipe/host lock change, unknown diff, or private-build manual full input | Same canonical MPP loaded on 2.5.0, 2.8.2, 2.9.0, 2.9.1, 2.9.2-dev.3 and current official stable/preview (deduplicated); identical fixture inputs exercise real compiler behavior and failure paths |
| Weekly (default branch only) or manual immutable-MPP gate | Inspect official Patcher stable/preview and the repository's latest published MPP. Reuse a reviewed exact public tuple when unchanged; otherwise exercise the **published** MPP. No tags, feeds, credentials, stock APK access, data uploads or releases |
| Authorized local runner with `--stock` | All the above host checks plus actual load, apply, APK generation and output inventory of the same MPP against digest-checked stock 6.49. Retains outputs privately for canonical DEX/resource parity and device testing |

Routine app-only development uses the current matrix; manual runs, compatibility/recipe changes outside the new candidate folder, existing revision edits, dependency changes, unknown diffs and release preparation retain the full matrix. The strict new-candidate path guard fails closed. Older pins remain available for historical reproduction and the full release gate; no runtime compatibility is intentionally dropped. Preparation for a release or patch-engine change requires the full local stock matrix, independent semantic/DEX audit, and the existing app/CI gates. Stable/preview also exercise a synthetic valid ART v010 profile and malformed-profile stripping on the observed public removal/extension route (the actual stock carries no baseline profile). A successful public fixture is not an application apply, Android Manager installation, playback or Cast device test. The default branch need not be updated to run locally. The hosted script uses a JDK; optional `--ecj /path/to/verified/ecj.jar` supports an environment without javac.

    python3 -B porting/patcher-compat/ci/canary.py --mode full \
      --mpp /private/candidate.mpp --sha256 <reviewed-entire-MPP-sha256> \
      --stock /private/original-6.49.apk --cache /private/public-host-inputs \
      --work /private/fresh-output

`--work` must not exist. Only fixed-owner public HTTPS assets are fetched; failed integrity checks, missing assets or missing host coverage are **not** replaced by an older version or counted as passes. When Patcher releases precede a Desktop embedding the same engine, a clearly marked **UNTESTED** alert requires provisioning an official matching build. Add verified host fixtures upon review; do not alter runtime eligibility. Check `receipt.json`, inspect a nonzero exit (adapter/fixture failure vs. new engine requiring private stock verification), and compare generated APKs on the authorized host. No binary output belongs in a public cache, release or Actions artifact.

`public-witness.json` (when present) records only SHA-256 digests and outcomes of a separately verified *published* MPP + original stock + real host combination; never hand-promote a synthetic result or use a candidate verification as evidence for a public release. Use `--force` to bypass its fast path. Even a missing physical device is not reported as an incompatibility. Fail-on-new-runtime is a review signal, distinct from an observed application regression. Future candidate generators should call the same loader/fixture gate with their own canonical whole-MPP SHA; never fall back to a generic Gradle artifact.
