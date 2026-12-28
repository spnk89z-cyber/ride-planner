#!/usr/bin/env bash
set -euo pipefail
HERE="$(cd "$(dirname "$0")" && pwd)"
SDK="${ANDROID_HOME:-${ANDROID_SDK_ROOT:-}}"
if [ -z "$SDK" ]; then echo "Set ANDROID_HOME to an Android SDK with platform 35 and build-tools 35.0.0." >&2; exit 1; fi
JAR="$SDK/platforms/android-35/android.jar"
D8="$SDK/build-tools/35.0.0/d8"
test -f "$JAR"; test -x "$D8"
OUT="${1:-$HERE/out/ble}"
mkdir -p "$OUT"
WORK="$(mktemp -d)"
trap 'rm -rf "$WORK"' EXIT
mkdir "$WORK/classes"
javac --release 8 -cp "$JAR" -d "$WORK/classes" "$HERE"/ble/*.java "$HERE"/backup/*.java
mapfile -d '' CLASS_FILES < <(find "$WORK/classes" -type f -name '*.class' -print0)
"$D8" --lib "$JAR" --min-api 24 --output "$WORK" "${CLASS_FILES[@]}"
cp "$WORK/classes.dex" "$OUT/classes.dex"
echo "Bluetooth and backup DEX: $OUT/classes.dex"
