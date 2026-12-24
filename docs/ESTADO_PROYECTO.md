# Estado técnico (23 de diciembre de 2026)

Versión base 0.7.0 con cambios sin publicar.

## Verificado (simulaciones y Chromium con cámara sintética)

- 148 pruebas Node por edición.
- Cámara liberada y recuperada al ocultar la página.
- Resultados visibles con inferencia de 160 a 500 ms (resultados sintéticos).
- Reintentos del Worker y modo lento manual.

## Pruebas de paquetes

Tras `python3 tools/construir-paquetes.py`, con `NEXAVISION_INSTALLERS` apuntando a `DESARROLLO/<edición>/INSTALADORES`:

- Pasan `contrato-ui` (incluido `test_copias`) y los demás contratos.
- `verificar-paquetes` supera Windows y macOS y **falla en el APK**: el de 0.7.0 no contiene el código actual y no se puede regenerar sin el SDK de Android y la clave de firma. `VERIFICAR.py` se detiene ahí.
- `mobile-layout` e `identidad-android` solo comprueban el APK 0.7.0, no el código nuevo.

## No verificado

- Teléfonos y equipos reales: cámara, segundo plano, FPS, CPU, RAM, sesiones largas.
- `onPause`/`onResume` y pantalla encendida en un teléfono (el Java compila).
- Precisión de los modelos y falsos positivos de postura.
- Umbrales del modo lento.

## Problemas conocidos

- En equipos lentos el dibujo va hasta 2 s (manos) o 4 s (postura, rostro) por detrás.
- Movimiento y trayectoria fallan con IA muy lenta; la trayectoria no funciona en modo lento.
- En el navegador de escritorio la pantalla puede apagarse en sesiones largas.
- MSI, AppImage y DMG no se han ejecutado.
- `paquetes-nativos.yml` de cada edición no está en la raíz y GitHub no lo ejecuta.
- En Normal, el contador de postura y rostro puede marcar 0,0/s en modo lento.
- Duplicación del código entre ediciones y plataformas.
