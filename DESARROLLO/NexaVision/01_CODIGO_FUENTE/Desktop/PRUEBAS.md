# Puente 0.2 · Informe de pruebas

## Menú nuevo y panel de señal

El ZIP contiene código y pruebas. No incluye instaladores actualizados. El visor de escritorio se verificó en Chromium para Linux con una cámara simulada e imágenes. Los archivos de resultados están en pruebas/.

- 24 pruebas de anatomía con Node. Seis por grupo de dedos, brazos, cuerpo y colocación de etiquetas. Repite con `node --test pruebas/anatomia.mjs`.
- La prueba de menú usó 1150 y 390 píxeles de ancho, dos motores, una imagen de victoria, una postura y una cámara simulada. Al detectar una etiqueta del pie fuera de lugar, se corrigió el cálculo y se repitió la revisión. Repite con `python pruebas/menu.py URL_LOCAL CARPETA_FOTOS RUTA_CHROMIUM` con puente.py en modo --python, URL local terminada en / sin parámetros y los archivos victory.jpg y pose.jpg de MediaPipe.
- 24 pruebas de consulta de señal y aislamiento del servidor con `python pruebas/test_sensores.py`. Ocho comprobaciones de interfaz con `python pruebas/panel.py` y Playwright. Se simularon las respuestas del sistema, incluidas doce alternancias rápidas, pérdida y retorno de señal. El entorno Linux real informó que faltaba iw. No se validaron adaptadores Wi-Fi reales, Windows, macOS ni dispositivos conectados.
- Al probar el visor principal se mantuvieron los resultados de referencia en las imágenes reservadas. Las pruebas de gestos no miden la exactitud de los ángulos ni de la flexión de los dedos.

## Resultado del visor

Se procesaron las mismas 100 imágenes reservadas con dos motores. Cada grupo tenía 25 imágenes. Se leyó la etiqueta en la interfaz de Chromium. La prueba usó archivos de imagen independientes con la opción **Solo piedra, papel y tijera**. El modo en vivo exige dos resultados seguidos y se evaluó por separado con una fuente simulada.

| Grupo | Motor Python | Motor del navegador |
|---|---:|---:|
| Piedra | 23/25 | 24/25 |
| Papel | 25/25 | 25/25 |
| Tijera | 24/25 | 24/25 |
| Otras poses sin las tres señales | 24/25 | 22/25 |
| Total | 96/100 | 95/100 |

El motor Python omitió dos piedras y una tijera. Asignó papel a una imagen de control. El motor del navegador omitió una piedra y una tijera. Asignó papel a dos controles y piedra a otro. Ninguno de los dos confundió directamente una de las tres señales con otra en esta prueba.

La muestra de Google RPS contiene 500 imágenes. La partición de entrenamiento incluyó 400 y el modelo se ajustó con las que tenían una mano utilizable. Las 100 imágenes restantes no se usaron para ajustar sus pesos. Se habían inspeccionado resultados generales del lote antes de construir el clasificador. Esta es una evaluación interna y puede haber manos o fondos parecidos entre particiones. No hay una evaluación externa por persona o dispositivo.

El clasificador especializado obtuvo 93/100 con los puntos originales de la partición reservada. Con cinco particiones rotativas obtuvo 93, 93, 92, 93 y 95 aciertos de 100. La entrada al visor sigue otra ruta de reescalado y compresión, por eso los resultados pueden cambiar. No se debe extrapolar la cifra a los siete gestos generales, a cámaras físicas, a personas distintas ni a condiciones reales de vigilancia.

## Movimiento y recuperación

