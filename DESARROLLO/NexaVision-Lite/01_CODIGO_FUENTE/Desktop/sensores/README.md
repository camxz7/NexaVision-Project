# Sensores opcionales de laboratorio

Se ejecutan por separado. Las simulaciones solo prueban el tratamiento de las muestras. No demuestran cobertura, identificación de personas ni precisión de gestos. La aplicación de cámara funciona sin radios.

## Wi-Fi

El ejemplo espera la salida CSV CSI_DATA con pares I/Q de un ESP32 autorizado, conectado por USB y programado con el ejemplo [csi_recv_router de Espressif](https://github.com/espressif/esp-csi/tree/master/examples/get-started/csi_recv_router). No basta con leer las barras de señal del router. No se incluye firmware ni se han probado radios. Los formatos compactos especiales de algunos chips requieren adaptación.

Desde la raíz, con Python 3.12 y el entorno de sensores activo, ejecuta lo siguiente.

```bash
python -m pip install -r sensores/requirements.txt
python vigilancia/wifi.py
```

El último comando usa una simulación. Para datos del dispositivo propio ya configurado utiliza `python vigilancia/wifi.py --puerto COM4 --baud 115200`, sustituyendo puerto y velocidad por los reales. Deja la zona quieta en las primeras 100 muestras. Si cambia el número de subportadoras, el algoritmo vuelve a calibrar. Un ventilador u objetos móviles pueden alterar la señal. El prototipo de vigilancia permite mostrar este indicador con `--wifi COM4` en el entorno que tenga instalado pyserial. Nunca lo usa para activar una alerta de persona.

## Bluetooth Low Energy

Se ha elegido como referencia una placa BBC micro:bit con el [servicio del acelerómetro de MakeCode](https://makecode.microbit.org/reference/bluetooth/start-accelerometer-service). La placa puede montarse en la muñeca. La dirección o UUID se introduce explícitamente. El programa espera tres enteros con signo de 16 bits en orden little endian. Las pulseras de otras marcas pueden necesitar otro protocolo.

```bash
python sensores/bluetooth_muneca.py
```

El comando anterior simula muestras y una interrupción. Para hardware propio ya emparejado, habilita el servicio en la placa y usa `python sensores/bluetooth_muneca.py --dispositivo ID_DEL_DISPOSITIVO`. El umbral es experimental. Una sacudida cambia la aceleración, pero no permite distinguir qué dedos se extendieron. No hay conexión automática con el visor.

Antes de probar en un lugar compartido, acuerda con las personas qué zona y qué actividad se analizarán. No se requiere enviar imágenes, contraseñas ni direcciones de red al autor del programa.
