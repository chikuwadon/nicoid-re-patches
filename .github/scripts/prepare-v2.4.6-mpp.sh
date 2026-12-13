#!/usr/bin/env bash
# Build and freeze the stable v2.4.6 MPP from the exact main source commit.
set -euo pipefail
cd "$(dirname "$0")/../.."
[[ "${GITHUB_ACTIONS:-}" == true && "${GITHUB_REF:-}" == refs/heads/main ]] || {
  echo "::error::Official preparation requires main Actions" >&2; exit 1;
}
[[ "${NICOID_OFFICIAL_RELEASE_APPROVED:-}" == APPROVE || "${NICOID_OFFICIAL_RELEASE_APPROVED:-}" == VERIFY ]] || {
  echo "::error::Explicit approval or verification required" >&2; exit 1;
}
grep -Fxq 'version = 2.4.6' gradle.properties

bundle=patches/build/libs/patches-2.4.6.mpp
./gradlew clean :patches:buildAndroid --no-daemon
python3 .github/scripts/verify_android_mpp.py "$bundle" 2.4.6
before=$(sha256sum "$bundle" | cut -d' ' -f1)
./gradlew :patches:generatePatchesList --no-daemon
python3 .github/scripts/verify_android_mpp.py "$bundle" 2.4.6
after=$(sha256sum "$bundle" | cut -d' ' -f1)
[[ "$before" == "$after" ]] || {
  echo "::error::generatePatchesList changed the compiled Android MPP" >&2; exit 1;
}
NICOID_OFFICIAL_RELEASE_APPROVED="$NICOID_OFFICIAL_RELEASE_APPROVED" bash .github/scripts/stage-v2.4.6-mpp.sh
python3 .github/scripts/verify-release-mpp.py record 2.4.6 "$bundle"
python3 .github/scripts/verify-v2.4.6-prepared-release.py 2.4.6
