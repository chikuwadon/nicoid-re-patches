#!/usr/bin/env bash
# No Gradle artifact is substituted for the canonical reviewed build.
set -euo pipefail
# The fixed candidate uses the JDK 21 ASM implementation for RewireCast.
# Keep the caller's Gradle/CodeQL JDK separate from this reproducible build.
export JAVA_HOME="${JAVA_HOME_21_X64:?Java 21 toolchain required for the canonical candidate}"
test -x "$JAVA_HOME/bin/java"
export PATH="$JAVA_HOME/bin:$PATH"
v=${1:-2.6.5-dev.1}
case "$v" in
  2.6.5-dev.1|2.6.5-dev.2|2.6.5-dev.3|2.6.5-dev.4) ;;
  *) echo "Unsupported canonical candidate: $v" >&2; exit 1 ;;
esac
revision=porting/revisions/v2.6.5-dev.1
cache="${RUNNER_TEMP:?}/patcher-candidate-inputs"
output="patches/build/libs/patches-$v.mpp"
base="$cache/patches-2.6.4.mpp"
mkdir -p "$cache" "$(dirname "$output")"
curl --disable --fail --silent --show-error --location --proto '=https' --proto-redir '=https' \
  --retry 2 --connect-timeout 10 --max-time 120 --max-filesize 48000000 -o "$base" \
  'https://github.com/chikuwadon/nicoid-re-patches/releases/download/v2.6.4/patches-2.6.4.mpp'
printf '%s  %s\n' d4d7e799cda55788c8fd52a1340c7db7e59939d7911f6ef9951ef3eec555e1c9 "$base" | sha256sum -c -
if [[ "$v" == 2.6.5-dev.1 ]]; then
  python3 -B "$revision/reproduce.py" --base "$base" --cache "$cache" --output "$output"
else
  parent="$cache/verified-2.6.5-dev.1.mpp"
  python3 -B "$revision/reproduce.py" --base "$base" --cache "$cache" --output "$parent"
  if [[ "$v" == 2.6.5-dev.3 || "$v" == 2.6.5-dev.4 ]]; then
    intermediate="$cache/verified-2.6.5-dev.2.mpp"
    python3 -B porting/revisions/v2.6.5-dev.2/reproduce.py --base "$parent" --cache "$cache" --output "$intermediate"
    parent="$intermediate"
  fi
  if [[ "$v" == 2.6.5-dev.4 ]]; then
    intermediate="$cache/verified-2.6.5-dev.3.mpp"
    python3 -B porting/revisions/v2.6.5-dev.3/reproduce.py --base "$parent" --cache "$cache" --output "$intermediate"
    parent="$intermediate"
  fi
  python3 -B "porting/revisions/v$v/reproduce.py" --base "$parent" --cache "$cache" --output "$output"
fi
python3 -B .github/scripts/verify_android_mpp.py "$output" "$v"
python3 -B porting/tests/test_mpp_archive_checks.py "$output" "$v"
python3 -B porting/patcher-compat/ci/test_canary.py
