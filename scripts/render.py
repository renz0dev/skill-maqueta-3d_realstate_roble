#!/usr/bin/env python3
# Daniel · @danielg_49
# Uso: python3 scripts/render.py plantillas/granero_sobre_pilotes.json -o video.mp4
# Lee el fichero de escenas, genera la voz (o la estima), renderiza con Blender,
# pone los subtítulos con Pillow y junta todo con ffmpeg.
import argparse
import glob
import json
import os
import shutil
import subprocess
import sys
import tempfile
import time

AQUI = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, AQUI)
import voz as V  # noqa: E402
import subtitulos as S  # noqa: E402
from PIL import Image  # noqa: E402

FINAL_W, FINAL_H = 1080, 1920


def info(m):
    print("[maqueta-3d] " + m, flush=True)


def ejecutar(cmd, **kw):
    r = subprocess.run(cmd, **kw)
    if r.returncode != 0:
        sys.exit("[error] falló: " + " ".join(str(c) for c in cmd[:3]) + " …")
    return r


def buscar_blender():
    for c in (os.environ.get("BLENDER"), shutil.which("blender"), "/Applications/Blender.app/Contents/MacOS/Blender"):
        if c and os.path.exists(c):
            return c
    sys.exit("[error] no encuentro Blender. Instálalo (mira el README) o define la variable BLENDER con su ruta.")


def preparar_voz(datos, tmp, sin_voz, base_dir):
    """Devuelve (escenas con duración y palabras, ruta de audio global o None, lista de audios por escena)."""
    escenas = datos["escenas"]
    cfg = datos.get("voz", {})
    motor = cfg.get("motor", "kokoro")
    if sin_voz:
        motor = "ninguna"
    textos = [e.get("texto", "") for e in escenas]
    lead, cola = 0.12, 0.35
    res = []
    audios = [None] * len(escenas)
    audio_global = None

    if cfg.get("archivo") and not sin_voz:
        ruta = cfg["archivo"] if os.path.isabs(cfg["archivo"]) else os.path.join(base_dir, cfg["archivo"])
        if not os.path.exists(ruta):
            sys.exit("[error] no existe el audio de voz: " + ruta)
        info("Audio propio único: repartiendo palabras por escenas…")
        grupos, total = V.repartir_global(textos, ruta, cfg.get("idioma", "en"))
        inicios = []
        for i, g in enumerate(grupos):
            inicios.append(0.0 if i == 0 else max(g[0][1] - 0.15, 0.0) if g else (inicios[-1] + 2.0))
        fines = inicios[1:] + [total + 0.4]
        for g, a, b in zip(grupos, inicios, fines):
            dur = max(b - a, 1.5)
            res.append({"duracion": dur, "palabras": [(w, s - a, e - a) for w, s, e in g]})
        return res, ruta, audios

    for i, e in enumerate(escenas):
        texto = e.get("texto", "")
        dmin = e.get("duracion_min", 0)
        ruta_ev = e.get("audio")
        if ruta_ev and not sin_voz:
            ruta_ev = ruta_ev if os.path.isabs(ruta_ev) else os.path.join(base_dir, ruta_ev)
            if not os.path.exists(ruta_ev):
                sys.exit("[error] no existe el audio de la escena %d: %s" % (i + 1, ruta_ev))
            pal = V.whisper(ruta_ev, cfg.get("idioma", "en"), texto)
            da = V.duracion_audio(ruta_ev)
            if pal is None:
                pal, _ = V.estimar(texto)
                k = da / max(pal[-1][2], 0.1) if pal else 1
                pal = [(w, a * k, b * k) for w, a, b in pal]
            else:
                toks = V.tokens(texto)
                if len(toks) == len(pal):
                    pal = [(t, p[1], p[2]) for t, p in zip(toks, pal)]
            audios[i] = ruta_ev
            res.append({"duracion": max(da + cola, dmin), "palabras": [(w, a + lead, b + lead) for w, a, b in pal], "lead": True})
        elif motor == "kokoro" and texto.strip():
            wav = os.path.join(tmp, "voz_%02d.wav" % i)
            pal, da = V.kokoro(texto, cfg.get("voz", "am_michael"), cfg.get("velocidad", 1.0), wav,
                               os.path.expanduser("~/.cache/maqueta-3d/voz"))
            audios[i] = wav
            res.append({"duracion": max(da + cola + lead + 0.15, dmin), "palabras": [(w, a + lead, b + lead) for w, a, b in pal]})
        elif motor in ("edge-tts", "edge") and texto.strip():
            mp3 = os.path.join(tmp, "voz_%02d.mp3" % i)
            try:
                pal = V.edge(texto, cfg.get("voz", "en-US-GuyNeural") if not str(cfg.get("voz", "")).startswith("am_") else "en-US-GuyNeural", cfg["velocidad"] if isinstance(cfg.get("velocidad"), str) else "+0%", mp3)
                da = V.duracion_audio(mp3)
                audios[i] = mp3
                res.append({"duracion": max(da + cola + lead, dmin), "palabras": [(w, a + lead, b + lead) for w, a, b in pal]})
            except Exception as ex:
                info("No hay voz de edge-tts (%s). Esta escena y las siguientes irán en silencio con duración estimada." % ex)
                motor = "ninguna"
                pal, d = V.estimar(texto)
                res.append({"duracion": max(d + 0.5, dmin, 2.0), "palabras": pal})
        else:
            pal, d = V.estimar(texto)
            res.append({"duracion": max(d + 0.5, dmin, 2.0), "palabras": pal})
    return res, audio_global, audios


