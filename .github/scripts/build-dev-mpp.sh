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
get_input https://github.com/chikuwadon/nicoid-re-patches/releases/download/v2.4.1/patches-2.4.1.mpp \
    28f7fdf06165b6e06393bf74be2dc12a5063379fabd7c5063062ed5f0ea2ca4f patches-2.4.1.mpp
get_input https://repo.maven.apache.org/maven2/org/robolectric/android-all/9-robolectric-4913185-2/android-all-9-robolectric-4913185-2.jar \
    cf4aed5e458deb48ddc0ca92fc25156e6f478d9d5c1d948cdd1817a67ee11b32 android.jar
get_input https://repo.maven.apache.org/maven2/org/eclipse/jdt/ecj/3.39.0/ecj-3.39.0.jar \
    01f5a92ac19bb2b3bf85e295a68f2c73c264369109158b566ce9b490af982948 ecj.jar
get_input https://dl.google.com/dl/android/maven2/com/android/tools/r8/9.5.29/r8-9.5.29.jar \
    f8c762ff84640b10083b934a47278758a7665977e618fab0c927fff00521dea3 r8.jar
get_input https://github.com/MorpheApp/morphe-desktop/releases/download/v2.6.3/morphe-desktop-2.6.3-all.jar \
    21f8c7a3f92a809d1d0f1927e6cd132eb3c0b5cc044341f55a3892ae90254628 morphe-desktop-2.6.3-all.jar
get_input https://downloads.gradle.org/distributions/gradle-9.9.3-bin.zip \
    4f2135b741f272acc88c168a52202a0a63fceee0cd61ee753da79694cd2b1e4b gradle-9.9.3-bin.zip
python3 "$revisions/v2.3.0-release/tools/prepare_ci.py" "$inputs" --smali-only
work=$(mktemp -d)
trap 'rm -rf "$work"' EXIT
bash "$revisions/v2.4.2-dev.1/build_candidate.sh" "$inputs/patches-2.4.1.mpp" "$inputs" "$work/base.mpp" 2.4.2-dev.3
version=2.4.2-dev.5
candidate="nicoid-re-v$version"
python3 "$revisions/v$version/build_candidate.py" "$work/base.mpp" "$inputs" \
    "$inputs/gradle-9.9.3-bin.zip" "$output/$candidate.mpp"
if [[ -n "${GITHUB_OUTPUT:-}" ]]; then
    echo "artifact=$candidate-mpp" >> "$GITHUB_OUTPUT"
    echo "path=$output/$candidate.mpp" >> "$GITHUB_OUTPUT"
fi
