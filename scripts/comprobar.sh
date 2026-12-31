#!/usr/bin/env bash
# Daniel · @danielg_49
# Dice qué te falta instalar para que funcione la skill maqueta-3d.
falta=0
ok()  { echo "  [ok]    $1"; }
mal() { echo "  [falta] $1 -> $2"; falta=1; }
op()  { echo "  [opcional] $1 -> $2"; }

echo "Comprobando maqueta-3d…"
command -v python3 >/dev/null && ok "python3 $(python3 -V 2>&1 | cut -d' ' -f2)" || mal "python3" "instálalo (brew install python / sudo apt install python3)"
python3 -c "import PIL" 2>/dev/null && ok "Pillow" || mal "Pillow" "pip install --break-system-packages pillow"
python3 -c "import numpy" 2>/dev/null && ok "numpy" || mal "numpy" "pip install --break-system-packages numpy"
command -v ffmpeg >/dev/null && ok "ffmpeg" || mal "ffmpeg" "brew install ffmpeg / sudo apt install ffmpeg"
if command -v blender >/dev/null || [ -n "$BLENDER" ] || [ -x /Applications/Blender.app/Contents/MacOS/Blender ]; then
  v=$( (blender --version 2>/dev/null || /Applications/Blender.app/Contents/MacOS/Blender --version 2>/dev/null) | head -1)
  ok "Blender ($v). Hace falta la 4.2 o superior (EEVEE Next)"
else
  mal "Blender" "brew install --cask blender / sudo apt install blender"
fi
KPY="${KOKORO_PYTHON:-python3}"
"$KPY" -c "import kokoro_onnx, soundfile" 2>/dev/null && ok "kokoro-onnx y soundfile" || mal "kokoro-onnx" "pip install --break-system-packages kokoro-onnx soundfile (o KOKORO_PYTHON con el Python que lo tenga)"
mod=0
for d in "$KOKORO_DIR" "$(dirname "$0")/../modelos" "$HOME/.cache/kokoro"; do
  [ -n "$d" ] && [ -f "$d/kokoro-v1.0.onnx" ] && [ -f "$d/voices-v1.0.bin" ] && mod=1 && break
done
[ $mod = 1 ] && ok "modelo de Kokoro" || mal "modelo de Kokoro" "bash scripts/descargar_kokoro.sh"
python3 -c "import edge_tts" 2>/dev/null && ok "edge-tts (alternativa, --motor edge)" || op "edge-tts" "pip install --break-system-packages edge-tts (solo si quieres --motor edge)"
python3 -c "import faster_whisper" 2>/dev/null && ok "faster-whisper" || op "faster-whisper" "pip install --break-system-packages faster-whisper (solo si traes tu propio audio y quieres subtítulos clavados)"
[ -f "$(dirname "$0")/../recursos/fuentes/Montserrat-Variable.ttf" ] && ok "fuente Montserrat incluida" || mal "fuente" "falta recursos/fuentes/Montserrat-Variable.ttf"
echo
[ $falta = 0 ] && echo "Todo listo. Prueba: python3 scripts/render.py plantillas/agujeros_en_el_jardin.json -o prueba.mp4 --calidad borrador" || echo "Instala lo que pone [falta] y vuelve a ejecutar."
exit $falta
