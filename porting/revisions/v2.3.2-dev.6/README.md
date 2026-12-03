# v2.3.2-dev.6 — restore audited pruning on Patcher 2.8.1

SC-52D / Manager 2.10.1 / Patcher 2.8.1: dev.5 passed the initial SDK helper count check but failed at LateCastIntegration.kt:47. The earlier LegacyOkHttpPrune262.run version gate returns without pruning on modern patchers other than 2.7.0. The larger reference inventory was observed in this unpruned path, not an independently reviewed post-prune profile. Reject it.

Compared tagged v2.7.0 and v2.8.1 upstream BytecodePatchContext, PatchClasses, DexReadWrite and PatcherConfig: the connector returned identical contents. Explicitly allow these two modern versions, preserving exact APK/DEX/inventory hashes, compiler-state checks, ownership/ordinal checks, audits and rollback. Require 11,424 classes, 527 legacy SDK classes, normalized hash and complete-rebuild state before Cast migration; log observed counts and retain skip/rollback logs. Keep exact reviewed 13-signature reference preflight/rewrite/postflight and the late Cast guard.

Compile both host API generations; test explicit version policy, runtime reflection ABI, reviewed and negative profiles on both locked Desktop JARs. Reconstruct dev.2/dev.3 with historical sources. Compare dev.6 to exact dev.3, allowing only named host classes and version strings; preserve SDK digest, resources, unrelated classes and method delta. Two artifacts on successful CI. No original APK is available in this session, so full device application remains unverified. No release or minSdk change.

References: https://github.com/MorpheApp/morphe-patcher/tree/v2.7.0 and https://github.com/MorpheApp/morphe-patcher/tree/v2.8.1
