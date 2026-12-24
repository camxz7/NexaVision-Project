#!/usr/bin/env python3
"""Reconstruye desde el código actual los paquetes que usan las pruebas.

Genera en DESARROLLO/<edición>/INSTALADORES/ (ignorado por Git): EXE de Windows,
.app de macOS (sin firma), DEB y, si hay rpmbuild, RPM. No genera APK, MSI,
AppImage ni DMG. El APK 0.7.0 original solo se copia: no contiene los cambios.
"""
from pathlib import Path
import plistlib, shutil, subprocess, sys, tempfile, zipfile

ROOT = Path(__file__).resolve().parents[1]

def payload(desktop):
    files = [p for p in desktop.glob('*.py') if not p.name.startswith('test_')]
    files += [desktop / 'requirements.txt']
    files += [p for p in (desktop / 'web').rglob('*') if p.is_file()]
    return sorted(files)

def copy(desktop, dest):
    for f in payload(desktop):
        target = dest / f.relative_to(desktop)
        target.parent.mkdir(parents=True, exist_ok=True)
        shutil.copyfile(f, target)
        target.chmod(0o644)

def macos(edition, source, templates, out):
    info = plistlib.loads((templates / 'Info.plist').read_bytes())
    name = 'NexaVision Lite' if edition.endswith('Lite') else 'NexaVision'
    app = out / f'{name}.app'
    shutil.rmtree(app, ignore_errors=True)
    contents = app / 'Contents'
    copy(source, contents / 'Resources')
    shutil.copyfile(templates / 'Info.plist', contents / 'Info.plist')
    icon = next(templates.glob('*.icns'))
    shutil.copyfile(icon, contents / 'Resources' / icon.name)
    launcher = contents / 'MacOS' / info['CFBundleExecutable']
    launcher.parent.mkdir()
    shutil.copyfile(templates / 'lanzador.sh', launcher)
    launcher.chmod(0o755)
    with zipfile.ZipFile(out / f'{edition}-0.7.0-macOS.app.zip', 'w', zipfile.ZIP_DEFLATED) as z:
        for f in sorted(app.rglob('*')):
            if f.is_file():
                z.write(f, f.relative_to(out).as_posix())

def linux(edition, source, templates, out):
    package = edition.lower()
    with tempfile.TemporaryDirectory() as t:
        tree = Path(t) / 'deb'
        copy(source, tree / 'usr/share' / package)
        for src, dst in ((templates / 'control', tree / 'DEBIAN/control'),
                         (templates / f'{package}.desktop', tree / f'usr/share/applications/{package}.desktop'),
                         (templates / f'{package}.svg', tree / f'usr/share/icons/hicolor/scalable/apps/{package}.svg')):
            dst.parent.mkdir(parents=True, exist_ok=True)
            shutil.copyfile(src, dst)
        launcher = tree / 'usr/bin' / package
        launcher.parent.mkdir(parents=True)
        launcher.write_text(f'#!/bin/sh\nexec python3 "/usr/share/{package}/puente.py" "$@"\n')
        launcher.chmod(0o755)
        for d in [tree, *tree.rglob('*')]:
            if d.is_dir():
                d.chmod(0o755)
        subprocess.run(['dpkg-deb', '--root-owner-group', '--build', str(tree),
                        str(out / f'{edition}_0.7.0_all.deb')], check=True, stdout=subprocess.DEVNULL)

for edition in ('NexaVision', 'NexaVision-Lite'):
    base = ROOT / 'DESARROLLO' / edition
    code = base / '01_CODIGO_FUENTE'
    source = code / 'Desktop'
    templates = code / 'Empaquetado/plantillas'
    out = base / 'INSTALADORES'
    shutil.rmtree(out, ignore_errors=True)
    for platform in ('Windows', 'macOS', 'Linux', 'Android'):
        (out / platform).mkdir(parents=True)
    print('==', edition, flush=True)
    subprocess.run([sys.executable, str(code / 'Empaquetado/build-windows-zipapp.py')], check=True)
    macos(edition, source, templates / 'macOS', out / 'macOS')
    if shutil.which('dpkg-deb'):
        linux(edition, source, templates / 'linux', out / 'Linux')
        if shutil.which('rpmbuild'):
            subprocess.run(['bash', str(code / 'Empaquetado/build-rpm.sh')], check=True, stdout=subprocess.DEVNULL)
    else:
        print('Sin dpkg-deb: no se generan DEB ni RPM.')
    for apk in (ROOT / 'INSTALADORES' / edition / 'Android').glob('*.apk'):
        shutil.copyfile(apk, out / 'Android' / apk.name)
    print('Paquetes en', out)
