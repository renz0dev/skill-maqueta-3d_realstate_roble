# Daniel · @danielg_49
# Voz y tiempos de palabra: edge-tts (con internet), audio propio (con faster-whisper si está)
# o duración estimada cuando no hay voz.
import asyncio
import json
import os
import re
import subprocess

PALABRAS_POR_SEGUNDO = 2.6
PUNTUACION = ".,;:!?…"


def duracion_audio(ruta):
    r = subprocess.run(["ffprobe", "-v", "error", "-show_entries", "format=duration",
                        "-of", "default=nw=1:nk=1", ruta], capture_output=True, text=True)
    return float(r.stdout.strip())


def tokens(texto):
    return [t for t in texto.split() if re.search(r"\w", t)]


def estimar(texto, inicio=0.0):
    """Reparte las palabras en el tiempo según su longitud (≈2,6 palabras por segundo)."""
    toks = tokens(texto)
    if not toks:
        return [], 0.0
    pesos = []
    for t in toks:
        pesos.append(len(t) + 2 + (4 if t[-1] in PUNTUACION else 0))
    total = len(toks) / PALABRAS_POR_SEGUNDO
    s = sum(pesos)
    t0 = inicio
    out = []
    for tk, p in zip(toks, pesos):
        d = total * p / s
        out.append((tk, t0, t0 + d))
        t0 += d
    return out, total


async def _edge(texto, voz, velocidad, mp3):
    import edge_tts
    com = edge_tts.Communicate(texto, voz, rate=velocidad, boundary="WordBoundary")
    pal = []
    with open(mp3, "wb") as f:
        async for ch in com.stream():
            if ch["type"] == "audio":
                f.write(ch["data"])
            elif ch["type"] == "WordBoundary":
                ini = ch["offset"] / 1e7
                pal.append((ch["text"], ini, ini + ch["duration"] / 1e7))
    return pal


def kokoro(texto, voz, velocidad, wav, cache):
    """Sintetiza con Kokoro (con caché por texto, voz y velocidad), recorta silencios.
    Devuelve las palabras con tiempo repartido sobre la duración real (o con whisper si está)."""
    import hashlib
    import shutil
    import sys
    clave = hashlib.sha1(("%s|%s|%s" % (texto, voz, velocidad)).encode()).hexdigest()[:16]
    os.makedirs(cache, exist_ok=True)
    guardado = os.path.join(cache, clave + ".wav")
    if not os.path.exists(guardado):
        aqui = os.path.dirname(os.path.abspath(__file__))
        py = sys.executable
        try:
            import kokoro_onnx  # noqa: F401
            import soundfile  # noqa: F401
        except Exception:
            py = os.environ.get("KOKORO_PYTHON")
            if not py:
                sys.exit("[error] Falta kokoro-onnx. Instálalo con: pip install --break-system-packages kokoro-onnx soundfile\n"
                         "(o define KOKORO_PYTHON con el Python que ya lo tenga)")
        txt = guardado + ".txt"
        open(txt, "w", encoding="utf-8").write(texto)
        crudo = guardado + ".crudo.wav"
        r = subprocess.run([py, os.path.join(aqui, "voz_kokoro.py"), txt, crudo, voz, str(velocidad)])
        if r.returncode != 0:
            sys.exit("[error] Kokoro falló (mira el mensaje de arriba).")
        subprocess.run(["ffmpeg", "-y", "-loglevel", "error", "-i", crudo, "-af",
                        "silenceremove=start_periods=1:start_threshold=-50dB:stop_periods=1:stop_duration=0.3:stop_threshold=-50dB",
                        "-ar", "24000", guardado], check=True)
        os.remove(crudo)
    shutil.copy(guardado, wav)
    dur = duracion_audio(wav)
    pal = whisper(wav, "en", texto) if os.environ.get("ANIM3D_WHISPER", "1") == "1" else None
    toks = tokens(texto)
    if pal and len(pal) == len(toks):
        pal = [(t, p[1], p[2]) for t, p in zip(toks, pal)]
    else:
        pal, _ = estimar(texto)
        k = dur / max(pal[-1][2], 0.1) if pal else 1
        pal = [(w, a * k, b * k) for w, a, b in pal]
    return pal, dur


def edge(texto, voz, velocidad, mp3):
    """Devuelve las palabras con su tiempo. Usa la puntuación del texto original si encaja."""
    pal = asyncio.run(_edge(texto, voz, velocidad, mp3))
    toks = tokens(texto)
    if len(toks) == len(pal):
        pal = [(tk, p[1], p[2]) for tk, p in zip(toks, pal)]
    return pal


def whisper(ruta, idioma="es", guion=None):
    """Palabras con tiempos usando faster-whisper si está instalado; si no, None."""
    try:
        from faster_whisper import WhisperModel
    except Exception:
        return None
    try:
        m = WhisperModel(os.environ.get("WHISPER_MODELO", "base"), device="cpu", compute_type="int8")
        try:
            segs, _ = m.transcribe(ruta, language=idioma, word_timestamps=True, initial_prompt=guion)
            segs = list(segs)
        except Exception:
            # algunas versiones de PyAV no casan con faster-whisper: le pasamos el audio ya decodificado con ffmpeg
            import numpy as np
            raw = subprocess.run(["ffmpeg", "-loglevel", "error", "-i", ruta, "-f", "f32le", "-ac", "1", "-ar", "16000", "-"],
                                 capture_output=True, check=True).stdout
            segs, _ = m.transcribe(np.frombuffer(raw, dtype=np.float32), language=idioma, word_timestamps=True, initial_prompt=guion)
            segs = list(segs)
        return [(w.word.strip(), float(w.start), float(w.end)) for s in segs for w in s.words if w.word.strip()]
    except Exception as e:
        print("[aviso] faster-whisper falló (%s), reparto por duración." % e)
        return None


def repartir_global(escenas_texto, ruta_audio, idioma="en"):
    """Un solo audio para todo el vídeo. Devuelve inicio y palabras (tiempo global) de cada escena."""
    total = duracion_audio(ruta_audio)
    nt = [len(tokens(t)) for t in escenas_texto]
    todas = whisper(ruta_audio, idioma)
    if todas is None or len(todas) < 1:
        # sin whisper: se reparte el tiempo en proporción al número de palabras
        base = sum(nt) or 1
        todas = []
        t0 = 0.0
        for texto, n in zip(escenas_texto, nt):
            d = total * n / base
            pal, _ = estimar(texto)
            esc = d / max(sum(p[2] - p[1] for p in pal), 0.001) if pal else 1
            for tk, a, b in pal:
                todas.append((tk, t0 + a * esc, t0 + b * esc))
            t0 += d
    else:
        # si whisper separa distinto que el guion, se ajusta al total de palabras del guion
        if len(todas) != sum(nt):
            idx = [min(int(i * len(todas) / max(sum(nt), 1)), len(todas) - 1) for i in range(sum(nt))]
            todas = [todas[i] for i in idx]
    out = []
    i = 0
    for texto, n in zip(escenas_texto, nt):
        toks = tokens(texto)
        grupo = todas[i:i + n]
        grupo = [(tk, g[1], g[2]) for tk, g in zip(toks, grupo)]
        out.append(grupo)
        i += n
    return out, total
