# Complementos de Puente 0.2

| Uso | Equipo | Software |
|---|---|---|
| Visor de gestos | Computador y cámara o archivo | Python 3.12 y navegador con WebGL 2 |
| Motor local Python | El mismo computador | Entorno virtual con requirements.txt y opción --python |
| Monitor y simulación | Computador | Python 3.12 y navegador. Abre monitor.py |
| Medición Wi-Fi | Adaptador Wi-Fi conectado al router propio | Windows con netsh, Linux con iw, o macOS con CoreWLAN y osascript |
| CSI experimental | ESP32 compatible con firmware csi_recv_router y cable USB de datos | pyserial y NumPy. Ejemplo con python monitor.py --csi COM4 |
| Movimiento de muñeca | BBC micro:bit con servicio BLE de acelerómetro activo y emparejado | Bleak. Ejemplo con python monitor.py --ble ID_DEL_DISPOSITIVO |

No compres equipos antes de comprobar la compatibilidad. En el entorno virtual, las bibliotecas opcionales se instalan con `python -m pip install -r sensores/requirements.txt`. Consulta sensores/README.md para configurar el firmware. Los sensores opcionales se inician solo al indicar sus parámetros y se cierran al terminar el proceso. Si indicas un dispositivo real, pulsar Simular solo cambia la vista. Para una simulación aislada arranca monitor.py sin parámetros.

En Windows se indica calidad en porcentaje. Linux y macOS usan dBm cuando el sistema proporciona el dato. Una interrupción se presenta sin valor. La lectura no identifica personas ni gestos, no confirma compatibilidad CSI ni demuestra detección detrás de paredes. El monitor conserva hasta 60 lecturas en memoria. No publica nombres de redes ni direcciones de dispositivos.
