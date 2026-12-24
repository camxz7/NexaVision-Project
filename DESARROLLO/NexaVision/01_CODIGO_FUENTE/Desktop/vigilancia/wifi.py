"""Sensor opcional. Solo analiza la salida CSI_DATA del equipo propio por USB."""
import argparse
import csv
import json
import threading
import time
import numpy as np


class Sensor:
    def __init__(self):
        self.state='Esperando CSI'
        self.last=0
        self.baseline=[]
        self.previous=None
        self.threshold=None
        self.run=0
        self.active_until=0

    def feed(self,line):
        if len(line)>16000 or not line.startswith('CSI_DATA,'):
            return False
        try:
            row=next(csv.reader([line]))
            raw=np.asarray(json.loads(row[-1]),dtype=float)
            if (raw.ndim!=1 or len(raw)<32 or len(raw)%2 or len(raw)!=int(row[-3])
                    or not np.isfinite(raw).all() or np.abs(raw).max()>32768):
                return False
            if int(row[-2]):
                raw=raw[4:]
        except (ValueError,TypeError,IndexError,csv.Error,RecursionError,OverflowError):
            return False
        mag=np.hypot(raw[::2],raw[1::2])
        if mag.mean()<1e-5:
            return False
        mag=mag/mag.mean()
        now=time.monotonic()
        if self.previous is None or mag.size!=self.previous.size or now-self.last>3:
            self.baseline=[]
            self.run=0
            self.active_until=0
            self.previous=mag
            self.threshold=None
        change=float(np.mean(np.abs(mag-self.previous)))
        self.previous=mag
        self.last=now
        if self.threshold is None:
            self.baseline.append(change)
            self.state=f'Calibrando CSI {len(self.baseline)}/100'
            if len(self.baseline)==100:
                center=np.median(self.baseline)
                mad=np.median(np.abs(self.baseline-center))
                self.threshold=max(.035,center+7*mad)
        else:
            self.run=self.run+1 if change>self.threshold else 0
            if self.run>=3:
                self.active_until=now+1
            self.state='Cambio en la senal Wi-Fi' if now<self.active_until else 'CSI estable'
        return True

    def status(self):
        if self.last and time.monotonic()-self.last>3:
            return 'Sin datos CSI'
        return self.state

    def connect(self,port,baud):
        try:
            import serial
        except ImportError:
            raise SystemExit('Para USB instala pyserial en este entorno.')
        try:
            device=serial.Serial(port,baud,timeout=.4)
        except serial.SerialException:
            raise SystemExit('No se pudo abrir el puerto serie.')
        def read():
            with device:
                try:
                    while True:
                        self.feed(device.readline(16000).decode('ascii',errors='ignore').strip())
                except (serial.SerialException,OSError):
                    self.state='Puerto desconectado'
        threading.Thread(target=read,daemon=True).start()


if __name__=='__main__':
    ap=argparse.ArgumentParser(description=__doc__)
    ap.add_argument('--puerto')
    ap.add_argument('--baud',type=int,default=115200)
    args=ap.parse_args()
    sensor=Sensor()
    if args.puerto:
        sensor.connect(args.puerto,args.baud)
        try:
            while True:
                print(sensor.status(),flush=True)
                time.sleep(1)
        except KeyboardInterrupt:
            pass
    else:
        print('Simulación local sin radio Wi-Fi')
        for n in range(108):
            data=[10,0]*32
            if n>=104 and n%2==0:
                data[0::4]=[40]*16
            sensor.feed('CSI_DATA,0,64,0,"'+json.dumps(data)+'"')
            if n in (0,99,101,107):
                print(sensor.status())
