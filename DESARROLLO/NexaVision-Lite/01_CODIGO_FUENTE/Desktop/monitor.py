"""Panel local de mediciones y simulación, independiente del visor de gestos."""
import argparse
import asyncio
import json
import math
import secrets
import struct
import threading
import time
import webbrowser
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from pathlib import Path

from sensores.enlace import Meter, sample
from sensores.bluetooth_muneca import Pulsera, ACCEL

SITE=Path(__file__).resolve().parent/'sensores'/'panel'
FILES={'/':('index.html','text/html; charset=utf-8'),'/app.js':('app.js','text/javascript'),
       '/style.css':('style.css','text/css')}


class Inputs:
    def __init__(self,port=None,baud=115200,device=None):
        self.meter=Meter()
        self.csi=None
        self.ble=None
        self.ble_state='Sin dispositivo configurado'
        self.closed=threading.Event()
        if port:
            from vigilancia.wifi import Sensor
            self.csi=Sensor()
            self.csi.connect(port,baud)
        if device:
            import bleak
            self.ble=Pulsera()
            self.ble_state='Conectando…'
            self.thread=threading.Thread(target=self._listen,args=(device,),daemon=True)
            self.thread.start()

    def _listen(self,device):
        try:
            asyncio.run(self._notifications(device))
        except Exception:
            self.ble_state='Sin conexión. Comprueba la placa y el emparejamiento.'

    async def _notifications(self,device):
        from bleak import BleakClient
        async with BleakClient(device,timeout=12) as client:
            await client.start_notify(ACCEL,lambda _,b:self.ble.feed(b,time.monotonic()))
            self.ble_state=''
            while client.is_connected and not self.closed.is_set():
                await asyncio.sleep(.2)
        self.ble_state='Sensor desconectado'

    def read(self):
        wifi=self.meter.read()
        return {'mode':'local','wifi':wifi,'ble':self.ble_state or self.ble.status(time.monotonic()),
                'csi':self.csi.status() if self.csi else 'Sin receptor CSI configurado'}

    def close(self):
        self.closed.set()
        if self.ble:
            self.thread.join(timeout=1)


def demo(step):
    # Datos de interfaz deliberadamente sintéticos. No consultan radios.
    t=step%32
    wifi=sample('Pérdida simulada') if 20<=t<24 else sample('Ejemplo simulado',
        round(78+3*math.sin(t)-(23 if 9<=t<15 else 0)),'%')
    sensor=Pulsera()
    for i,x in enumerate([0,300,-400] if 10<=t<14 else [0,0,0]):
        sensor.feed(struct.pack('<hhh',x,0,1000),i*.1)
    return {'mode':'demo','wifi':dict(wifi,seq=step),'ble':sensor.status(.25),
            'csi':'Cambio simulado' if 8<=t<=15 else 'Estable en la simulación'}


class Handler(BaseHTTPRequestHandler):
    def log_message(self,*args):
        pass

    def send_bytes(self,body,mime):
        self.send_response(200)
        for key,value in {'Content-Type':mime,'Content-Length':str(len(body)),'Cache-Control':'no-store',
                          'X-Content-Type-Options':'nosniff','X-Frame-Options':'DENY',
                          'Permissions-Policy':'camera=(), microphone=(), geolocation=()',
                          'Cross-Origin-Resource-Policy':'same-origin',
                          'Content-Security-Policy':"default-src 'self'; frame-ancestors 'none'; object-src 'none'; base-uri 'none'"}.items():
            self.send_header(key,value)
        self.end_headers()
        try:
            self.wfile.write(body)
        except (BrokenPipeError,ConnectionResetError):
            pass

    def do_GET(self):
        if self.headers.get('Host')!=self.server.addr:
            return self.send_error(403)
        if self.path in FILES:
            name,mime=FILES[self.path]
            body=(SITE/name).read_bytes()
            if name=='index.html':
                body=body.replace(b'__SESSION__',self.server.token.encode())
            return self.send_bytes(body,mime)
        if self.path not in ('/muestra','/demo'):
            return self.send_error(404)
        if (self.headers.get('X-Puente')!=self.server.token or
            self.headers.get('Sec-Fetch-Site','same-origin')!='same-origin' or
            self.headers.get('Origin','http://'+self.server.addr)!='http://'+self.server.addr):
            return self.send_error(403)
        if self.path=='/demo':
            step=self.headers.get('X-Step','')
            if not step.isascii() or not step.isdecimal() or len(step)>9:
                return self.send_error(400)
            data=demo(int(step))
        else:
            data=self.server.inputs.read()
        self.send_bytes(json.dumps(data).encode(),'application/json')


def make_server(inputs,port=0):
    server=ThreadingHTTPServer(('127.0.0.1',port),Handler)
    server.addr='127.0.0.1:'+str(server.server_port)
    server.token=secrets.token_urlsafe(24)
    server.inputs=inputs
    return server


if __name__=='__main__':
    ap=argparse.ArgumentParser(description=__doc__)
    ap.add_argument('--csi',help='Puerto serie del ESP32 propio')
    ap.add_argument('--baud',type=int,default=115200)
    ap.add_argument('--ble',help='Identificador del micro:bit emparejado')
    ap.add_argument('--port',type=int,default=0)
    ap.add_argument('--no-browser',action='store_true')
    args=ap.parse_args()
    try:
        inputs=Inputs(args.csi,args.baud,args.ble)
    except ImportError:
        raise SystemExit('Instala las dependencias opcionales con python -m pip install -r sensores/requirements.txt')
    with make_server(inputs,args.port) as server:
        url='http://'+server.addr+'/'
        print('Puente · Sensores ·',url,'· Ctrl+C para cerrar',flush=True)
        if not args.no_browser:
            webbrowser.open(url)
        try:
            server.serve_forever()
        except KeyboardInterrupt:
            pass
        finally:
            inputs.close()