- Se corrigió la pérdida de movimientos lentos. El visor usa el centro de la palma y conserva referencias recientes durante un máximo de 900 ms. La prueba de ida y vuelta que antes omitía la izquierda registró ambas direcciones en los dos motores.
- Chromium superó 10 de 10 secuencias con una mano de prueba en un lienzo que alimentaba una cámara simulada. Se probaron izquierda, derecha, arriba, abajo y reposo, con 12 y 24 pasos. Son desplazamientos controlados de una foto, no diez personas ni diez grabaciones reales.
- El visor liberó la cámara al simular un modelo inaccesible. Volvió a arrancar al recuperar el archivo, sin recargar la página. También detectó el permiso denegado, dejó de mostrar resultados antiguos al interrumpirse los fotogramas, recuperó la señal, intercambió zoom y prioridad de manos, cambió los modos de señas y cerró tres sesiones consecutivas. No hubo excepciones de página en la última ejecución.
- Las pruebas de reglas superaron 200 trayectorias sintéticas a distintas velocidades e intervalos, 1.000 cambios con mano presente y casos de oclusión y baja confianza. Se eliminó el uso de un punto de postura como sustituto de un rostro. Estas pruebas no garantizan que el modelo nunca confunda un objeto con una parte del cuerpo.
- En grupos de prueba con fotos individuales del modo general se comprobaron victoria, índice arriba, puño y pulgar arriba, con variaciones de iluminación, espejo, resolución y desenfoque. No se estimó una tasa global para las siete señales.

## Alcance

El entorno de prueba usó Linux x86-64, Python 3.12, Chromium sin interfaz visible y aceleración gráfica simulada. Se comprobó la ejecución con servidor local, lectura de imágenes y captura simulada. En la versión 0.1 se verificaron la firma y alineación del APK, la extracción del DEB y AppImage, sus lanzadores y la coincidencia de los archivos web y modelos. No se instalaron en equipos físicos. Quedan pendientes Windows, macOS, otros navegadores, Android WebView real, cámara física, RTSP y llamadas reales. Los sensores Wi-Fi y Bluetooth se ejecutaron con datos artificiales. No se activan por defecto.

## Repetición

Para probar la lógica sin imágenes, usa Node.js 20 o posterior desde la carpeta del proyecto.

```bash
node test_rules.mjs
node pruebas/movimiento.mjs
```

Para probar el navegador utiliza el entorno de Python y Playwright. Descarga la [foto de victoria de MediaPipe](https://storage.googleapis.com/mediapipe-assets/victory.jpg) como victory.jpg.

```bash
python -m pip install playwright
python -m playwright install chromium
python pruebas/navegador.py victory.jpg
```

Para repetir el entrenamiento, trabaja en una copia porque el script regenera los pesos de web/rps.mjs. Descarga la [muestra RPS de Google](https://storage.googleapis.com/mediapipe-tasks/gesture_recognizer/rps_data_sample.zip) y descomprime la carpeta rps_data_sample. Usa Python 3.12 con los requisitos del motor. Las imágenes de ejemplo no se redistribuyen.

```bash
python -m pip install scikit-learn==1.8.0
python muestras.py rps_data_sample > rps.jsonl
python entrenar.py rps.jsonl
node test_rules.mjs reserva.json
python puente.py --python --port 8967 --no-browser
```

Desde una segunda terminal con el mismo entorno, ejecuta los dos comandos siguientes. El primero usa el motor Python y el segundo ejecuta los modelos en Chromium.

```bash
python pruebas/visor.py rps_data_sample "http://127.0.0.1:8967/?motor=python"
python pruebas/visor.py rps_data_sample "http://127.0.0.1:8967/"
```

Para una validación con cámara real, repite cada clase con distintas personas, fondos y distancias. Registra los aciertos, los errores y las omisiones por separado. Añade controles sin manos, una mano que cruza la cara, dos manos que se cruzan y una interrupción de la cámara. No compartas imágenes privadas para realizar esta comprobación.

## Dos pruebas adicionales de aislamiento

1. Se simuló una solicitud pendiente de cámara. Se pulsó Detener y después se concedió el permiso. Las diez repeticiones cerraron la pista recibida, dejaron la cámara sin vincular y no reactivaron el visor.
2. Se interceptaron las peticiones de la página en Chromium desde un contexto nuevo, con los trabajadores de servicio bloqueados. Solo se permitieron lecturas GET de archivos locales del paquete. Los tres modelos cargaron correctamente. El visor identificó la misma pose como Victoria en modo general y Tijera en modo específico. Se observaron cero solicitudes a destinos externos, cero conexiones WebSocket y cero excepciones de la página.

Estos controles corresponden a una cámara simulada y al motor web. No son una auditoría del sistema operativo, de otras aplicaciones ni del hardware. El modo Python usa peticiones POST hacia el servidor local para procesar las imágenes.

Para repetir ambas pruebas, usa la foto victory.jpg indicada arriba y ejecuta `python pruebas/aislamiento.py victory.jpg`.
