#!/bin/bash
set -euo pipefail
cd "$(dirname "$0")/.."
out=$(realpath -m "${1:-../entrega}")
mkdir -p "$out"
b="${BUILD_TOOLS:-$ANDROID_HOME/build-tools/35.0.0}"
jar="${ANDROID_JAR:-$ANDROID_HOME/platforms/android-35/android.jar}"
d=$(mktemp -d)
trap 'rm -rf "$d"' EXIT
mkdir -p "$d/classes"
"$b/aapt2" compile --dir android/res -o "$d/res.zip"
"$b/aapt2" link -I "$jar" --manifest android/AndroidManifest.xml -A web -o "$d/raw.apk" "$d/res.zip"
if [ -n "${ECJ:-}" ]; then
 java -jar "$ECJ" -1.8 -proc:none -nowarn -bootclasspath "$jar:$b/core-lambda-stubs.jar" -d "$d/classes" android/*.java
else
 javac -source 8 -target 8 -bootclasspath "$jar:$b/core-lambda-stubs.jar" -d "$d/classes" android/*.java
fi
"$b/d8" --lib "$jar" --min-api 29 --output "$d" "$d"/classes/local/puente/gestos/*.class
(cd "$d"; zip -q raw.apk classes.dex)
"$b/zipalign" -f 4 "$d/raw.apk" "$d/aligned.apk"
# Keep the same signing key for every update. Never ship the private key.
: "${NEXAVISION_KEYSTORE:?Define the path of your persistent signing keystore}"
: "${NEXAVISION_KEY_ALIAS:?Define the signing key alias}"
: "${NEXAVISION_KS_PASS:?Define the keystore password in the environment}"
test -f "$NEXAVISION_KEYSTORE"
apk="$out/NexaVision-Lite-Android-0.7.0-prueba.apk"
"$b/apksigner" sign --ks "$NEXAVISION_KEYSTORE" --ks-key-alias "$NEXAVISION_KEY_ALIAS" --ks-pass env:NEXAVISION_KS_PASS --out "$apk" "$d/aligned.apk"
"$b/apksigner" verify --verbose "$apk"
"$b/aapt" dump badging "$apk" | head -n 18 || true
