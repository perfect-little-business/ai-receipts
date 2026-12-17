#!/bin/sh
# Copy the skill for sharing, leaving out private/ (your settings, theme and paths).
set -e
DEST="${1:?usage: package.sh DEST_FOLDER}"
SRC="$(cd "$(dirname "$0")/.." && pwd)"
mkdir -p "$DEST"
rsync -a --delete --exclude .git/ --exclude private/ --exclude __pycache__/ --exclude .DS_Store "$SRC"/ "$DEST"/
# The shared copy ignores private/, so a user's own settings never get committed to their clone.
# (Written here, not kept in the source folder, so the private backup repo still tracks private/.)
printf 'private/\n__pycache__/\n.DS_Store\n' > "$DEST/.gitignore"
echo "Packaged to $DEST (private/ left out)"
