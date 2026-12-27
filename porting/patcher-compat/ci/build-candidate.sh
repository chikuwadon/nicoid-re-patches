#!/usr/bin/env bash
# No Gradle artifact is substituted for the canonical reviewed build.
set -euo pipefail
# The fixed candidate uses the JDK 21 ASM implementation for RewireCast.
# Keep the caller's Gradle/CodeQL JDK separate from this reproducible build.
export JAVA_HOME="${JAVA_HOME_21_X64:?Java 21 toolchain required for the canonical candidate}"
test -x "$JAVA_HOME/bin/java"
export PATH="$JAVA_HOME/bin:$PATH"
v=${1:-2.6.5-dev.1}
if [[ ! "$v" =~ ^2\.6\.5-dev\.([1-9][0-9]{0,2})$ ]]; then
  echo "Unsupported canonical candidate: $v" >&2; exit 1
fi
count="${BASH_REMATCH[1]}"
# Validate the complete contiguous chain before fetching or compiling anything.
for ((i=1;i<=count;i++)); do
  stage="2.6.5-dev.$i"
  test -f "porting/revisions/v$stage/reproduce.py"
done
cache="${RUNNER_TEMP:?}/patcher-candidate-inputs"
output="patches/build/libs/patches-$v.mpp"
base="$cache/patches-2.6.4.mpp"
mkdir -p "$cache" "$(dirname "$output")"
curl --disable --fail --silent --show-error --location --proto '=https' --proto-redir '=https' \
  --retry 2 --connect-timeout 10 --max-time 120 --max-filesize 48000000 -o "$base" \
  'https://github.com/chikuwadon/nicoid-re-patches/releases/download/v2.6.4/patches-2.6.4.mpp'
printf '%s  %s\n' d4d7e799cda55788c8fd52a1340c7db7e59939d7911f6ef9951ef3eec555e1c9 "$base" | sha256sum -c -
# Reuse exactly one locally produced, checksum-verified parent per stage.
# Do not persist or upload any of these private intermediates.
parent="$base"
for ((i=1;i<=count;i++)); do
  stage="2.6.5-dev.$i"
  if [[ "$stage" == "$v" ]]; then
    python3 -B "porting/revisions/v$stage/reproduce.py" --base "$parent" --cache "$cache" --output "$output"
    break
  fi
  intermediate="$cache/verified-$stage.mpp"
  python3 -B "porting/revisions/v$stage/reproduce.py" --base "$parent" --cache "$cache" --output "$intermediate"
  parent="$intermediate"
done
python3 -B .github/scripts/verify_android_mpp.py "$output" "$v"
python3 -B porting/tests/test_mpp_archive_checks.py "$output" "$v"
python3 -B porting/patcher-compat/ci/test_canary.py
python3 -B porting/patcher-compat/ci/test_current_eligible.py
