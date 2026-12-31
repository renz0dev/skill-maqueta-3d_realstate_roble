#!/usr/bin/env python3
# Daniel · @danielg_49
# Voz Kokoro (kokoro-onnx), el motor por defecto. Funciona de dos maneras.
#   - Como módulo: sintetizar(texto, voz, velocidad, salida_wav)
#   - Como script suelto (lo usa render.py si kokoro_onnx está en otro Python):
#       python voz_kokoro.py texto.txt salida.wav am_michael 1.0
import os
import sys

NOMBRE_ONNX = "kokoro-v1.0.onnx"
NOMBRE_VOCES = "voices-v1.0.bin"


def carpetas_modelo():
    aqui = os.path.dirname(os.path.abspath(__file__))
    c = []
    if os.environ.get("KOKORO_DIR"):
        c.append(os.environ["KOKORO_DIR"])
    c += [os.path.join(aqui, "..", "modelos"), os.path.expanduser("~/.cache/kokoro")]
    return c


def buscar_modelo():
    for d in carpetas_modelo():
        a, b = os.path.join(d, NOMBRE_ONNX), os.path.join(d, NOMBRE_VOCES)
        if os.path.exists(a) and os.path.exists(b):
            return a, b
    aqui = os.path.dirname(os.path.abspath(__file__))
    sys.exit("[error] No encuentro el modelo de Kokoro. Descárgalo con este comando y vuelve a probar:\n"
             "  bash %s/descargar_kokoro.sh" % aqui)


def sintetizar(texto, voz, velocidad, salida):
    import soundfile as sf
    from kokoro_onnx import Kokoro
    onnx, voces = buscar_modelo()
    k = Kokoro(onnx, voces)
    audio, sr = k.create(texto, voice=voz, speed=velocidad, lang="en-us")
    sf.write(salida, audio, sr)


if __name__ == "__main__":
    texto = open(sys.argv[1], encoding="utf-8").read()
    sintetizar(texto, sys.argv[3], float(sys.argv[4]), sys.argv[2])
