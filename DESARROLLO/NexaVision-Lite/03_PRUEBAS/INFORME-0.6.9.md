# NexaVision 0.6.9 — Informe técnico
La referencia recibida (108951.mp4) dura ~15 s y tiene 720×1280, 30 FPS nominales. Muestra seguimiento de una mano y visualización ilustrada de escritura; no prueba latencia del modelo ni exactitud. No se adjunta el vídeo privado.
## Cuello de botella anterior
El mismo ciclo dibujaba la cámara solo después de inferir. Además, el intervalo mínimo de 85 ms (~11,8 ciclos/s cuando no era prioridad manos) y llamadas IMAGE independientes a varios modelos limitaban la cadencia.
## Cambios
- Cámara de vista directa por compositor; puntos en canvas separado. Recorte/imagen/proyección necesitan copia de vista.
- Worker clásico para aprovechar importScripts de MediaPipe con OffscreenCanvas cuando está disponible. Intenta GPU, vuelve a CPU; si Worker falla, vuelve a inferencia CPU en hilo principal. Solo un fotograma en vuelo.
- Modo VIDEO y marcas crecientes. Cada modelo tiene su propio turno. Las manos tienen mayor cadencia; rostro y postura siguen activos con menor frecuencia. Detecciones vencidas se descartan, sin interpolar gestos inexistentes.
- Fluido por defecto en móvil: análisis inicial 384 px, adaptativo 256–480; fuente solicita 30 FPS. Menor resolución puede perder gestos pequeños. Vista y análisis no comparten resolución.
- Métricas separadas: callbacks/captura de vídeo, resultados de manos, postura y rostro por segundo, última latencia IA. Las FPS del vídeo son estimación de fotogramas presentados/recibidos y no medición de pantalla física.
- Rastro visual de índice opcional, limitado a una mano clara y un segundo. No lee texto ni calcula distancias reales.
## Validación
Pruebas lógicas/simulación de planificación, Worker simulado, pruebas de contrato y paquetes. El vídeo se inspeccionó y se usó su cadencia nominal como referencia de simulación, no se ejecutó MediaPipe sobre él: navegador real no disponible en entorno y no hay MediaPipe Python instalado. No hay medición real en Honor. La simulación no demuestra aceleración de GPU ni inferencia a 20 FPS.
## Límite Android
APK assets actualizados y firma v2 comprobada independientemente, mismo DEX anterior; el manifiesto pasa a 0.6.9/code 11/min 29. La fuente Java de proyección cambia de 125ms a 40ms nominales y baja tamaño/JPEG; falta SDK para compilar esta mejora y la corrección nativa anterior de insets. Compartir pantalla en el APK conserva ~8 FPS máximo de origen.
## Empaquetado
DEB, RPM experimental, EXE y APP reconstruidos; MSI, DMG y AppImage no disponibles. Windows/macOS no ejecutados de forma nativa. Rust se conserva como prototipo sin compilador, no participa en la velocidad.

Resultado ejecutado: 107 casos Node + 43 unittest = 150 aprobados. Incluye 41 nuevos (26 planificación/Worker, 6 trayectoria, 1 integración DOM simulada, 8 contrato estático), además de 1000 transiciones y 200 trayectorias sintéticas de regresión previa. También se comprobaron los bytes, firma APK, PE/ZIP, APP, DEB/RPM. La prueba de DOM con cámara simulada y demora de 330ms en la inferencia observó 25–35 FPS de fuente simulada; no es benchmark de hardware.
