# 2.6.7 stable preparation

**Superseded:** a new dev.4 TLS compatibility candidate is under review. This previously prepared stable candidate, its notes and its pins remain historical evidence only; do not publish or enable its publication contract. Review and prepare a new version-only promotion only after the new development candidate is accepted.

This is an unapproved preparation, not general publication. The accepted
development parent is 2.6.7-dev.3 at
`62cf7d4cc54a2ef16c0a8e2e643815d9fffc34d0`. It is not needed as a build
input: the current stable canonical recipe composes the final reviewed
owners and the literal-only display patch directly from public v2.6.6.

    python3 -B porting/patcher-compat/ci/current_build.py --build /absolute/verified/public-input-cache
    python3 -B porting/revisions/v2.6.7-release/test_promotion.py

The independent, locally authorized accepted-version promotion is
`reproduce.py --base-dev3 ... --cache ... --output ...`. It is not the hosted
build route. The direct public-source output must match that exact raw and
compressed SHA. The dev.3 source-owner defaults and historical locks remain
unchanged. The independent parity verifier is
`verify.py DEV3 STABLE --cache /absolute/verified/public-input-cache`;
optional `--applied DEV_APK STABLE_APK` checks actual stock-applied parity.
Do not save private MPPs or APKs in public build caches/artifacts.

The draft notes contract has `publication_authorized: false`. The existing
Morphe feed remains the prior published version. The read-only metadata
preview is `online-metadata.py --dry --output /new/local/directory`.
Publication requires explicit approval of the notes, actual JST date and
this exact candidate, the separate main CI checks, no existing tag/release,
and explicit manual release confirmation. No general publication is implied
by an accepted development MPP or this preparation.

The legacy WebView configuration is unchanged from the accepted dev.3.
Actual affected-device TLS restoration and device CT/revocation/OEM parity
are still unverified. See the accepted source's TLS verification report;
do not infer these results from a general user-device approval.
