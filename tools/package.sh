#!/bin/sh
# Build dist/Starnoth-<version>-macOS.zip: the add-on plus a double-click installer for players.
# Run after `python3 tools/build.py`. The zip can be shared with anyone who has Wesnoth 1.18.
set -e
ROOT="$(cd "$(dirname "$0")/.." && pwd)"
VERSION="$(sed -n 's/^version="\(.*\)"/\1/p' "$ROOT/Starnoth/_server.pbl")"
NAME="Starnoth-$VERSION-macOS"
STAGE="$ROOT/dist/$NAME"
rm -rf "$STAGE" "$ROOT/dist/$NAME.zip"
mkdir -p "$STAGE"
ditto "$ROOT/Starnoth" "$STAGE/Starnoth"
ditto "$ROOT/userdata-overrides" "$STAGE/userdata-overrides"
cp "$ROOT/install.sh" "$STAGE/install.sh"
cp "$ROOT/tools/package/Install Starnoth.command" "$ROOT/tools/package/Uninstall Starnoth.command" "$STAGE/"
sed "s/@VERSION@/$VERSION/" "$ROOT/tools/package/READ ME FIRST.txt" > "$STAGE/READ ME FIRST.txt"
chmod +x "$STAGE/install.sh" "$STAGE/"*.command
find "$STAGE" -name .DS_Store -delete
# ditto keeps the executable bits that Finder needs to run the .command files
(cd "$ROOT/dist" && ditto -c -k --sequesterRsrc --keepParent "$NAME" "$NAME.zip")
rm -rf "$STAGE"
echo "Built $ROOT/dist/$NAME.zip ($(du -h "$ROOT/dist/$NAME.zip" | cut -f1))"
