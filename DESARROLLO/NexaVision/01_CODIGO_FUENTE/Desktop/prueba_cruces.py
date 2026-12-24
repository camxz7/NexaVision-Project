"""Ejecutar desde la raíz del proyecto. Necesita los modelos y Node 18 o superior."""
from pathlib import Path
import json
import subprocess
import sys
import cv2
from motor import Engine

root=Path(__file__).resolve().parent
folder=Path(sys.argv[1])
engine=Engine(root/'web/models')
with subprocess.Popen(['node',str(root/'revisar.mjs')],stdin=subprocess.PIPE,text=True) as proc:
    try:
        for group in ['rock','paper','scissors','none']:
            for path in sorted((folder/group).glob('*.jpg')):
                im=cv2.imread(str(path))
                im=cv2.resize(im,None,fx=800/max(im.shape),fy=800/max(im.shape))
                result=engine.analyze(cv2.imencode('.jpg',im,[cv2.IMWRITE_JPEG_QUALITY,89])[1].tobytes())
                print(json.dumps([group,path.name,result]),file=proc.stdin)
    finally:
        proc.stdin.close()
        engine.close()
    if proc.wait():
        raise SystemExit('Falló la comprobación de los filtros')
