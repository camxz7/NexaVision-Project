# Alternativas investigadas (no integradas ni validadas)
Mantener MediaPipe como motor principal.
1. MoveNet Lightning: candidato ligero para postura; modelo de 17 puntos, no sustituye manos ni rostro. https://blog.tensorflow.org/2021/08/pose-estimation-and-classification-on-edge-devices-with-MoveNet-and-TensorFlow-Lite.html
2. RTMPose Hand: candidato de contraste de puntos de manos, requiere detector y benchmark. https://mmpose.readthedocs.io/en/latest/user_guides/inference.html
3. ONNX Runtime Web: ejecución WebGPU si compatible, WASM como alternativa; comprobar compatibilidad de operadores y dispositivos. https://onnxruntime.ai/docs/tutorials/web/
4. TensorFlow.js MediaPipeHands lite: alternativa de menor peso; evaluar precisión y velocidad antes de añadir. https://github.com/tensorflow/tfjs-models/tree/master/hand-pose-detection
Para cada candidato: 5+ pruebas de integración (inicio, compatibilidad, precisión, latencia, recuperación de fallos); no incluirlo automáticamente si empeora rendimiento.
