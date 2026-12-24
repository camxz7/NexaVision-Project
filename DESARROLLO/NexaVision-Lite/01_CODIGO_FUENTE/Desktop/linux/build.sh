#!/bin/bash
set -euo pipefail
cd "$(dirname "$0")/.."
out=$(realpath -m "${1:-../entrega}")
mkdir -p "$out"
d=$(mktemp -d)
trap 'rm -rf "$d"' EXIT
mkdir -p "$d"/{DEBIAN,usr/bin,usr/share/{puente,applications,icons/hicolor/scalable/apps}}
cp -r web puente.py motor.py vigilancia requirements.txt "$d/usr/share/puente/"
cp web/puente.svg "$d/usr/share/icons/hicolor/scalable/apps/"
cp linux/puente.desktop "$d/usr/share/applications/"
cat > "$d/usr/bin/puente-gestos" <<'END'
#!/bin/sh
root=$(dirname "$(readlink -f "$0")")/../share/puente
case "$1" in
 --vigia) shift; exec python3 "$root/vigilancia/vigia.py" "$@" ;;
 --wifi-demo) shift; exec python3 "$root/vigilancia/wifi.py" "$@" ;;
 *) exec python3 "$root/puente.py" "$@" ;;
esac
END
chmod 755 "$d" "$d/usr/bin/puente-gestos"
cat > "$d/DEBIAN/control" <<'END'
Package: puente-gestos
Version: 0.2.0
Architecture: all
Depends: python3 (>= 3.9)
Recommends: x-www-browser, python3-opencv (>= 4.10), python3-numpy
Maintainer: Puente <puente@localhost>
Description: Visor local de gestos para cámara y ventanas
 Incluye los modelos de manos, rostro y postura para uso local.
END
dpkg-deb -Zgzip -z4 --root-owner-group --build "$d" "$out/puente-gestos_0.2.0_all.deb"
rm "$d/DEBIAN/control"; rmdir "$d/DEBIAN"
cp linux/puente.desktop web/puente.svg "$d/"
ln -s puente.svg "$d/.DirIcon"
cat > "$d/AppRun" <<'END'
#!/bin/sh
root=$(dirname "$(readlink -f "$0")")
exec "$root/usr/bin/puente-gestos" "$@"
END
chmod +x "$d/AppRun"
runtime=${RUNTIME:?Especifica el runtime oficial AppImage tipo 2 para x86_64}
file="$out/Puente-x86_64.AppImage"
mksquashfs "$d" "$file" -offset "$(stat -c %s "$runtime")" -all-root -noappend -no-progress -processors 2 -comp gzip
dd if="$runtime" of="$file" conv=notrunc status=none
chmod +x "$file"
