#!/usr/bin/env bash
set -euo pipefail
root="$(cd "$(dirname "$0")/../.." && pwd)"
for tool in rpmbuild rpm dpkg-deb; do command -v "$tool" >/dev/null || { echo "Falta $tool"; exit 1; }; done
tmp=$(mktemp -d)
trap 'rm -rf "$tmp"' EXIT
mkdir -p "$tmp"/{BUILD,BUILDROOT,RPMS,SOURCES,SPECS,SRPMS}
mkdir -p "$tmp/payload"
dpkg-deb -x "$root/INSTALADORES/Linux/NexaVision-Lite_0.7.0_all.deb" "$tmp/payload"
tar -C "$tmp/payload" -czf "$tmp/SOURCES/payload.tar.gz" usr
cat > "$tmp/SPECS/nexavision-lite.spec" <<'SPEC'
Name: nexavision-lite
Version: 0.7.0
Release: 1
Summary: Visor local de gestos NexaVision Lite
License: Multiple; see included source licenses
BuildArch: noarch
Requires: python3
Source0: payload.tar.gz
%description
Visor web local de gestos, postura y rostro. Requiere navegador compatible.
%prep
%setup -q -c
%build
%install
mkdir -p %{buildroot}
cp -a usr %{buildroot}/
%files
/usr/bin/nexavision-lite
/usr/share/nexavision-lite
/usr/share/applications/nexavision-lite.desktop
/usr/share/icons/hicolor/scalable/apps/nexavision-lite.svg
SPEC
rpmbuild --define "_topdir $tmp" -bb "$tmp/SPECS/nexavision-lite.spec"
rpmfile=$(find "$tmp/RPMS" -name '*.rpm' -type f -print -quit)
test -n "$rpmfile"
rpm -qpl "$rpmfile"
cp "$rpmfile" "$root/INSTALADORES/Linux/"
