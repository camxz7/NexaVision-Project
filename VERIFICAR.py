"""Regresiones de ambas ediciones sin instalar nada; ejecutar con Python y Node en Linux."""
from pathlib import Path
import hashlib,subprocess,sys
root=Path(__file__).resolve().parent
for line in (root/'SHA256SUMS.txt').read_text().splitlines():
 digest,name=line.split('  ',1)
 assert hashlib.sha256((root/name).read_bytes()).hexdigest()==digest,name
print('Integridad del ZIP completo OK',flush=True)
for edition in ('NexaVision','NexaVision-Lite'):
 print('Verificando edición '+edition,flush=True)
 subprocess.run([sys.executable,str(root/'DESARROLLO'/edition/'VERIFICAR.py')],check=True)
print('Las dos ediciones se verificaron correctamente.')
