# NexaVision 0.6.6 — revisión de pruebas
- 18 pruebas nuevas (6 resolución, 6 dibujo por lotes, 6 métricas), 59 pruebas Node totales aprobadas.
- 1000 transiciones sintéticas existentes y 9 pruebas unitarias Python aprobadas.
- 10 pruebas estáticas/HTTP aprobadas. Recursos idénticos entre visor desktop, fuente Android y macOS.
- Pruebas opcionales test_movenet no ejecutadas: pytest no instalado.
- El intento de interfaz en Chromium falló por ausencia del ejecutable real. No se midió FPS de cámara ni precisión real.
- DEB reconstruido. Windows usa lanzadores existentes. macOS app actualizada sin prueba nativa. Android APK anterior, fuente nueva.
- Mejora teórica: perfil Ligero 480px frente a Equilibrado 800px (64% menos píxeles para la misma relación de aspecto), sin ampliar fuentes pequeñas. Dibujo agrupa conexiones por color. No equivale a 64% más velocidad.
