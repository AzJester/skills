#!/usr/bin/env bash
# Install the Astrion brand kit desktop fonts (Archivo, Space Grotesk, JetBrains Mono) so Word,
# PowerPoint and LibreOffice render Astrion files correctly.
#   Linux, including Claude's workspace: copies to ~/.fonts and refreshes the font cache.
#   macOS: copies to ~/Library/Fonts.
#   Windows: prints the folder to open; select every .ttf, right-click, Install, then restart Office.
set -euo pipefail
HERE="$(cd "$(dirname "${BASH_SOURCE[0]}")/.." && pwd)"
SRC="$HERE/assets/fonts/desktop"
case "$(uname -s)" in
  Linux*)  mkdir -p "$HOME/.fonts" && find "$SRC" -name '*.ttf' -exec cp {} "$HOME/.fonts/" \; && (fc-cache -f >/dev/null 2>&1 || true)
           echo "Installed $(find "$SRC" -name '*.ttf' | wc -l) font files to ~/.fonts";;
  Darwin*) mkdir -p "$HOME/Library/Fonts" && find "$SRC" -name '*.ttf' -exec cp {} "$HOME/Library/Fonts/" \; && echo "Installed to ~/Library/Fonts";;
  *)       echo "Open $SRC, select every .ttf in each family folder, right-click and choose Install, then restart Office.";;
esac
