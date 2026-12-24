# Registro de cambios · 0.4 en desarrollo

- Corregida la adaptación del motor Python: no descarta manos detectadas cuando falta una clasificación de gesto.
- Agregadas seis pruebas unitarias de adaptación de resultados de manos.
- Añadida una orientación breve en el menú inicial.

## Verificación
- 43 pruebas unitarias existentes de JavaScript: aprobadas.
- 6 pruebas unitarias nuevas de Python: aprobadas. Son simuladas; no miden precisión de visión.
- No se ha probado el motor Python completo: faltan OpenCV y MediaPipe en este entorno.
- No se han probado cámaras físicas ni los sistemas Android, Windows y macOS.
- No se han implementado detecciones de caídas, inmovilidad ni agresión. No usar para alertas de seguridad o emergencias.
- No se han generado instaladores ni APK para esta versión.

## Pendiente
Pruebas con videos anotados y cámaras reales, mejora del motor y del menú, validación por plataforma, empaquetado y registro de resultados. Cinco casos por función son un mínimo inicial, no una medida de precisión comercial.

## Ejecución adicional de pruebas (21 de diciembre de 2026)
- Node: 43 pruebas aprobadas; incluyen puntos simulados de dedos, brazos, cuerpo, rostro y palmas, iluminación y reglas de movimiento.
- Python: 30 pruebas aprobadas: 6 de adaptación de manos y 24 de sensores e interfaz de sensores.
- Compilación sintáctica Python: aprobada. Integridad del ZIP previo: aprobada.
- La suite de vigilancia no pudo ejecutarse: falta OpenCV. Ejecutarla desde su propia carpeta también requiere sus dependencias; desde la raíz no encuentra el módulo `wifi`.
- Sin cámara física ni MediaPipe/OpenCV, no se comprobó el reconocimiento real. No se han medido falsos positivos ni demostrado precisión o estabilidad.
- No se dispone de SDK Android ni se han construido o probado instaladores para Android, Windows o macOS en esta sesión.
