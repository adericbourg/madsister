#!/bin/sh
# Moves the downloads and recordings that older versions kept in the app's data folder to the sources folder
# (default ~/Music/madsister, as in Preferences). Usage: migrate-sources.sh [DEST]. Never overwrites a file.
set -eu

case "$(uname)" in
  Darwin) old="$HOME/Library/Application Support/dev.dericbourg.madsister/sources" ;;
  *) old="${XDG_DATA_HOME:-$HOME/.local/share}/dev.dericbourg.madsister/sources" ;;
esac
dest="${1:-$HOME/Music/madsister}"

[ -d "$old" ] || { echo "Nothing to move: $old doesn't exist."; exit 0; }
mkdir -p "$dest"
for file in "$old"/*; do
  [ -e "$file" ] || continue
  name="$(basename "$file")"
  if [ -e "$dest/$name" ]; then
    echo "Skipped $name: already in $dest"
  else
    mv "$file" "$dest/$name" && echo "Moved $name"
  fi
done
rmdir "$old" 2>/dev/null || true
echo "Songs that point at a moved file ask for it again: use their Locate audio button."
