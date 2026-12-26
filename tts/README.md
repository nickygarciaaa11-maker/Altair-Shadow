# Altair Shadow — candidato de voces neuronales
Fecha: 26-12-2026. Rama experimental; no es una release ni una APK firmada.

## Resultado
- Fuente: APK 10.10 (SHA256 65e70cbbee07abe1f6ef474e1f488626040f203e327837009b5f9698e61e09f3).
- Ocho muestras originales de la historia del valle (EN, ES, FR, PT, IT, JA, ZH y KO).
- 28 frases nuevas reemplazan rutas ya existentes de 7 cursos; español es una muestra de traducción, no un curso nuevo. La lectura inglesa de esa historia usa las frases actualizadas secuencialmente, evitando el audiolibro anterior y sus tiempos incompatibles.
- Generación local: Kokoro ONNX (7 idiomas) y Ppaso TTS ONNX (coreano), voces incorporadas. Sin claves, llamadas de inferencia externas ni clonación. Las descargas iniciales de modelos/dependencias requieren internet.
- Inglés: voz norteamericana estadounidense como aproximación, no voz canadiense certificada. Se pronuncia zed en el mapeo correspondiente. Español: fonemizador es-419, acento de la voz no validado. No se promete que estas voces sean idénticas a la del video.
- El video de referencia tiene audio y dura 25.33 s; nivel RMS -15.58 dBFS aproximadamente y silencios detectados 4.19–4.66 s y 22.38–25.33 s. No se pudo evaluar auditivamente su timbre en este entorno y no se usa como entrada a los motores.
- Prueba: generación exitosa de 8 muestras y 28 frases; FFmpeg decodifica cada archivo; el ZIP de reemplazo pasa CRC; JavaScript de lectura pasa node --check. No se ha probado en un dispositivo Android ni con oyentes nativos.
- Plan ampliado de 2594 MP3 existentes con texto identificado en la APK (lectura, palabras, diálogos, vocabulario y gramática). No equivale a generar ni validar todos esos audios. Los demás MP3 requieren un inventario/mapeo adicional. Nunca transformar archivos de ambiente o música como si fueran voz.
- La APK contiene 7386 MP3 totales. No se reemplazan indiscriminadamente clips, música ni sonidos ambientales.
- La publicación queda bloqueada hasta validar escucha y reproducción en Android, reconstruir APK a partir de fuente de confianza, firmarla con la clave original y verificar versión y actualización. No se solicita ni guarda la clave en el repositorio.

## Reproducir localmente
Python 3.12, Node.js y FFmpeg en PATH:
```sh
python3 -m venv .venv
. .venv/bin/activate
pip install -r tts/requirements.txt
python tts/prepare_models.py
python tts/generate.py /ruta/Altair_Shadow_10_10.apk --scope valley --out candidate
python tts/integrate.py /ruta/Altair_Shadow_10_10.apk candidate Altair_Shadow_TTS_overlay.zip
# Plan de ampliación sin producir audio
python tts/generate.py /ruta/Altair_Shadow_10_10.apk --scope mapped --plan --out plan
# Producción adicional solo tras probar el audio y los textos
python tts/generate.py /ruta/Altair_Shadow_10_10.apk --scope mapped --out candidate
```
El overlay no es un instalador, solo contiene recursos con las rutas que el proyecto ya utiliza. No alterar entrega/ o publicar una APK modificada sin firma válida.

## Licencias de origen
- [Kokoro-82M](https://huggingface.co/hexgrad/Kokoro-82M) — Apache-2.0 (pesos); [kokoro-onnx](https://github.com/thewh1teagle/kokoro-onnx) — MIT; [Misaki](https://github.com/hexgrad/misaki) — Apache-2.0. Conservar avisos al redistribuir modelos/código.
- [Ppaso TTS](https://huggingface.co/akamotaco/ppaso-tts-v1/tree/53d09664c4f636a5fb6f2ebe3ec22cd83ee249b9) — Apache-2.0. La voz se genera con su modelo incorporado. No se redistribuyen pesos en este commit.
- FFmpeg y dependencias tienen licencias propias; no se incluyen sus binarios. Revisar avisos de dependencias específicas si se empaquetan en algún futuro.
