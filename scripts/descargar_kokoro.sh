#!/usr/bin/env bash
# Daniel · @danielg_49
# Descarga el modelo de Kokoro (unos 340 MB) a ~/.cache/kokoro y comprueba que no esté corrupto.
set -e
DEST="${KOKORO_DIR:-$HOME/.cache/kokoro}"
BASE="https://github.com/thewh1teagle/kokoro-onnx/releases/download/model-files-v1.0"
mkdir -p "$DEST"
bajar() {
  f="$1"; sum="$2"
  if [ -f "$DEST/$f" ] && echo "$sum  $DEST/$f" | sha256sum -c - >/dev/null 2>&1; then
    echo "$f ya está descargado y es correcto."; return
  fi
  echo "Descargando $f…"
  curl -L --fail -o "$DEST/$f" "$BASE/$f"
  echo "$sum  $DEST/$f" | sha256sum -c - || { echo "El fichero $f no coincide con el sha256 esperado, bórralo y repite."; exit 1; }
}
bajar kokoro-v1.0.onnx 7d5df8ecf7d4b1878015a32686053fd0eebe2bc377234608764cc0ef3636a6c5
bajar voices-v1.0.bin bca610b8308e8d99f32e6fe4197e7ec01679264efed0cac9140fe9c29f1fbf7d
echo "Listo. Modelo en $DEST"
