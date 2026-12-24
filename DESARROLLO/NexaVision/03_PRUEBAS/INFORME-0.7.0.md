# NexaVision 0.7.0
Normal: dos manos, dedos, palmas, rostro, postura, brazos, cuerpo, movimiento y trayectoria. Tres modelos independientes. Fluido móvil 448 px iniciales, adaptación 320-576 px; confirmación de tres observaciones independientes.
## Cambios de diseño
Barra inferior fija con cuatro menús independientes, zona segura inferior, estado de captura, control global de parada y navegación por teclado. Cada sección oculta las otras. No se reinicia la fuente al navegar, pero se pausa el análisis hasta volver al Visor.
## Precisión y rendimiento
Video y canvas de puntos siguen separados. MediaPipe VIDEO, Worker clásico, GPU con fallback, sin cola de cuadros. Confirmación sólo con muestras nuevas, continuidad espacial y rechazo por pérdida de seguimiento. Normal requiere tres muestras, Lite dos. No se finge seguimiento ni se cuentan repintados como inferencias. Meta 20–30 FPS de vídeo en equipos compatibles, no medida física aquí. Menos resolución o una mano pueden perder detecciones.
## Videos de referencia
Los dos clips proporcionados presentan afirmaciones de detección a través de paredes con Wi-Fi CSI y una visualización verde con marcadores de personas. No permiten demostrar que la señal Wi-Fi haya generado las detecciones; no se incorporó esa funcionalidad. Se investigaría por separado en un laboratorio autorizado, con mediciones de hardware y datos de prueba. Los vídeos no se redistribuyen.
## Distribución y límites
APK 20658742 bytes, firmado v2 de prueba con clave anterior, base DEX anterior. Se modificó la identidad de Lite en manifiesto y tabla de recursos y se comprobó estructuralmente, sin prueba de instalación nativa. Android 10+; compartir pantalla conserva el límite previo de ~8 FPS, mejoras Java pendientes de SDK. DEB/RPM experimental/EXE/APP nuevos. MSI, DMG y AppImage pendientes. Rust sigue como prototipo no compilado. Sin nueva inferencia real ni ejecución nativa Android/macOS/Windows.

Resultado ejecutado: 125 casos Node + 57 unittest = 182 aprobados por edición (32 nuevos respecto de 0.6.9). La ejecución DOM/cámara/Worker es simulada. Paquetes verificados por extracción, bytes, HTTP y comprobación independiente de firmas y metadatos. No son pruebas de precisión visual ni de FPS en un teléfono.
