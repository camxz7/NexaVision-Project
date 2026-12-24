"""Verifica el ZIP extraído y ejecuta regresiones locales (no instala nada)."""
from pathlib import Path
import hashlib, sys, subprocess, shutil, os
ROOT=Path(__file__).resolve().parent
DESK=ROOT/'01_CODIGO_FUENTE/Desktop'
INST=ROOT/'INSTALADORES'
if not INST.is_dir():INST=ROOT.parent.parent/'INSTALADORES'/'NexaVision-Lite'
os.environ['NEXAVISION_INSTALLERS']=str(INST)
def run(args,cwd=ROOT):
    subprocess.run(args,cwd=cwd,check=True)
def main():
    if sys.version_info < (3,9): raise RuntimeError('Se requiere Python 3.9+')
    for line in (ROOT/'SHA256SUMS.txt').read_text().splitlines():
        digest, name = line.split('  ',1)
        if hashlib.sha256((INST/name.removeprefix('INSTALADORES/') if name.startswith('INSTALADORES/') else ROOT/name).read_bytes()).hexdigest()!=digest:
            raise RuntimeError('Hash incorrecto: '+name)
    print('Integridad SHA256 correcta.',flush=True)
    for platform in ('Windows','Linux','macOS','Android'):
        assert (INST/platform).is_dir(),platform
    node=shutil.which('node')
    if not node: raise RuntimeError('Instala Node.js 20+ para ejecutar las pruebas JavaScript.')
    run([node,'--test','pruebas/performance.test.mjs','pruebas/anatomia.mjs','pruebas/vision-extra.mjs','pruebas/movimiento.mjs','pruebas/mobile.test.mjs','pruebas/realtime.test.mjs','pruebas/trail.test.mjs','pruebas/app-realtime.test.mjs','pruebas/editions.test.mjs'],DESK)
    run([node,'test_rules.mjs'],DESK)
    run([sys.executable,'-m','unittest','test_calidad','test_manos'],DESK)
    run([sys.executable,str(ROOT/'03_PRUEBAS/contrato-ui-0.7.0.py')])
    run([sys.executable,str(ROOT/"03_PRUEBAS/compatibilidad-android.py")])
    run([sys.executable,str(ROOT/"03_PRUEBAS/verificar-paquetes-0.7.0.py")])
    run([sys.executable,str(ROOT/"03_PRUEBAS/mobile-layout-0.7.0.py")])
    run([sys.executable,str(ROOT/'03_PRUEBAS/contrato-realtime-0.7.0.py')])
    run([sys.executable,str(ROOT/'03_PRUEBAS/identidad-android-0.7.0.py')])
    run([sys.executable,str(ROOT/'03_PRUEBAS/contrato-navegacion-0.7.0.py')])
    print('PRUEBAS AUTOMÁTICAS COMPLETADAS. La cámara requiere pruebas manuales.')
if __name__=='__main__':main()
