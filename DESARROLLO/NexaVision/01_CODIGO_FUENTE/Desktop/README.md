# Puente 0.2 · Visor de gestos por cámara

Esta entrega se centra en la cámara. Se puede usar en un solo equipo, sin subir imágenes ni activar el micrófono. Los modelos están incluidos. Los datos de imagen se procesan en memoria. Las pruebas con fotos y cámaras simuladas no sustituyen una prueba en tu dispositivo.

Consulta LEEME-PRIMERO.txt para usar el menú Dedos, Brazos y Cuerpo. El monitor de señal tiene su propio lanzador y una lista en COMPLEMENTOS.md.

## Primer minuto

1. Abre la versión de tu equipo y pulsa **Mi cámara**. Permite el acceso a la cámara.
2. Ponte frente a la luz, a una distancia donde entren la mano completa y la muñeca. Empieza con una mano, separada de la cara y de otras personas.
3. En el navegador y el APK está activa **Priorizar manos en vivo**. Desmárcala si también quieres analizar la postura y el rostro. Activar el zoom desmarca esta prioridad. En el motor Python se procesan las tres señales. Mantén dos o tres instantes la señal de victoria, el índice levantado o el pulgar arriba. Prueba también con la mano fuera de la imagen.
4. Si solo quieres tres señales, activa **Solo piedra, papel y tijera**. Esta opción sustituye las etiquetas generales. Está pensada para una mano visible.
5. Arrastra para recortar una persona y usa **Ver todo** para deshacerlo. **Detener** libera la fuente. En escritorio, cierra también la terminal con Ctrl+C al terminar.

El modo general admite palma abierta, puño, índice arriba, pulgar arriba o abajo, V y la seña ILY. Es un conjunto limitado de poses. No traduce lengua de señas ni lee palabras de los labios. El zoom solo amplía la región visible. En vivo la misma etiqueta debe aparecer dos veces seguidas. Si hay dudas, el visor puede indicar «Mano sin gesto claro». La dirección se refiere a la pantalla y la cámara debe permanecer quieta.

## Escritorio

Descomprime el ZIP completo. Recomendamos Python 3.12 de 64 bits y un navegador actual. El arranque básico usa la biblioteca estándar de Python para servir la interfaz en 127.0.0.1 y ejecuta MediaPipe en el navegador mediante WebAssembly y WebGL 2. Abre la URL que aparece en la terminal si no se abre automáticamente.

- Windows con Python instalado. Abre Iniciar-Windows.cmd o ejecuta `py -3 puente.py`.
- macOS con Python instalado. Abre Terminal en la carpeta y ejecuta `python3 puente.py` o `sh Iniciar-macOS.command`.
- Linux con Python instalado. Ejecuta `python3 puente.py`.

### Detección en Python y OpenCV

Para ejecutar los modelos en Python, abre una terminal dentro de la carpeta descomprimida. El navegador entrega imágenes JPEG al proceso local. Los paquetes se descargan solo durante la instalación.

Windows con Python 3.12

```powershell
py -3.12 -m venv .venv
.\.venv\Scripts\python.exe -m pip install -r requirements.txt
.\.venv\Scripts\python.exe puente.py --python
```

Linux y macOS con Python 3.12

```bash
python3.12 -m venv .venv
.venv/bin/python -m pip install -r requirements.txt
.venv/bin/python puente.py --python
```

Usa un entorno limpio. Evita mezclar paquetes distintos de OpenCV en el mismo entorno. Si tu arquitectura carece de los paquetes binarios necesarios, usa la versión básica con WebGL 2. En Linux el modo Python puede necesitar las bibliotecas de sistema de OpenGL y PortAudio.

## Android · información para compilar desde el código fuente

El ZIP no incluye un APK precompilado. El script genera un APK de prueba con firma local. Android 9 o posterior, Android System WebView moderno, aceleración gráfica y WebGL 2. Instálalo únicamente si confías en el origen. Empieza con **Mi cámara**. El APK incluye los modelos y no solicita acceso a internet, audio, Bluetooth ni ubicación. No incluye Python ni necesita un servidor. Una compilación de prueba posterior con otra firma puede requerir desinstalar la anterior.

La función opcional de compartir una app se ofrece desde Android 14. Selecciona solo la app autorizada y vuelve a Puente en pantalla dividida. Hay aplicaciones y dispositivos que impiden capturar su contenido. Finaliza la proyección desde Android o con **Detener**. La pantalla de la otra persona solo debe analizarse con su consentimiento. En PC **Elegir ventana** abre el selector del navegador. No hay integración interna con WhatsApp o Meet. No se comprobó una llamada real.

## Si falla

- Si aparece una pantalla negra, cierra otras aplicaciones que estén usando la cámara y revisa el permiso del sistema y del navegador. Prueba una imagen con **Abrir video** en el escritorio.
- Si ves una mano sin etiqueta, muestra los cinco dedos y la muñeca, mejora la iluminación y evita tapar la cara. Comprueba qué modo está activo.
- Si falla WebGL 2 en escritorio, usa el modo Python. En Android actualiza WebView.
- Para gestos con ambas manos que se cruzan, el seguimiento puede perder la continuidad. El visor no identifica a las personas.
- El detector no es una alarma certificada. No uses el resultado para descartar peligro ni para reemplazar supervisión humana.

## Código y alcance

`puente.py` inicia el servidor local. `motor.py` procesa imágenes con MediaPipe Tasks. `web/rules.mjs` separa las señales y filtra movimientos. `web/rps.mjs` contiene los pesos entrenados. `android/` y `linux/` contienen los empaquetadores. La carpeta vigilancia conserva un prototipo separado que no se inicia con el visor. No se activa ningún sensor de radio en la detección de gestos.

Consulta PRUEBAS.md para conocer el alcance de las mediciones. Los modelos Gesture Recognizer, Face Landmarker y Pose Landmarker Lite de Google MediaPipe usan la versión float16/1 distribuida en https://storage.googleapis.com/mediapipe-models/ . La biblioteca web @mediapipe/tasks-vision es la versión 0.10.22-rc.20250304. Se incluye la licencia Apache 2.0. El modelo de vigilancia se obtuvo de OpenCV Zoo, carpeta object_detection_nanodet, con su archivo de licencia.

Para compilar Android en Linux, instala JDK 17 o 21, Android SDK Platform 35 y Build Tools 35.0.0. Define ANDROID_HOME y ejecuta `bash android/build.sh`. La firma de prueba es temporal. Para Linux instala dpkg, squashfs-tools y configura RUNTIME con la ruta absoluta al runtime oficial AppImage tipo 2 de x86-64 antes de ejecutar `bash linux/build.sh`.
