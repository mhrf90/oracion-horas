#!/bin/sh
# Install "Oración de la Hora" (standalone app) for the current user.
# POSIX sh, no bashisms. Safe to run again to update.
set -e

SRC="$(cd "$(dirname "$0")" && pwd)"
DEST="$HOME/.local/share/oracion-hora"
BIN="$HOME/.local/bin/oracion-hora"
APPS="$HOME/.local/share/applications"
DESKTOP_FILE="$APPS/org.oracionhora.OracionHora.desktop"

# --- dependency check ---
if ! command -v python3 >/dev/null 2>&1; then
    echo "Falta python3. Instalalo con: sudo pacman -S python"
    exit 1
fi
if ! python3 -c "import PyQt6.QtWidgets" 2>/dev/null; then
    echo "Falta PyQt6. Instalalo con: sudo pacman -S python-pyqt6"
    exit 1
fi

# --- files ---
mkdir -p "$DEST/fonts" "$DEST/images" "$HOME/.local/bin" "$APPS"
cp "$SRC/oracion-hora.py" "$DEST/"
cp "$SRC/fonts/Cinzel-Regular.ttf" "$SRC/fonts/Cinzel-Bold.ttf" \
   "$SRC/fonts/OFL-Cinzel.txt" "$DEST/fonts/"
cp "$SRC/images/crisostomo-solo.jpg" \
   "$SRC/images/tres-jerarcas-recortado.jpg" \
   "$SRC/images/cruz-64-white.png" \
   "$SRC/images/cruz-ortodoxa.svg" "$DEST/images/"
cat > "$BIN" <<EOF
#!/bin/sh
exec python3 "$DEST/oracion-hora.py" "\$@"
EOF
chmod +x "$BIN" "$DEST/oracion-hora.py"
sed "s|@HOME@|$HOME|g" "$SRC/oracion-hora.desktop" > "$DESKTOP_FILE"
update-desktop-database "$APPS" 2>/dev/null || true

echo "Instalado."
echo "  Ejecutar:  oracion-hora"
echo "  (o desde el menú de aplicaciones: Oración de la Hora)"
