# NexaVision 0.6.7 - revisión de instaladores
- Android: compilado AAPT2 + ECJ + D8, alineado y firmado con una clave de prueba nueva. AAPT confirma minSdk 29, targetSdk 35 y versionName 0.6.7. Identidad local.nexavision.viewer separada de antigua. Apksigner verifica rango 29-36; firmas v2/v3 y digest independientes; CRC, DEX y 19 recursos correctos. Captura de pantalla solo en API >=34, camara es función principal. Prueba en Honor real pendiente.
- Windows: tres EXE zipapp 0.6.7. Cabeceras PE, CRC, copia de 19 recursos, lanzador, rechazo de sobreescritura y cinco HTTP por arquitectura comprobados en Linux. Requiere Python. Sin MSI ni firma.
- macOS: APP y archivo ZIP 0.6.7. Info.plist, icono, permisos, 19 recursos y cinco HTTP correctos en Linux. Sin DMG ni notarización.
- Linux: DEB reconstruido; RPM 37 entradas verificadas frente al DEB con libarchive y cinco recursos HTTP. RPM sin firma y no instalado con rpm/dnf. AppImage tipo 2 reconstruido, extraído y arranque HTTP comprobado; FUSE no probado.
- No se modificaron pesos de detección. No hay pruebas nuevas de camara fisica ni ejecucion nativa Windows/macOS/Android. Los logs anteriores se conservan como históricos.
- Se eliminaron instaladores viejos de la carpeta INSTALADORES; un único ZIP final estándar sin ZIP64 ni contraseña.
