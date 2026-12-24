"""Calidad de la conexión propia. Se descartan las identidades de red y equipo."""
import ctypes
import os
import platform
import re
import subprocess
import time
from pathlib import Path
from threading import Lock


def sample(state, value=None, unit=''):
    return {'state':state, 'value':value, 'unit':unit}


def one(values,unit):
    if len(values)>1:
        return sample('Hay varios enlaces Wi-Fi. No se mezclan sus mediciones.')
    if values:
        return sample('Enlace activo',values[0],unit)
    return sample('Sin señal Wi-Fi medible. Comprueba si usas cable o si el adaptador está desconectado.')


def windows(text):
    if re.search(r'location|ubicaci|access is denied|acceso denegado|error\s*5\b',text,re.I):
        return sample('Windows restringió la lectura. Revisa los permisos de ubicación o acceso.')
    # Las salidas de netsh varían entre versiones, idiomas y páginas de códigos.
    values=[]
    for line in text.splitlines():
        m=re.fullmatch(r'\s*(?:signal(?: quality)?|se.al|calidad de (?:la )?se.al)\s*:\s*(\d{1,3})\s*%\s*',line,re.I)
        if m and 0<int(m[1])<=100:
            values.append(int(m[1]))
    return one(values,'%')


def dbm(text):
    values=[int(x) for x in re.findall(r'^\s*signal:\s*(-\d{1,3})\s*dBm\s*$',text,re.M|re.I)]
    return one([x for x in values if -127<=x<0],'dBm')


def run(args):
    cp=subprocess.run(args,stdin=subprocess.DEVNULL,capture_output=True,timeout=4,
                      creationflags=getattr(subprocess,'CREATE_NO_WINDOW',0))
    encoding='cp'+str(ctypes.windll.kernel32.GetOEMCP()) if os.name=='nt' else 'utf-8'
    return cp.returncode,(cp.stdout+b'\n'+cp.stderr).decode(encoding,errors='replace')


def current(system=None,command=run):
    system=system or platform.system()
    try:
        if system=='Windows':
            code,output=command(['netsh','wlan','show','interfaces'])
            result=windows(output)
            if code and result['value'] is not None:
                return sample('No se pudo consultar el adaptador.')
            return result
        if system=='Linux':
            code,out=command(['iw','dev'])
            if code:
                return sample('No se pudieron consultar las interfaces Wi-Fi.')
            interfaces=re.findall(r'^\s*Interface\s+([a-zA-Z0-9_.-]+)\s*$',out,re.M)
            lines=[]
            for name in interfaces[:4]:
                code,text=command(['iw','dev',name,'link'])
                if not code:
                    lines.append(text)
            return dbm('\n'.join(lines))
        if system=='Darwin':
            script="""ObjC.import('CoreWLAN');
            const wifi=$.CWWiFiClient.sharedWiFiClient.interface;
            String(wifi.rssiValue);"""
            code,text=command(['/usr/bin/osascript','-l','JavaScript','-e',script])
            if code or not re.fullmatch(r'-?\d+',text.strip()):
                return sample('CoreWLAN no entregó una lectura.')
            return dbm('signal: '+text.strip()+' dBm')
    except FileNotFoundError:
        return sample('Falta la herramienta iw de Linux.' if system=='Linux' else 'No está disponible la utilidad del sistema.')
    except subprocess.TimeoutExpired:
        return sample('El sistema tardó demasiado. Se reintentará.')
    except (OSError,LookupError):
        return sample('No se pudo leer el adaptador.')
    return sample('Sistema no compatible con la lectura local.')


class Meter:
    def __init__(self,reader=current):
        self.reader=reader
        self.lock=Lock()
        self.last=None
        self.at=-100
        self.n=0

    def read(self):
        with self.lock:
            if time.monotonic()-self.at>=1:
                self.last=self.reader()
                self.at=time.monotonic()
                self.n+=1
            return dict(self.last,seq=self.n)
