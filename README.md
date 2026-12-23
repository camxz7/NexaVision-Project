# NexaVision

Visión por computador en local, con cámara: manos y gestos, y en la edición Normal también postura y malla facial. No identifica personas.

## Normal y Lite

| | Normal | Lite |
|---|---|---|
| Modelos | GestureRecognizer, PoseLandmarker Lite, FaceLandmarker | GestureRecognizer |
| Manos | 2 | 1 |
| Postura y malla facial | Sí | No |
| Confirmación de gesto | 3 muestras | 2 muestras |

Son dos árboles de código separados (`DESARROLLO/NexaVision` y `DESARROLLO/NexaVision-Lite`). La diferencia está en `edition.mjs`, `index.html` y los modelos incluidos.

## Arquitectura

- App web (HTML, CSS, módulos JavaScript) común a todas las plataformas, con MediaPipe Tasks Vision (WASM).
- Flujo: vídeo en pantalla → copia reducida → Web Worker → puntos sobre un canvas. Un solo análisis en vuelo.
- Android: WebView con Java (`Main.java`, `Projection.java`), minSdk 29.
- Escritorio: servidor local en Python (`puente.py`) que abre el navegador.
- En `01_CODIGO_FUENTE`: `Android/` y `Desktop/` (la web está duplicada en ambos), `Empaquetado/`, `Rust/` (prototipo sin integrar).

## Requisitos, ejecución y pruebas

- Python 3.9+ y un navegador moderno para ejecutar. Node 20+ para probar.
- Sin dependencias de npm. MediaPipe y los modelos vienen incluidos.
- Motor Python opcional: `Desktop/requirements.txt` (no verificado).

```sh
git clone <URL> && cd NexaVision-Project
git config core.hooksPath tools/git-hooks
python3 DESARROLLO/NexaVision/01_CODIGO_FUENTE/Desktop/puente.py       # Normal
python3 DESARROLLO/NexaVision-Lite/01_CODIGO_FUENTE/Desktop/puente.py  # Lite
sh PRUEBAS-DESARROLLO.sh
```

En Windows usa Git Bash o WSL para el script de pruebas. GitHub Actions lo ejecuta solo en cada Pull Request (`.github/workflows/pruebas.yml`).

## Compilación

Primero reconstruye los paquetes desde el código (Linux con `dpkg-deb` y, para RPM, `rpmbuild`; `pip` completo de python.org o un entorno virtual):

```sh
python3 tools/construir-paquetes.py
```

Genera en `DESARROLLO/<edición>/INSTALADORES/` (ignorado por Git) los EXE de Windows, la `.app` de macOS sin firma, el DEB y el RPM.

| Destino | Cómo | Requisitos |
|---|---|---|
| APK | `01_CODIGO_FUENTE/Android/android/build.sh` | Android SDK 35 (`ANDROID_HOME`), JDK; `NEXAVISION_KEYSTORE`, `NEXAVISION_KEY_ALIAS`, `NEXAVISION_KS_PASS` |
| MSI | `Empaquetado/build-msi.ps1` | Windows y WiX 3 (sin ejecutar) |
| AppImage | `Empaquetado/build-appimage.sh` | `mksquashfs`, `RUNTIME` (sin ejecutar) |
| DMG | `Empaquetado/build-dmg.sh` | macOS (sin ejecutar) |

La clave de firma del APK no está ni debe estar en el repositorio.

## Estado por plataforma

| Plataforma | Estado |
|---|---|
| Android | El Java actual compila contra API 35; **no hay APK nuevo**. Los APK de `INSTALADORES/` son 0.7.0 sin correcciones |
| Windows | EXE se generan y se extraen bien en Linux; no probados en Windows. Requieren Python |
| Linux | DEB y RPM se generan; no instalados |
| macOS | `.app` se genera; no probada en macOS |
| Navegador | Probado en Chromium con cámara sintética |

## Comportamiento del código actual

- Segundo plano: la cámara se libera y se recupera al volver.
- Android: la pantalla se mantiene encendida con la app visible.
- Antigüedad de resultados: manos 450–2000 ms; postura y rostro 1250–4000 ms.
- Worker: tres reintentos; si fallan, vídeo sin análisis. Nunca pasa solo al hilo principal.
- Modo lento: opcional, en Ajustes, apagado por defecto. Puede interrumpir la imagen; máximo un análisis cada 500 ms; se detiene ante bloqueos excesivos.

## Problemas conocidos

Ver [docs/ESTADO_PROYECTO.md](docs/ESTADO_PROYECTO.md).

## Historial

| Referencia | Contenido |
|---|---|
| `v0.7.0-original` | Entrega 0.7.0 tal como se recibió |
| Sin publicar | Cámara en segundo plano, resultados con IA lenta, recuperación del Worker, modo lento y preparación del repositorio |

Detalle en el `CHANGELOG.md` de cada edición.

## Colaborar

Lee [CONTRIBUTING.md](CONTRIBUTING.md). No se trabaja directamente sobre `main`.

No hay licencia del proyecto. Las licencias de terceros incluidas se conservan junto a sus archivos.
