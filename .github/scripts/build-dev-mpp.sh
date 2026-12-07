#!/usr/bin/env bash
set -euo pipefail
root=$(cd "$(dirname "$0")/../.." && pwd -P)
inputs=$(realpath -m "$1")
output=$(realpath -m "$2")
revisions="$root/porting/revisions"
mkdir -p "$inputs" "$output"
get_input() {
    local url=$1 expected=$2 path="$inputs/$3"
    if [[ ! -f "$path" ]]; then
        curl --proto '=https' --proto-redir '=https' -fLsS --retry 2 --max-time 180 "$url" -o "$path.part"
        echo "$expected  $path.part" | sha256sum -c -
        mv "$path.part" "$path"
    fi
    echo "$expected  $path" | sha256sum -c -
}
get_input https://repo.maven.apache.org/maven2/org/robolectric/android-all/9-robolectric-4913185-2/android-all-9-robolectric-4913185-2.jar \
    cf4aed5e458deb48ddc0ca92fc25156e6f478d9d5c1d948cdd1817a67ee11b32 android.jar
get_input https://repo.maven.apache.org/maven2/org/eclipse/jdt/ecj/3.39.0/ecj-3.39.0.jar \
    01f5a92ac19bb2b3bf85e295a68f2c73c264369109158b566ce9b490af982948 ecj.jar
get_input https://dl.google.com/dl/android/maven2/com/android/tools/r8/9.5.29/r8-9.5.29.jar \
    f8c762ff84640b10083b934a47278758a7665977e618fab0c927fff00521dea3 r8.jar
python3 "$revisions/v2.3.0-release/tools/prepare_ci.py" "$inputs" --smali-only
work=$(mktemp -d)
trap 'rm -rf "$work"' EXIT
baseline="$inputs/nicoid-re-v2.4.2-dev.5.mpp"
baseline_sha=289bde17c422613791b81948d584e1ac3cf9833c0f5be21d8f4635ece5be371a
if [[ ! -f "$baseline" && -n "${GH_TOKEN:-}" && -n "${GITHUB_REPOSITORY:-}" ]] &&
        gh api "repos/$GITHUB_REPOSITORY/actions/artifacts/16033928649/zip" > "$work/base.zip"; then
    python3 - "$work/base.zip" "$work/nicoid-re-v2.4.2-dev.5.mpp" <<'PYCODE'
from pathlib import Path
from sys import argv
from zipfile import ZipFile

with ZipFile(argv[1]) as archive:
    if archive.namelist() != ["nicoid-re-v2.4.2-dev.5.mpp"]:
        raise ValueError("Unexpected development baseline artifact")
    Path(argv[2]).write_bytes(archive.read(archive.namelist()[0]))
PYCODE
    echo "$baseline_sha  $work/nicoid-re-v2.4.2-dev.5.mpp" | sha256sum -c -
    mv "$work/nicoid-re-v2.4.2-dev.5.mpp" "$baseline"
fi
if [[ ! -f "$baseline" ]]; then
    get_input https://github.com/chikuwadon/nicoid-re-patches/releases/download/v2.4.1/patches-2.4.1.mpp \
        28f7fdf06165b6e06393bf74be2dc12a5063379fabd7c5063062ed5f0ea2ca4f patches-2.4.1.mpp
    get_input https://github.com/MorpheApp/morphe-desktop/releases/download/v2.6.3/morphe-desktop-2.6.3-all.jar \
        21f8c7a3f92a809d1d0f1927e6cd132eb3c0b5cc044341f55a3892ae90254628 morphe-desktop-2.6.3-all.jar
    get_input https://downloads.gradle.org/distributions/gradle-9.9.3-bin.zip \
        4f2135b741f272acc88c168a52202a0a63fceee0cd61ee753da79694cd2b1e4b gradle-9.9.3-bin.zip
    bash "$revisions/v2.4.2-dev.1/build_candidate.sh" "$inputs/patches-2.4.1.mpp" "$inputs" "$work/base.mpp" 2.4.2-dev.3
    python3 "$revisions/v2.4.2-dev.5/build_candidate.py" "$work/base.mpp" "$inputs" \
        "$inputs/gradle-9.9.3-bin.zip" "$work/nicoid-re-v2.4.2-dev.5.mpp"
    echo "$baseline_sha  $work/nicoid-re-v2.4.2-dev.5.mpp" | sha256sum -c -
    mv "$work/nicoid-re-v2.4.2-dev.5.mpp" "$baseline"
fi
echo "$baseline_sha  $baseline" | sha256sum -c -
version=2.4.2-dev.6
candidate="nicoid-re-v$version"
python3 "$revisions/v$version/build_candidate.py" "$baseline" "$inputs" "$output/$candidate.mpp"
python3 "$root/.github/scripts/verify_runtime_inventory.py" "$output/$candidate.mpp" "$version"
if [[ -n "${GITHUB_OUTPUT:-}" ]]; then
    echo "artifact=$candidate-mpp" >> "$GITHUB_OUTPUT"
    echo "path=$output/$candidate.mpp" >> "$GITHUB_OUTPUT"
fi
