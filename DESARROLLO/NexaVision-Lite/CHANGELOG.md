## Sin publicar (sobre 0.7.0)
- La trayectoria del índice vuelve a dibujarse con IA lenta (`trail.mjs`, `app.js`).
- Android mantiene la pantalla encendida (`Main.java`).
- Paquetes reproducibles (`tools/construir-paquetes.py`); instaladores 0.7.0 retirados salvo los APK.
- Corregida la búsqueda de la licencia de `distlib` al generar los EXE.
- Los scripts RPM, AppImage, DMG y MSI de Lite usaban la identidad de Normal; el MSI tiene ahora su propio `UpgradeCode`.
- Cámara: se libera en segundo plano (`visibilitychange`, `onPause`/`onResume`) y se recupera sin solicitudes simultáneas (`app.js`, `Main.java`).
- Resultados: antigüedad adaptativa con máximo y turnos para modelos secundarios (`realtime.mjs`); ventana de confirmación de gestos acorde (`confirmation.mjs`, `app.js`).
- Postura: ya no exige resultado facial si ve la cabeza (`rules.mjs`).
- Worker: reintentos limitados, timeout y sin respaldo bloqueante tras un fallo (`recovery.mjs`, `worker-client.mjs`, `inference-worker.js`, `app.js`).
- Pruebas: `slow`, `lifecycle`, `timeout`.
- Modo lento manual en Ajustes, apagado por defecto (`slow-mode.mjs`, `app.js`, `index.html`); pruebas `slow-mode` y `slow-app`.
- Eliminado el paso automático al hilo principal cuando no hay Worker o falla su constructor.
- `PRUEBAS-DESARROLLO.sh` ejecutable.
- APK sin reconstruir.

# 0.6 desarrollo
- Adaptador opcional MoveNet y comparación de 17 puntos; discrepancias se ocultan.
- Menú adaptable y estado de validación secundaria.
- No se incluye modelo MoveNet ni instaladores nativos nuevos.

## 0.6.1
Empaquetado DEB actualizado, APP lanzadora sin firma y CMD. No se modificó el reconocimiento.

0.6.2: lanzadores Windows compilados de forma cruzada, no ejecutados en Windows. MSI, APK, RPM, AppImage y DMG pendientes.

## 0.6.3 — desbloqueo de paquetes
- SDK Android recuperado: APK compilado y firma verificada.
- Runtime AppImage recuperado: AppImage x86_64 creado a partir del DEB anterior; extracción y arranque probados.
- Pruebas MediaPipe reales con fotografías y controles. Sin modificación de umbrales.
- Recetas para MSI, RPM, DMG; sin compilación en este entorno.

## 0.6.4 (revisión de empaquetado)
- RPM v4 experimental creado a partir del DEB, comprobado mediante libarchive, hashes y HTTP; no instalación por rpm/dnf.
- APP: icono ICNS, metadatos y localización de Python; prueba de arranque en Linux.
- Flujo nativo manual para RPM, MSI y DMG; no ejecutado. No se añaden MSI ni DMG ficticios.
- Sin cambios en modelos ni motor de gestos.

## 0.6.5 — revisión de interfaz y empaquetado
- Menú adaptativo compartido, guía de funciones y ayuda.
- DEB y RPM experimental actualizados; app macOS con recursos actualizados.
- APK anterior y código Android actualizado por separado.

## 0.6.6
Perfiles de resolución, conexiones por lotes, métricas de rendimiento y guías/pruebas en raíz. DEB actualizado; APK anterior, MSI y DMG pendientes.

## 0.6.6 - revision de instaladores
Nuevos EXE de instalacion Windows con Python, APP ZIP independiente, verificacion criptografica APK anterior, minSdk 29 y clave persistente en receta. Sin compilacion Android nueva, MSI/DMG pendientes.

## 0.6.7
APK compilado (Android 10+, nueva identidad de prueba), DEB/RPM/AppImage actualizados, EXE y APP actualizados. Guias consolidadas. Sin MSI ni DMG.

## 0.6.8
Visor estable, recorte explicito, iconos inline, reserva de barra de estado, cadencias y perfil movil. APK reempaquetado con DEX anterior y misma firma; DEB/RPM/APP/EXE nuevos. Rust experimental no compilado.

## 0.6.9
- Vídeo independiente del análisis, capa transparente de puntos y copia sólo para recorte/proyección/imagen.
- Worker clásico, MediaPipe VIDEO, GPU automática y fallback CPU, un trabajo por vez sin cola.
- Perfil Fluido y frecuencia de análisis adaptativa, métricas de vídeo/manos y secundarios independientes.
- Trayectoria opcional del índice; no reconocimiento de escritura ni mediciones físicas.
- Fuente nativa Android: cadencia de proyección 40 ms y JPEG más pequeño, todavía no compilada. APK con assets nuevos sobre mismo DEX y firma de prueba.

## 0.7.0 — NexaVision Lite
Lite: una mano, dedos, palmas, movimiento de mano y trayectoria. No carga rostro/postura, cuenta con un único modelo. Perfil inicial 320 px, adaptación 240-384 px (Fluido).
- Menú inferior y pantallas independientes. Confirmación de gestos con muestra nueva.
