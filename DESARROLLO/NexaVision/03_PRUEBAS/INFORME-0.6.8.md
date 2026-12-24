# NexaVision 0.6.8
- Diseño: márgenes móviles y reserva superior, logos SVG inline, controles y tarjetas compactos.
- Visor: tamaño de pantalla independiente del buffer, object-fit contain, scroll normal; recorte explícito, mínimo 18% por eje y descarta bandas vacías. Restablecer encuadre.
- Rendimiento: cámara móvil ideal 640x480/24 FPS, perfil equilibrado móvil 640 px máximo, caché temporal de postura/rostro, actualizaciones de texto solo al cambiar, etiquetas sin ordenación innecesaria. No se midieron FPS reales.
- 15 casos nuevos de geometría/cadencia, 9 pruebas estáticas Android/layout; pruebas anteriores preservadas.
- APK actualizado a versionCode 10/nombre 0.6.8, minSdk 29. DEX original conservado, recursos actualizados y firma v2 con certificado de 0.6.7. Verificación independiente firma/digest, CRC, alineación de entradas almacenadas, DEX y archivos. SDK y apksigner no disponibles. Fuente Java corregida, no compilada. Sin prueba nativa Honor.
- EXE, APP, DEB y RPM 0.6.8 reconstruidos; pruebas de extracción/HTTP. Sin MSI, DMG o AppImage actual. Ningún instalador antiguo en carpeta INSTALADORES.
- Rust: fuente experimental con siete pruebas declaradas, sin compilador en entorno. No integrado al runtime. No se atribuye rendimiento a Rust.

Resultado: 74 casos Node + 35 unittest = 109 automatizados aprobados; adicionalmente 1000 transiciones y 200 trayectorias sintéticas, y comprobaciones de paquetes.
