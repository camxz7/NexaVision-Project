# Validación de revisión 0.6.4
- RPM: 36 entradas, archivos y permisos verificados de forma independiente mediante libarchive frente al DEB. Nombre, arquitectura noarch, tamaños y hashes coinciden. Visor extraído ejecutado con cinco recursos HTTP 200 y bytes idénticos. No se pudo ejecutar rpm/rpmbuild/dnf. El formato usado lleva encabezados RPM v4 y lead histórico v3.0. Sin firma.
- macOS APP: plist, permiso de lanzador, icono ICNS, sintaxis y ayuda, y cinco comprobaciones HTTP. Ejecutado en Linux con Python, no macOS. Sin firma ni notarización.
- MSI, DMG: no construidos. El entorno no dispone de WiX/hdiutil ni SO nativos. La actualización de paquetes del entorno falló en comprobación TLS; no se desactivó esa protección.
- Flujo de compilación nativa: YAML leído correctamente, no validado en GitHub Actions ni ejecutado.
- APK/EXE/DEB/AppImage anteriores conservados sin cambios y sin repetir las pruebas nativas.
- No se modificó ni calificó de nuevo el motor de detección.
