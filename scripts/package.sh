#!/bin/sh
# Copy the skill for sharing, leaving out private/ (your settings, theme and paths).
set -e
DEST="${1:?usage: package.sh DEST_FOLDER}"
SRC="$(cd "$(dirname "$0")/.." && pwd)"
mkdir -p "$DEST"
rsync -a --delete --exclude private/ --exclude __pycache__/ --exclude .DS_Store "$SRC"/ "$DEST"/
echo "Packaged to $DEST (private/ left out)"
