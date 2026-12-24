# Prototipo separado de vigilancia en Python

Prueba con una cámara USB y una zona delimitada. Usa un entorno virtual distinto al de MediaPipe para evitar instalar dos versiones de OpenCV.

```bash
python -m pip install -r vigilancia/requirements.txt
python vigilancia/vigia.py --camara 0 --zona
```

Dibuja el rectángulo y pulsa Enter. Q o Esc cierran el visor. Para un archivo local utiliza `--archivo video.mp4` en lugar de `--camara 0`. En una cámara IP propia usa `--ip` e introduce la dirección RTSP cuando se solicite. No compartas credenciales ni las pongas en los parámetros.

El visor usa NanoDet y agrupa las especies en Animal. Una persona se clasifica como Persona sin estimar su edad. La zona se comprueba en el punto central inferior del recuadro. Se requieren tres detecciones consecutivas de la misma clase y seis ausencias para restablecer la alerta. Se emite un aviso local por clase, no uno por cada individuo. Si la cámara se desconecta, el programa avisa y termina. No hay grabación ni notificación remota.

Se probaron imágenes, la lógica de zonas y datos sintéticos. En una foto de cuatro animales detectó dos. No hay validación con cámara RTSP física, escenas nocturnas ni niños. No debe usarse como única protección.
