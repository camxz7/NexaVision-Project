#!/usr/bin/env bash
set -euo pipefail
root="$(cd "$(dirname "$0")/../.." && pwd)"
: "${RUNTIME:?Ruta al runtime tipo 2 x86_64 oficial}"
command -v mksquashfs >/dev/null
work=$(mktemp -d)
trap 'rm -rf "$work"' EXIT
app="$work/AppDir"; mkdir -p "$app"
dpkg-deb -x "$root/INSTALADORES/Linux/NexaVision-Lite_0.7.0_all.deb" "$app"
cp "$app/usr/share/applications/nexavision-lite.desktop" "$app/"
cp "$app/usr/share/icons/hicolor/scalable/apps/nexavision-lite.svg" "$app/"
ln -s nexavision-lite.svg "$app/.DirIcon"
cat >"$app/AppRun" <<'END'
#!/bin/sh
root=$(dirname "$(readlink -f "$0")")
exec python3 "$root/usr/share/nexavision-lite/puente.py" "$@"
END
chmod +x "$app/AppRun"
out="$work/NexaVision-Lite-0.7.0-x86_64.AppImage"
mksquashfs "$app" "$out" -offset "$(stat -c %s "$RUNTIME")" -all-root -noappend -no-progress -processors 2 -comp gzip
dd if="$RUNTIME" of="$out" conv=notrunc status=none
chmod +x "$out"
mv "$out" "$root/INSTALADORES/Linux/"
