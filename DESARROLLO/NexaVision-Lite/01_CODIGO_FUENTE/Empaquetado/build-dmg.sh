#!/bin/sh
set -eu
test "$(uname -s)" = Darwin || { echo "Requiere macOS y hdiutil"; exit 1; }
root="$(cd "$(dirname "$0")/../.." && pwd)"
src="$root/INSTALADORES/macOS/NexaVision Lite.app"
tmp=$(mktemp -d)
trap 'rm -rf "$tmp"' EXIT
ditto "$src" "$tmp/NexaVision Lite.app"
ln -s /Applications "$tmp/Applications"
out="$root/INSTALADORES/macOS/NexaVision-Lite-0.7.0.dmg"
hdiutil create -volname "NexaVision Lite" -srcfolder "$tmp" -format UDZO "$out"
hdiutil verify "$out"
