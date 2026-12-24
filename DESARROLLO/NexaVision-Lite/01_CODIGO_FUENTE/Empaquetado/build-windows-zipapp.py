"""Generate Windows executable zipapps with pip's distlib launchers."""
import hashlib, io, json, zipfile
from pathlib import Path
import pip._vendor.distlib as distlib
root=Path(__file__).resolve().parents[2]
source=root/'01_CODIGO_FUENTE/Desktop'
out=root/'INSTALADORES/Windows'
script=Path(__file__).with_name('instalador-windows.py')
stub=Path(distlib.__file__).parent
# Older pip ships the license beside distlib; newer pip lists it in its dist-info.
site=stub.parents[2]
license_file=next(iter([p for p in [stub/'LICENSE.txt'] if p.is_file()]+sorted(site.glob('pip-*.dist-info/licenses/**/distlib/LICENSE*'))),None)
if license_file is None: raise SystemExit('No se encuentra la licencia de distlib en esta instalación de pip.')
payload={p.relative_to(source).as_posix():p.read_bytes() for p in source.rglob('*') if p.is_file() and (p.relative_to(source).parts[0]=='web' or (p.parent==source and p.suffix=='.py' and not p.name.startswith('test_')) or p.name=='requirements.txt')}
with io.BytesIO() as stream:
    with zipfile.ZipFile(stream,'w',zipfile.ZIP_DEFLATED,compresslevel=6) as z:
        z.writestr('__main__.py',script.read_bytes())
        z.writestr('payload-sha256.json',json.dumps({k:hashlib.sha256(v).hexdigest() for k,v in payload.items()}))
        z.writestr('DISTLIB-LICENSE.txt',license_file.read_bytes())
        for k,v in payload.items():z.writestr('payload/'+k,v)
    data=stream.getvalue()
for arch,launcher in [('x64','t64.exe'),('x86','t32.exe'),('ARM64','t64-arm.exe')]:
    exe=out/f'NexaVision-Lite-0.7.0-Instalar-Windows-{arch}.exe'
    exe.write_bytes((stub/launcher).read_bytes()+b'#!python.exe\r\n'+data)
    print(exe.name,exe.stat().st_size)
