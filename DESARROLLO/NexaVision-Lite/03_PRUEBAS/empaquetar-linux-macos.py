from pathlib import Path
import shutil, subprocess, plistlib, os, hashlib
r=Path('/tmp/nvpack/NexaVision-0.6'); d=r/'01_CODIGO_FUENTE/Desktop'; i=r/'00_INSTALADORES'; stage=Path('/tmp/nvdeb'); stage.mkdir(exist_ok=True)
def put(p,s,mode=0o644):
 p.parent.mkdir(parents=True,exist_ok=True); p.write_text(s); p.chmod(mode)
# Script de referencia: rutas de trabajo locales, adaptar antes de ejecutar.
def payload(dest):
 dest.mkdir(parents=True,exist_ok=True)
 for p in d.glob('*.py'):
  if not p.name.startswith('test_'): shutil.copy2(p,dest)
 shutil.copy2(d/'requirements.txt',dest); shutil.copytree(d/'web',dest/'web',dirs_exist_ok=True)
payload(stage/'usr/share/nexavision'); put(stage/'usr/bin/nexavision','#!/bin/sh\nexec python3 "$(dirname "$(readlink -f "$0")")/../share/nexavision/puente.py" "$@"\n',0o755)
put(stage/'DEBIAN/control','Package: nexavision\nVersion: 0.6.1\nArchitecture: all\nDepends: python3 (>= 3.9)\nMaintainer: NexaVision <local@localhost>\nDescription: Visor local de gestos (motor web por defecto)\n')
put(stage/'usr/share/applications/nexavision.desktop','[Desktop Entry]\nName=NexaVision\nExec=nexavision\nIcon=nexavision\nType=Application\nCategories=Utility;\nTerminal=true\n'); icon=stage/'usr/share/icons/hicolor/scalable/apps/nexavision.svg'; icon.parent.mkdir(parents=True,exist_ok=True); shutil.copy2(r/'05_RECURSOS/NexaVision-icono.svg',icon)
subprocess.run(['dpkg-deb','--root-owner-group','-Zgzip','--build',str(stage),str(i/'Linux/NexaVision_0.6.1_all.deb')],check=True)
a=i/'macOS/NexaVision.app/Contents'; payload(a/'Resources'); put(a/'MacOS/NexaVision','#!/bin/sh\ncd "$(dirname "$0")/../Resources" || exit 1\nexec python3 puente.py "$@"\n',0o755)
(a/'Info.plist').write_bytes(plistlib.dumps({'CFBundleName':'NexaVision','CFBundleIdentifier':'local.nexavision.viewer','CFBundleExecutable':'NexaVision','CFBundlePackageType':'APPL','CFBundleShortVersionString':'0.6.1','CFBundleVersion':'1'}))
for osname, msg in {'Linux':'DEB generado; AppImage y RPM pendientes: faltan herramientas.','macOS':'APP de lanzamiento Python sin firma, no probado en macOS; DMG pendiente. Requiere Python 3 en PATH.','Windows':'EXE y MSI pendientes: faltan herramientas de compilación Windows. Usar el CMD con Python.','Android':'APK pendiente: falta SDK Android. Código y script en 01_CODIGO_FUENTE/Android.'}.items(): put(i/osname/'ESTADO.txt',msg+'\n')
put(i/'Windows/Iniciar.cmd','@echo off\ncd /d "%~dp0..\\..\\01_CODIGO_FUENTE\\Desktop"\ncall Iniciar-Windows.cmd\n')
put(r/'04_DOCUMENTACION/INSTALACION-0.6.1.txt','Linux: sudo apt install ./00_INSTALADORES/Linux/NexaVision_0.6.1_all.deb; ejecutar nexavision.\nWindows: instalar Python 3 y abrir 00_INSTALADORES/Windows/Iniciar.cmd.\nmacOS: instalar Python 3, extraer preservando permisos y ejecutar NexaVision.app/Contents/MacOS/NexaVision desde Terminal. APP sin firma, no validada.\nAndroid: no hay APK; consultar código y script android/build.sh.\nMotor por defecto: navegador local. MoveNet real pendiente.\n')
with (r/'CHANGELOG.md').open('a') as f:f.write('\n## 0.6.1\nEmpaquetado DEB actualizado, APP lanzadora sin firma y CMD. No se modificó el reconocimiento.\n')
