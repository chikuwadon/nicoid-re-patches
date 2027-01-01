# v2.7.2 release preparation (not authorized)
- Candidate: stable version-only promotion of the device-approved v2.7.2-dev.1.
- Approved dev SHA-256: 541b1c5658991a5e1e5b435a1bc147fddb957d6e38839056c408ef8ee5279224
- Stable SHA-256: b617940948c72e23ea14cc536ff1400ea914a8967e928397958d550eac236c90 (12,014,018 bytes)
- Full helper disassembly: 4,279 classes, no added/removed class, only PatchVersion237 changed from approved dev.1 (one version string). SettingsBackup unchanged.
- MPP payload differences: manifest version and helper DEX version owner only. Existing libraries, feature code, UI and payloads unchanged.
- Build and validation use pinned immediately previous public v2.7.1; inherited actual-MPP regressions use the pinned public v2.7.0 fixture without rebuilding it.
- Release notes and Morphe metadata preview prepared; the notes contract is intentionally **not authorized**.
- Before publication: complete dev CI, approve release notes/date and publication explicitly, advance main to the reviewed stable preparation, complete all four exact-main CI checks, then use only the dedicated fixed gate. No tag, release, or feed update before approval.

## Existing security finding (2027-01-01)
Dependabot #18 (GHSA-2xrw-5p2q-h55j / CVE-2026-162278) is an existing High-severity alert opened 2026-12-31: js-yaml 4.3.2, development-only transitive npm dependency from cosmiconfig, patched version 4.3.3. No dependency manifests were modified by this repair. It is not an Android runtime dependency, but affects availability of relevant developer/release tooling. Per scope, this preparation does not update it or dismiss the alert. Review and decide separately before publication; the notes contract remains unauthorized.
