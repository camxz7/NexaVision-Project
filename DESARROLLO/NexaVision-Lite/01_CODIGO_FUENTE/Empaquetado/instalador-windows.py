"""Installer entry point for the Windows zipapp. Python 3.9+ required."""
from pathlib import Path, PurePosixPath
import argparse, os, shutil, sys, tempfile, zipfile, hashlib, json

VERSION = "0.7.0"

def install(archive, target):
    if target.exists():
        raise FileExistsError(f"Ya existe {target}. No se sobrescribe una instalacion.")
    target.parent.mkdir(parents=True, exist_ok=True)
    with zipfile.ZipFile(archive) as z:
        manifest = json.loads(z.read("payload-sha256.json"))
        with tempfile.TemporaryDirectory(prefix="NexaVision-", dir=target.parent) as tmp:
            staging = Path(tmp) / "app"
            staging.mkdir()
            for name, expected in manifest.items():
                rel=PurePosixPath(name)
                if rel.is_absolute() or ".." in rel.parts or "\\" in name or ":" in name:
                    raise ValueError("Ruta no valida")
                data=z.read("payload/"+name)
                if hashlib.sha256(data).hexdigest()!=expected:
                    raise ValueError("Contenido danado: "+name)
                file=staging.joinpath(*rel.parts)
                file.parent.mkdir(parents=True,exist_ok=True)
                file.write_bytes(data)
            with (staging/"Iniciar-NexaVision.cmd").open("w",encoding="utf-8",newline="\r\n") as launcher:
                launcher.write('@echo off\ncd /d "%~dp0"\n"'+sys.executable+'" puente.py\nif errorlevel 1 pause\n')
            if target.exists():raise FileExistsError(str(target))
            staging.rename(target)
    return target

def main():
    if sys.version_info < (3,9):raise RuntimeError("Requiere Python 3.9 o posterior")
    p=argparse.ArgumentParser(description="Instalador de NexaVision Lite "+VERSION)
    p.add_argument("--target",type=Path,help="Carpeta nueva de instalacion")
    p.add_argument("--yes",action="store_true",help="Confirmar instalacion")
    a=p.parse_args()
    if a.target is None:
        if os.name!="nt":p.error("Utiliza --target para prueba local")
        a.target=Path(os.environ["LOCALAPPDATA"])/"NexaVision Lite"/VERSION
    target=a.target.resolve()
    print("NexaVision",VERSION,"- Instalacion local en",target)
    if not a.yes and input("Instalar? [s/N] ").strip().lower() not in ("s","si","y","yes"):return
    install(Path(sys.argv[0]).resolve(),target)
    print("Instalado. Abre:",target/"Iniciar-NexaVision.cmd")
    if os.name=="nt" and not a.yes:
        input("Pulsa Enter para cerrar.")
if __name__=="__main__":
    try:main()
    except Exception as exc:
        print("Error:",exc,file=sys.stderr)
        if os.name=="nt" and not "--yes" in sys.argv:input("Pulsa Enter para cerrar.")
        sys.exit(1)
