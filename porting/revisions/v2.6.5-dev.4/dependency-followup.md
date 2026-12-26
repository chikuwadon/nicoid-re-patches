# Dependency follow-up (2026-12-27)

Baseline: dev.3 commit 2c08322260f7033a2822596bf99fdfc6f20aedb2.
Comparison against v2.6.4 dependency handoff baseline
d8c179c3074a7d33734bea67866bd75291785394 shows no dependency catalog,
Gradle settings, package manifest or npm lock changes. The version in
gradle.properties is the only matching version configuration change.
The actual payload partition preserves all class definitions except
four app-specific changes; Media3, Material and Cast payloads are unchanged.

Current official release checks: Morphe Patcher 2.9.1, Desktop 2.8.0,
Gradle 9.9.4, MDC 1.14.0, semantic-release 26.0.3,
CodeQL CLI 2.27.7. The Okio and OkHttp official changelogs list 3.19.0
and 5.5.1 respectively. Do not replace those with prereleases or
independently force transitive majors. The device's newer development
Patcher is a compatibility target, not a mandatory build-tool version.
Existing Kotlin host and ABI holds remain pending evidence of safe upgrades.

Dev.3 dependency submission 51984914451 completed successfully,
including the resolved JUnit check and Maven registry comparison.
Graph artifact 17925772927 and Maven audit artifact 17926820218 were
listed, but their binary contents could not be retrieved using the
available repository connector. Thus the exact current per-GAV differences
and all npm latest dist-tags are not claimed independently rechecked.
The prior detailed v2.6.4-dev.18 inventory is retained, not passed off as a
new measurement. No new library versions were adopted without ABI evidence.

Next evidence: retrieve the graph and Maven version audit artifacts and
the strict-peer npm outdated report, join by owning edge/configuration,
and compare compatible wanted/latest. Preserve all fixed historic
inputs and publication guards. Evaluate current app legacy library ABI
before any replacement; no speculated version labels.