def construir_audio(res, audio_global, audios, tmp, destino):
    total = sum(r["duracion"] for r in res)
    if audio_global:
        ejecutar(["ffmpeg", "-y", "-loglevel", "error", "-i", audio_global, "-af", "loudnorm=I=-16:TP=-1.5:LRA=11,apad", "-t", "%.3f" % total,
                  "-ar", "44100", "-ac", "2", destino])
        return
    partes = []
    for i, (r, a) in enumerate(zip(res, audios)):
        p = os.path.join(tmp, "au_%02d.wav" % i)
        if a:
            ejecutar(["ffmpeg", "-y", "-loglevel", "error", "-i", a, "-af", "adelay=120|120,apad", "-t", "%.3f" % r["duracion"],
                      "-ar", "44100", "-ac", "2", p])
        else:
            ejecutar(["ffmpeg", "-y", "-loglevel", "error", "-f", "lavfi", "-i", "anullsrc=r=44100:cl=stereo",
                      "-t", "%.3f" % r["duracion"], p])
        partes.append(p)
    lista = os.path.join(tmp, "lista.txt")
    with open(lista, "w") as f:
        for p in partes:
            f.write("file '%s'\n" % p)
    unido = os.path.join(tmp, "unido.wav")
    ejecutar(["ffmpeg", "-y", "-loglevel", "error", "-f", "concat", "-safe", "0", "-i", lista, "-c", "copy", unido])
    ejecutar(["ffmpeg", "-y", "-loglevel", "error", "-i", unido, "-af", "loudnorm=I=-16:TP=-1.5:LRA=11", "-ar", "44100", destino])


