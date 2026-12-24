from pathlib import Path
from tempfile import TemporaryDirectory
import subprocess,sys,struct,zipfile,plistlib,os,hashlib,zlib
from urllib.request import urlopen
root=Path(__file__).resolve().parents[1]
source=root/'01_CODIGO_FUENTE/Desktop/web'
inst=Path(os.environ.get('NEXAVISION_INSTALLERS',root/'INSTALADORES'))
def check_web(web):
    files=[p for p in source.rglob('*') if p.is_file()]
    for f in files:
        assert f.read_bytes()==(web/f.relative_to(source)).read_bytes(),f
    return len(files)
def server(cmd,web):
    with subprocess.Popen(cmd,stdout=subprocess.PIPE,stderr=subprocess.PIPE,text=True) as proc:
        try:
            line=proc.stdout.readline();url='http://'+line.split('http://',1)[1].split(' ',1)[0].rstrip('/')
            for f in ['index.html','app.js','performance.mjs','models/gesture_recognizer.task','models/face_landmarker.task']:
                with urlopen(url+'/'+f,timeout=10) as res:
                    assert res.status==200 and res.read()==(web/f).read_bytes()
        finally:proc.terminate();proc.wait(timeout=10)
for arch,machine in [('x64',0x8664),('x86',0x14c),('ARM64',0xaa64)]:
    p=inst/'Windows'/f'NexaVision-0.7.0-Instalar-Windows-{arch}.exe'
    data=p.read_bytes();off=struct.unpack_from('<I',data,60)[0];assert data[:2]==b'MZ' and data[off:off+4]==b'PE\0\0' and struct.unpack_from('<H',data,off+4)[0]==machine
    with zipfile.ZipFile(p) as z:assert z.testzip() is None
    with TemporaryDirectory() as t:
        dest=Path(t)/'app'
        subprocess.run([sys.executable,str(p),'--target',str(dest),'--yes'],check=True,stdout=subprocess.DEVNULL)
        print('Windows',arch,'PE/ZIP, extract, assets:',check_web(dest/'web'))
        assert (dest/'Iniciar-NexaVision.cmd').is_file()
        assert subprocess.run([sys.executable,str(p),'--target',str(dest),'--yes'],capture_output=True).returncode!=0
        server([sys.executable,str(dest/'puente.py'),'--no-browser'],dest/'web')
        print('Windows',arch,'HTTP resources OK; no overwrite.')
with TemporaryDirectory() as t,zipfile.ZipFile(inst/'macOS/NexaVision-0.7.0-macOS.app.zip') as z:
    assert z.testzip() is None
    for i in z.infolist():
        path=Path(z.extract(i,t));path.chmod(i.external_attr>>16 & 0o777)
    app=Path(t)/'NexaVision.app/Contents';info=plistlib.loads((app/'Info.plist').read_bytes())
    assert info['CFBundleIdentifier']=='local.nexavision.viewer' and info['CFBundleShortVersionString']=='0.7.0' and (app/'Resources'/info['CFBundleIconFile']).exists()
    launcher=app/'MacOS'/info['CFBundleExecutable'];assert os.access(launcher,os.X_OK)
    print('macOS independent APP ZIP, plist, icon, launcher, assets:',check_web(app/'Resources/web'))
    server([str(launcher),'--no-browser'],app/'Resources/web')
    print('macOS HTTP resources OK.')
apk=inst/'Android/NexaVision-Android-0.7.0-prueba.apk'
with zipfile.ZipFile(apk) as z:
    assert z.testzip() is None
    for p in source.rglob('*'):
        if p.is_file():assert z.read('assets/'+p.relative_to(source).as_posix())==p.read_bytes()
    dex=z.read('classes.dex')
    assert hashlib.sha1(dex[32:]).digest()==dex[12:32]
    assert zlib.adler32(dex[12:])==struct.unpack_from('<I',dex,8)[0]
    assert b'Llocal/puente/gestos/Main;' in dex
    assert b'Llocal/puente/gestos/Projection;' in dex
    print('Android APK CRC, all assets, DEX checksum, two classes OK.')
print('Native Windows/macOS/Android execution not tested.')
