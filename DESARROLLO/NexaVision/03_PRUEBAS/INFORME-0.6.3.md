# Resultados nuevos
- 43 casos de Node, 33 unittest Python, 39 casos de comparación sintética y 5 de vigilancia: 120 casos aprobados (incluyen suites contenedoras de movimiento). Los 200 trayectos y 1000 transiciones son simulados.
- MediaPipe Python 0.10.21, OpenCV 4.11.0: inferencia en diez fotografías y cinco controles uniformes sin detecciones. El pulgar arriba de confianza .74 se omitió con umbral .75; también se omitieron etiquetas de dos manos con confianza .73. No equivale a prueba de cámara real.
- Evaluación de la misma reserva histórica (100 imágenes, 25 por grupo), inferencia Python con reglas del visor: 95/100; piedra 23/25, papel 25/25, tijera 24/25, otras poses sin gesto específico 23/25. Tres omisiones y dos falsos positivos de papel. Este conjunto no es un nuevo conjunto externo ni mide todos los gestos. No se cambiaron los pesos ni umbrales. Resultados en reserva-resultados.txt.
- Android: seis comprobaciones estáticas (CRC, manifest/DEX, assets, ABI, alineación y firma). No se instaló ni se ejecutó Android.
- AppImage: binario tipo 2, extracción y arranque del servidor; cinco archivos HTTP 200 con bytes idénticos. Además Chromium sobre el visor extraído: 5/5 imágenes de prueba, pantalla 390px sin desbordamiento, sin excepciones de página. No se probó montaje FUSE.
- EXE: tres arquitecturas verificadas por cabeceras PE, sin ejecución nativa.
- MSI, RPM, DMG: recetas incluidas sin ejecución; bash -n para shell, XML WiX bien formado. No hay compiladores disponibles. No se incluyen archivos ficticios.
- Los demás logs de versiones anteriores son históricos. Esta edición no contiene inferencia real MoveNet, no se probó cámara física, y no es una versión apta para seguridad crítica.
