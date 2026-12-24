"""Lectura opcional del acelerómetro de un BBC micro:bit propio y emparejado."""
import argparse
import asyncio
import math
import struct
import time

ACCEL='e95dca4b-251d-470a-a062-fa1922dfa9a8'


class Pulsera:
    def __init__(self):
        self.previous=None
        self.last=None
        self.count=0
        self.active_until=0

    def feed(self,data,now):
        if len(data)!=6:
            return False
        xyz=struct.unpack('<hhh',data)
        if self.last is None or now-self.last>1.5:
            self.count=0
            self.active_until=0
        else:
            delta=math.dist(xyz,self.previous)
            self.count=self.count+1 if delta>=180 else 0
            if self.count>=2:
                self.active_until=now+.65
        self.previous=xyz
        self.last=now
        return True

    def status(self,now):
        if self.last is None or now-self.last>1.5:
            return 'Sin datos recientes'
        return 'Cambio en la muñeca' if now<self.active_until else 'Sin cambio confirmado'


async def connect(address):
    from bleak import BleakClient
    sensor=Pulsera()
    # El usuario especifica su propio dispositivo. No se registra un inventario de vecinos.
    async with BleakClient(address,timeout=12) as client:
        await client.start_notify(ACCEL,lambda _,data:sensor.feed(data,time.monotonic()))
        previous=None
        while client.is_connected:
            current=sensor.status(time.monotonic())
            if previous!=current:
                print(current,flush=True)
                previous=current
            await asyncio.sleep(.1)
    print('Sensor desconectado')


def simulate():
    sensor=Pulsera()
    assert not sensor.feed(b'bad',0)
    for t,x,expected in [(0,0,False),(.1,2,False),(.2,300,False),(.3,-400,True),(.4,200,True),(1.2,201,False)]:
        assert sensor.feed(struct.pack('<hhh',x,0,1000),t)
        state=sensor.status(t)
        assert state.startswith('Cambio')==expected
        print(t,state)
    assert sensor.status(4)=='Sin datos recientes'
    print('OK · simulación sin radio')


if __name__=='__main__':
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--dispositivo',help='Dirección BLE o UUID de tu micro:bit emparejado')
    args=parser.parse_args()
    if not args.dispositivo:
        simulate()
    else:
        try:
            asyncio.run(connect(args.dispositivo))
        except KeyboardInterrupt:
            pass
        except (ImportError,OSError,RuntimeError,asyncio.TimeoutError) as error:
            raise SystemExit(f'No se pudo iniciar el sensor ({type(error).__name__}).')
        except Exception as error:
            from bleak.exc import BleakError
            if isinstance(error,BleakError):
                raise SystemExit('Comprueba el emparejamiento y el servicio del acelerómetro.')
            raise
