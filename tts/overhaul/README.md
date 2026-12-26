# Voz integral — candidato de Altair Shadow 10.12

La rama de trabajo no publica APK ni modifica la versión estable. Generación local o GitHub Actions sobre runners estándar de un repositorio público, sin servicios de inferencia de pago. El mapa vincula cada archivo conocido con el texto fuente: 6,978 entradas, incluidos extras de español/canadiense, sin utilizar la grabación de referencia para clonar a una persona.

- Kokoro ONNX v1.0: Apache 2.0, inglés norteamericano (no certificación canadiense), español fonemizador es-419 (acento sin certificar), francés, portugués, italiano, japonés y mandarín.
- Ppaso: Apache 2.0, coreano, revisión fijada en prepare_models.py.
- Piper: GPL-3.0 motor local de generación, Thorsten alemán, dataset CC0. No se incorpora el motor a la APK.
- tiny-voca-ru: Apache 2.0, dataset sintético de VoiceDesign CC BY 4.0, diccionario MIT. No se usa ninguna voz de persona identificable como referencia.
- Fuentes: https://github.com/thewh1teagle/kokoro-onnx ; https://huggingface.co/hexgrad/Kokoro-82M ; https://huggingface.co/akamotaco/ppaso-tts-v1 ; https://github.com/OHF-Voice/piper1-gpl ; https://huggingface.co/rhasspy/piper-voices/blob/main/de/de_DE/thorsten/high/MODEL_CARD ; https://huggingface.co/egnch/tiny-voca-ru ; https://huggingface.co/datasets/egnch/tiny-voca-ru-dataset
- Se preservan ambientes no vocales y no se reconstruye música. Los antiguos MP3 sin llamada identificada no se presentan como sustituidos.
- Las muestras exactas de la captura son voice107/a0009.mp3 y voice107/a0353.mp3. La gramática y diálogos 10.7 contienen 473 archivos; todos han sido sintetizados como parte de la prueba local.
- Pendiente antes de publicación estable: todos los trabajos de generación, verificación de archivos y pronunciación, integración y firma Android con la misma clave, validación de reproducción en dispositivo. Nunca almacenar la clave de firma en Git.