def main():
    ap = argparse.ArgumentParser(description="Renderiza un short 3D tipo maqueta a partir de un fichero de escenas.")
    ap.add_argument("escenas")
    ap.add_argument("-o", "--salida", default="video.mp4")
    ap.add_argument("--calidad", choices=["borrador", "final"], default="final",
                    help="borrador: 720x1280 con 6 muestras (escalado a 1080x1920). final: 1080x1920 con 12 muestras.")
    ap.add_argument("--sin-voz", action="store_true", help="no genera voz, duraciones estimadas")
    ap.add_argument("--fotograma", type=float, help="solo renderiza un fotograma (segundo del vídeo) a un PNG junto a la salida")
    ap.add_argument("--motor", choices=["kokoro", "edge"], help="motor de voz (por defecto kokoro)")
    ap.add_argument("--voz", help="voz de Kokoro, por ejemplo am_michael (por defecto), am_fenrir o am_onyx")
    ap.add_argument("--velocidad", type=float, help="velocidad de la voz (1.0 por defecto)")
    ap.add_argument("--procesos", type=int, default=max(1, min(4, (os.cpu_count() or 2) // 2)), help="procesos de Blender en paralelo (cada uno carga shaders por su cuenta)")
    ap.add_argument("--muestras", type=int)
    ap.add_argument("--conservar", metavar="DIR", help="carpeta para dejar los fotogramas (por defecto temporal)")
    a = ap.parse_args()

    t_ini = time.time()
    ruta = os.path.abspath(a.escenas)
    datos = json.load(open(ruta, encoding="utf-8"))
    datos.setdefault("fps", 24)
    datos.setdefault("voz", {})
    if a.motor:
        datos["voz"]["motor"] = a.motor
    if a.voz:
        datos["voz"]["voz"] = a.voz
    if a.velocidad:
        datos["voz"]["velocidad"] = a.velocidad
    fps = datos["fps"]
    tmp = tempfile.mkdtemp(prefix="maqueta3d_")
    base_dir = os.path.dirname(ruta)
    blender = buscar_blender()

    info("Preparando voz…")
    res, audio_global, audios = preparar_voz(datos, tmp, a.sin_voz, base_dir)
    for e, r in zip(datos["escenas"], res):
        e["duracion"] = round(r["duracion"], 3)
    total = sum(r["duracion"] for r in res)
    info("Duración total: %.1f s (%d escenas)" % (total, len(res)))
    if not 8 <= total <= 70:
        info("Aviso: los shorts suelen durar entre 20 y 60 s.")
    plan = os.path.join(tmp, "plan.json")
    json.dump(datos, open(plan, "w", encoding="utf-8"), ensure_ascii=False)

    if a.calidad == "borrador":
        rw, rh, muestras = 720, 1280, 6
    else:
        rw, rh, muestras = FINAL_W, FINAL_H, 12
    muestras = a.muestras or muestras
    frames_dir = a.conservar or os.path.join(tmp, "frames")
    os.makedirs(frames_dir, exist_ok=True)
    base_cmd = [blender, "-b", "--factory-startup", "-P", os.path.join(AQUI, "escena_blender.py"), "--", plan, frames_dir,
                "--muestras", str(muestras), "--ancho", str(rw), "--alto", str(rh)]

    if a.fotograma is not None:
        n = int(round(a.fotograma * fps)) + 1
        ejecutar(base_cmd + ["--solo", str(n)], stdout=subprocess.DEVNULL)
        png = os.path.splitext(a.salida)[0] + ".png"
        src = os.path.join(frames_dir, "f_%05d.png" % n)
        im = Image.open(src).convert("RGB")
        im = bloque_en(im, datos, res, a.fotograma, fps)
        im.save(png)
        info("Fotograma guardado en " + png)
        return

    nfr = int(round(total * fps))
    t_r = time.time()
    info("Renderizando %d fotogramas con Blender (%dx%d, %d muestras)…" % (nfr, rw, rh, muestras))
    procs = max(a.procesos, 1)
    # si ya hay fotogramas (render cortado, --conservar), solo se hacen los que faltan
    hechos = set()
    for f in glob.glob(os.path.join(frames_dir, "f_*.png")):
        if os.path.getsize(f) == 0:
            os.remove(f)
        else:
            hechos.add(int(os.path.basename(f)[2:-4]))
    faltan = [n for n in range(1, nfr + 1) if n not in hechos]
    if hechos:
        info("Ya hay %d fotogramas hechos, faltan %d." % (len(hechos), len(faltan)))
    trozos = []
    if faltan:
        tam = max(-(-len(faltan) // procs), 1)
        for i in range(0, len(faltan), tam):
            grupo = faltan[i:i + tam]
            ini = grupo[0]
            for j, n in enumerate(grupo):  # parte el grupo donde haya huecos
                if j and n != grupo[j - 1] + 1:
                    trozos.append((ini, grupo[j - 1]))
                    ini = n
            trozos.append((ini, grupo[-1]))
    ps = [subprocess.Popen(base_cmd + ["--desde", str(x), "--hasta", str(y)], stdout=subprocess.DEVNULL) for x, y in trozos]
    fallo = False
    for p in ps:
        if p.wait() != 0:
            fallo = True
    if fallo:
        sys.exit("[error] Blender terminó con error (suele ser falta de memoria: cada proceso usa unos 2 GB). "
                 "Vuelve a lanzar el mismo comando con --conservar carpeta_de_fotogramas y --procesos 2: retoma lo que falta.")
    t_render = time.time() - t_r
    info("Render de Blender: %.0f s (%.2f s por fotograma)" % (t_render, t_render / max(nfr, 1)))

    audio = os.path.join(tmp, "audio.wav")
    construir_audio(res, audio_global, audios, tmp, audio)
    montar(datos, res, frames_dir, audio, a.salida, fps, nfr)
    info("Listo: %s (%.0f s en total)" % (a.salida, time.time() - t_ini))
    if not a.conservar:
        shutil.rmtree(tmp, ignore_errors=True)


def estilo_sub(datos):
    return datos.get("subtitulos", {}).get("estilo", "maqueta")


def rotulo(datos):
    sub = datos.get("subtitulos", {})
    return S.Rotulo(FINAL_W, FINAL_H, sub.get("mayusculas", False), sub.get("resaltar", False), estilo=estilo_sub(datos))


def etalonar(im, datos, i=0):
    """Acabado de maqueta: tono cálido, viñeta y un poco de grano. Se desactiva con "acabado": false."""
    if datos.get("acabado", True) is False:
        return im
    import numpy as np
    global _VIN
    a = np.asarray(im).astype(np.float32)
    h, w = a.shape[:2]
    if "_VIN" not in globals() or _VIN.shape != (h, w):
        yy, xx = np.mgrid[0:h, 0:w]
        r = np.sqrt(((xx - w / 2) / (w / 2)) ** 2 + ((yy - h / 2) / (h / 2)) ** 2) / 1.414
        _VIN = (1.0 - 0.38 * np.clip(r - 0.35, 0, 1) ** 1.6 / 0.42).astype(np.float32)
    a = a * _VIN[..., None]
    a[..., 0] *= 1.03
    a[..., 2] *= 0.95
    rng = np.random.default_rng(i)
    a += rng.normal(0, 3.2, (h, w, 1)).astype(np.float32)
    return Image.fromarray(np.clip(a, 0, 255).astype(np.uint8))


def bloques_globales(datos, res):
    sub = datos.get("subtitulos", {})
    maq = estilo_sub(datos) == "maqueta"
    out = []
    t0 = 0.0
    for r in res:
        bl = S.hacer_bloques(r["palabras"], maximo=sub.get("palabras_por_bloque", 6 if maq else 3), caracteres=34 if maq else 22)
        out += S.tiempos_bloques(bl, t0 + r["duracion"], t0)
        t0 += r["duracion"]
    return out


def bloque_en(im, datos, res, t, fps):
    rot = rotulo(datos)
    if im.size != (FINAL_W, FINAL_H):
        im = im.resize((FINAL_W, FINAL_H), Image.LANCZOS)
    im = etalonar(im, datos)
    for b in bloques_globales(datos, res):
        if b["ini"] <= t < b["fin"]:
            return rot.aplicar(im, b, t + 0.2, fps)
    return im


def montar(datos, res, frames_dir, audio, salida, fps, nfr):
    rot = rotulo(datos)
    blq = bloques_globales(datos, res)
    ficheros = sorted(glob.glob(os.path.join(frames_dir, "f_*.png")))
    if not ficheros:
        sys.exit("[error] Blender no generó fotogramas")
    cmd = ["ffmpeg", "-y", "-loglevel", "error", "-f", "rawvideo", "-pix_fmt", "rgb24", "-s", "%dx%d" % (FINAL_W, FINAL_H),
           "-r", str(fps), "-i", "-", "-i", audio, "-map", "0:v", "-map", "1:a", "-c:v", "libx264", "-preset", "medium",
           "-crf", "21", "-pix_fmt", "yuv420p", "-c:a", "aac", "-b:a", "160k", "-shortest", "-movflags", "+faststart", salida]
    p = subprocess.Popen(cmd, stdin=subprocess.PIPE)
    info("Componiendo subtítulos y audio…")
    for i, f in enumerate(ficheros):
        t = i / fps
        im = Image.open(f).convert("RGB")
        if im.size != (FINAL_W, FINAL_H):
            im = im.resize((FINAL_W, FINAL_H), Image.LANCZOS)
        im = etalonar(im, datos, i)
        for b in blq:
            if b["ini"] <= t < b["fin"]:
                im = rot.aplicar(im, b, t, fps)
                break
        p.stdin.write(im.tobytes())
    p.stdin.close()
    if p.wait() != 0:
        sys.exit("[error] ffmpeg falló al componer")


if __name__ == "__main__":
    main()
