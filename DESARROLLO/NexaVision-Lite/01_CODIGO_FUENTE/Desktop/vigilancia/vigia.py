"""Visor Python para una cámara USB, una cámara IP RTSP o un archivo local."""
import argparse
import getpass
import os
from datetime import datetime
from pathlib import Path
os.environ.setdefault('OPENCV_FFMPEG_LOGLEVEL','-8')
os.environ.setdefault('OPENCV_LOG_LEVEL','SILENT')
import cv2
from detector import Detector, Alerta, en_zona


def main():
    ap=argparse.ArgumentParser(description=__doc__)
    src=ap.add_mutually_exclusive_group()
    src.add_argument('--ip',action='store_true',help='Solicitar URL RTSP sin mostrarla en pantalla')
    src.add_argument('--camara',type=int,default=0)
    src.add_argument('--archivo',type=Path)
    ap.add_argument('--zona',action='store_true',help='Dibujar una zona al comenzar')
    ap.add_argument('--umbral',type=float,default=.38)
    ap.add_argument('--sin-ventana',action='store_true')
    ap.add_argument('--limite',type=int,default=0)
    ap.add_argument('--wifi',help='Puerto serie del ESP32 con datos CSI')
    ap.add_argument('--baud',type=int,default=115200)
    args=ap.parse_args()
    sensor=None
    if args.wifi:
        from wifi import Sensor
        sensor=Sensor()
        sensor.connect(args.wifi,args.baud)
    last_status=None
    if not .05<=args.umbral<=.99 or args.zona and args.sin_ventana:
        ap.error('Revisa el umbral (0.05 a 0.99) y activa la ventana para marcar zonas.')
    net=Detector(args.umbral)
    if args.archivo:
        if not args.archivo.is_file():
            ap.error('Archivo local no encontrado.')
        if args.archivo.suffix.lower() in ('.jpg','.jpeg','.png','.bmp','.webp'):
            frame=cv2.imread(str(args.archivo))
            if frame is None:
                ap.error('Imagen no válida.')
            print(net.detect(frame))
            return
        cap=cv2.VideoCapture(str(args.archivo))
    elif args.ip:
        link=getpass.getpass('URL RTSP de tu cámara (oculta): ').strip()
        if not link.lower().startswith(('rtsp://','rtsps://')):
            ap.error('Se requiere una URL RTSP.')
        cap=cv2.VideoCapture(link,cv2.CAP_FFMPEG,
            [cv2.CAP_PROP_OPEN_TIMEOUT_MSEC,6500,cv2.CAP_PROP_READ_TIMEOUT_MSEC,5000])
    else:
        cap=cv2.VideoCapture(args.camara)
    zone=None
    alarm=Alerta()
    count=0
    try:
        if not cap.isOpened():
            raise SystemExit('Sin conexión. Verifica la fuente y los permisos.')
        while not args.limite or count<args.limite:
            ok,frame=cap.read()
            if not ok:
                if args.archivo and count:
                    print('Fin de lectura del archivo.')
                    break
                raise SystemExit('Se perdió la señal. La vigilancia se ha detenido.')
            count+=1
            h,w=frame.shape[:2]
            if zone is None:
                zone=(0,0,w,h)
                if args.zona:
                    zone=cv2.selectROI('Marcar zona y pulsar ENTER',frame,False,False)
                    cv2.destroyWindow('Marcar zona y pulsar ENTER')
                    if not zone[2] or not zone[3]:
                        return
            labels=set()
            for label,score,box in net.detect(frame):
                x,y,bw,bh=box
                inside=en_zona(box,zone)
                if inside:
                    labels.add(label)
                color=(75,92,255) if inside else (130,210,165)
                cv2.rectangle(frame,(x,y),(x+bw,y+bh),color,2)
                cv2.putText(frame,f'{label} {score:.0%}',(x,max(18,y-4)),0,.58,color,2)
            for name in alarm.update(labels):
                print(f'{datetime.now():%H:%M:%S}  Presencia en zona: {name}',flush=True)
            if sensor:
                status=sensor.status()
                if status!=last_status:
                    print(status,flush=True)
                    last_status=status
                cv2.putText(frame,status,(12,28),0,.65,(100,255,240),2)
            if not args.sin_ventana:
                a,b,c,d=zone
                cv2.rectangle(frame,(a,b),(a+c-1,b+d-1),(220,220,80),2)
                msg='En zona: '+', '.join(sorted(alarm.active)) if alarm.active else 'Vigia  |  Q para salir'
                cv2.putText(frame,msg,(12,h-16),0,.7,(0,0,0),5)
                cv2.putText(frame,msg,(12,h-16),0,.7,(255,255,255),2)
                cv2.imshow('Vigia',frame)
                if cv2.waitKey(1)&255 in (27,ord('q')) or cv2.getWindowProperty('Vigia',cv2.WND_PROP_VISIBLE)<1:
                    break
    finally:
        cap.release()
        if not args.sin_ventana:
            cv2.destroyAllWindows()


if __name__=='__main__':
    try:
        main()
    except KeyboardInterrupt:
        pass
