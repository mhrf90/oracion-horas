#!/bin/sh
# Uninstall "Oración de la Hora".
set -e
rm -rf "$HOME/.local/share/oracion-hora"
rm -f "$HOME/.local/bin/oracion-hora"
rm -f "$HOME/.local/share/applications/org.oracionhora.OracionHora.desktop"
rm -f "$HOME/.config/autostart/org.oracionhora.OracionHora.desktop"
echo "Desinstalado."
